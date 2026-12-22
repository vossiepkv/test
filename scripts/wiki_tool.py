#!/usr/bin/env python3
"""
LLM Wiki Tool - Deterministic tooling for the LLM Wiki system.
Requires PyYAML (pip install pyyaml); otherwise standard library only.

Commands:
- doctor: non-mutating health check
- build: generate catalog.jsonl, index.md, and per-folder index files
- lint: validate compiled Wiki note frontmatter
- source-scan: list Raw sources and optionally update source manifest
- source-scan --update --accept-covered: update manifest after Wiki notes cover sources
- source-lint: validate source frontmatter and coverage state
- source-delta: show Raw sources not represented in manifest
- source-coverage: show which Raw sources are covered
- search-catalog --query "text": search compiled Wiki notes
- log --title "title" --details "details": append entry to Wiki/log.md
- export [--output PATH]: write all compiled Wiki notes to one JSON file
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

import yaml

# Get vault root
VAULT_ROOT = Path(__file__).resolve().parent.parent
RAW_SOURCES = VAULT_ROOT / "Raw" / "Sources"
WIKI_ROOT = VAULT_ROOT / "Wiki"
SCHEMA_ROOT = VAULT_ROOT / "Schema"
TEMPLATES_ROOT = VAULT_ROOT / "_templates"
AGENTS_ROOT = VAULT_ROOT / ".agents"
SKILLS_ROOT = AGENTS_ROOT / "skills"
DEFAULT_EXPORT = VAULT_ROOT / "exports" / "wiki.json"

# Expected folders
EXPECTED_FOLDERS = [
    RAW_SOURCES,
    RAW_SOURCES.parent / "Files",
    WIKI_ROOT / "Topics",
    WIKI_ROOT / "Concepts",
    WIKI_ROOT / "Entities",
    WIKI_ROOT / "Projects",
    WIKI_ROOT / "Logs",
    SCHEMA_ROOT,
    TEMPLATES_ROOT,
    AGENTS_ROOT / "skills",
]

# Allowed tags for compiled notes
ALLOWED_TAGS = {"topic", "concept", "entity", "project", "log"}

# Required fields for sources
SOURCE_REQUIRED_FIELDS = {"Title", "Author", "Reference", "ContentType", "Created", "Processed", "tags"}

# Required fields for compiled notes
COMPILED_REQUIRED_FIELDS = {"tags", "topics", "status", "created", "updated", "sources", "source_count", "aliases"}

# Frontmatter fields that always hold a list of strings
LIST_FIELDS = {"tags", "topics", "sources", "aliases", "ContentType"}

# Frontmatter block: "---" on the first line through the next "---" line
FRONTMATTER_RE = re.compile(r"\A---[ \t]*\n(.*?)^---[ \t]*$", re.DOTALL | re.MULTILINE)


class FrontmatterLoader(yaml.SafeLoader):
    """SafeLoader that keeps dates as strings, so they can be written to JSON."""

    yaml_implicit_resolvers = {
        first_char: [r for r in resolvers if r[0] != "tag:yaml.org,2002:timestamp"]
        for first_char, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }


def log(message, level="info"):
    """Print to stdout."""
    print(message)


def error(message):
    """Print error to stderr."""
    print(f"ERROR: {message}", file=sys.stderr)


def die(message):
    """Print error and exit."""
    error(message)
    sys.exit(1)


def ensure_folder(folder):
    """Ensure folder exists, create if needed."""
    if not folder.exists():
        log(f"Creating folder: {folder}")
        folder.mkdir(parents=True, exist_ok=True)
    return folder.exists()


def read_yaml_frontmatter(filepath):
    """Read YAML frontmatter from a markdown file.

    Returns {} if the file does not start with a frontmatter block.
    Exits with an error naming the file if the block is not valid YAML.
    """
    with open(filepath, "r", encoding="utf-8-sig") as f:
        match = FRONTMATTER_RE.match(f.read())
    if not match:
        return {}

    try:
        frontmatter = yaml.load(match.group(1), Loader=FrontmatterLoader)
    except yaml.YAMLError as e:
        die(f"{filepath}: invalid YAML frontmatter: {e}")

    if not isinstance(frontmatter, dict):
        return {}

    # Callers iterate list fields and expect strings elsewhere, never None
    for key, value in frontmatter.items():
        if key in LIST_FIELDS:
            if value is None:
                value = []
            elif not isinstance(value, list):
                value = [value]
            frontmatter[key] = [str(item) for item in value]
        elif value is None:
            frontmatter[key] = ""

    return frontmatter


def write_yaml_frontmatter(filepath, frontmatter, content_after_frontmatter=""):
    """Write YAML frontmatter to a markdown file."""
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("---\n")
        for key, value in frontmatter.items():
            if isinstance(value, list):
                if len(value) == 1:
                    f.write(f"{key}: {value[0]}\n")
                else:
                    f.write(f"{key}:\n")
                    for item in value:
                        f.write(f"  - {item}\n")
            elif isinstance(value, bool):
                f.write(f"{key}: {'true' if value else 'false'}\n")
            elif isinstance(value, int):
                f.write(f"{key}: {value}\n")
            else:
                f.write(f"{key}: {value}\n")
        f.write("---\n\n")
        if content_after_frontmatter:
            f.write(content_after_frontmatter)


def list_files(folder, pattern="*.md"):
    """List markdown files in a folder."""
    if not folder.exists():
        return []
    return [f for f in folder.glob(pattern)]


def doctor():
    """Non-mutating health check."""
    log("Running doctor check...\n")
    
    checks_passed = True
    
    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        die("Python 3.8+ required, found {}".format(sys.version))
    log("✓ Python version: {}.{}.{}".format(python_version.major, python_version.minor, python_version.micro))
    
    # Check folders
    log("\nChecking folders...\n")
    for folder in EXPECTED_FOLDERS:
        if folder.exists():
            log("✓ {}".format(folder.relative_to(VAULT_ROOT)))
        else:
            error("✗ Missing folder: {}".format(folder.relative_to(VAULT_ROOT)))
            checks_passed = False
    
    # Check catalog
    catalog = VAULT_ROOT / "Wiki" / "catalog.jsonl"
    if catalog.exists():
        log("✓ Wiki/catalog.jsonl exists")
        with open(catalog, "r") as f:
            count = sum(1 for _ in f)
        log("  - {} entries".format(count))
    else:
        log("⚠ Wiki/catalog.jsonl missing (not critical)")
    
    # Check source manifest
    manifest = SCHEMA_ROOT / "source-manifest.jsonl"
    if manifest.exists():
        log("✓ Schema/source-manifest.jsonl exists")
        with open(manifest, "r") as f:
            count = sum(1 for _ in f)
        log("  - {} entries".format(count))
    else:
        log("⚠ Schema/source-manifest.jsonl missing (not critical)")
    
    # Count notes
    log("\nNote counts...\n")
    wiki_folders = [
        WIKI_ROOT / "Topics",
        WIKI_ROOT / "Concepts",
        WIKI_ROOT / "Entities",
        WIKI_ROOT / "Projects",
        WIKI_ROOT / "Logs",
    ]
    source_count = 0
    
    for folder in wiki_folders:
        if folder.exists():
            count = len(list_files(folder))
            if count > 0:
                log("✓ Wiki/{}: {} notes".format(folder.name, count))
                source_count += count
    
    raw_count = len(list_files(RAW_SOURCES))
    log("✓ Raw/Sources/: {} sources".format(raw_count))
    
    if not checks_passed:
        die("Doctor check failed. Fix errors and run again.")
    
    log("\n✓ Doctor check passed!")


def build():
    """Generate catalog.jsonl, index.md, and per-folder index files."""
    log("Running build...\n")
    
    # Collect all Wiki notes
    wiki_notes = []
    wiki_folders = [
        ("Topics", WIKI_ROOT / "Topics"),
        ("Concepts", WIKI_ROOT / "Concepts"),
        ("Entities", WIKI_ROOT / "Entities"),
        ("Projects", WIKI_ROOT / "Projects"),
        ("Logs", WIKI_ROOT / "Logs"),
    ]
    
    for name, folder in wiki_folders:
        if folder.exists():
            for filepath in list_files(folder):
                frontmatter = read_yaml_frontmatter(filepath)
                if "tags" in frontmatter and "title" in frontmatter:
                    wiki_notes.append({
                        "path": str(filepath.relative_to(VAULT_ROOT)),
                        "title": frontmatter["title"],
                        "tag": frontmatter.get("tags", [""])[0] if frontmatter.get("tags") else "",
                        "topics": frontmatter.get("topics", []),
                        "sources": frontmatter.get("sources", []),
                        "updated": frontmatter.get("updated", ""),
                    })
    
    # Sort by path
    wiki_notes.sort(key=lambda x: x["path"])
    
    # Write catalog.jsonl
    catalog = VAULT_ROOT / "Wiki" / "catalog.jsonl"
    with open(catalog, "w", encoding="utf-8") as f:
        for note in wiki_notes:
            f.write(json.dumps(note) + "\n")
    log("✓ Generated Wiki/catalog.jsonl ({})".format(len(wiki_notes)))
    
    # Generate per-folder indexes
    for name, folder in wiki_folders:
        folder_index = folder / "index.md"
        folder_notes = [n for n in wiki_notes if n["path"].startswith("Wiki/{}/".format(name))]
        
        if folder_notes:
            folder_notes.sort(key=lambda x: x["title"])
            
            with open(folder_index, "w", encoding="utf-8") as f:
                f.write("# {}\n\n".format(name.title()))
                f.write("Notes in this folder:\n\n")
                
                for note in folder_notes:
                    status = note["tag"].lower() if note["tag"] else "unknown"
                    f.write("### [{}]({})\n\n")
                    f.write("Status: {}\n\n".format(status))
                    if note["sources"]:
                        f.write("Sources:\n")
                        for src in note["sources"]:
                            f.write("  - {}\n".format(src))
                        f.write("\n")
    log("✓ Generated per-folder index files")
    
    # Generate main index.md
    main_index = WIKI_ROOT / "index.md"
    wiki_folders_display = [
        ("Topics", "Recurring subjects and domains"),
        ("Concepts", "Principles, ideas, and mental models"),
        ("Entities", "People, organizations, and things"),
        ("Projects", "Work items and initiatives"),
        ("Logs", "Chronological records and journal entries"),
    ]
    
    with open(main_index, "w", encoding="utf-8") as f:
        f.write("# LLM Wiki Index\n\n")
        f.write("Overview of all compiled knowledge notes.\n\n")
        f.write("## Folders\n\n")
        
        for name, desc in wiki_folders_display:
            folder_notes = [n for n in wiki_notes if n["path"].startswith("Wiki/{}/".format(name))]
            if folder_notes:
                f.write("- **{}** ({}) - [{}](Wiki/{}/)\n\n".format(
                    name, desc, len(folder_notes), name))
        else:
            f.write("No notes yet. Add your first source to get started!\n")
    
    log("✓ Generated Wiki/index.md")
    
    log("\n✓ Build complete!")


def lint():
    """Validate compiled Wiki note frontmatter."""
    log("Running lint on compiled Wiki notes...\n")
    
    errors = []
    warnings = []
    
    wiki_folders = [
        ("Topics", WIKI_ROOT / "Topics"),
        ("Concepts", WIKI_ROOT / "Concepts"),
        ("Entities", WIKI_ROOT / "Entities"),
        ("Projects", WIKI_ROOT / "Projects"),
        ("Logs", WIKI_ROOT / "Logs"),
    ]
    
    for name, folder in wiki_folders:
        if folder.exists():
            for filepath in list_files(folder):
                frontmatter = read_yaml_frontmatter(filepath)
                filename = filepath.relative_to(VAULT_ROOT)
                
                # Check required fields
                for field in COMPILED_REQUIRED_FIELDS:
                    if field not in frontmatter:
                        errors.append(f"{filename}: missing required field '{field}'")
                
                # Check tag is valid
                if "tags" in frontmatter:
                    tag = frontmatter["tags"]
                    if isinstance(tag, list):
                        if not any(t in ALLOWED_TAGS for t in tag):
                            errors.append(f"{filename}: invalid tag(s). Use: {', '.join(ALLOWED_TAGS)}")
                    elif tag not in ALLOWED_TAGS:
                        errors.append(f"{filename}: invalid tag '{tag}'. Use: {', '.join(ALLOWED_TAGS)}")
                
                # Check source_count matches sources
                if "sources" in frontmatter and "source_count" in frontmatter:
                    if len(frontmatter["sources"]) != frontmatter["source_count"]:
                        errors.append(f"{filename}: source_count ({frontmatter['source_count']}) does not match sources array length ({len(frontmatter['sources'])})")
                
                # Check sources exist
                if "sources" in frontmatter:
                    for src in frontmatter["sources"]:
                        src_path = VAULT_ROOT / src
                        if not src_path.exists():
                            errors.append(f"{filename}: source '{src}' does not exist")
    
    if errors:
        for err in errors:
            error(err)
        die("Lint failed. Fix errors and run again.")
    
    log("✓ All compiled Wiki notes passed lint!")


def source_scan():
    """List Raw sources and optionally update source manifest."""
    log("Scanning Raw sources...\n")
    
    if not RAW_SOURCES.exists():
        die("Raw/Sources/ folder not found")
    
    source_files = list_files(RAW_SOURCES)
    
    if not source_files:
        log("No sources found in Raw/Sources/")
        return
    
    log(f"Found {len(source_files)} source(s):\n")
    
    for filepath in source_files:
        frontmatter = read_yaml_frontmatter(filepath)
        title = frontmatter.get("Title", filepath.stem)
        processed = frontmatter.get("Processed", False)
        log(f"  - {filepath.name} (processed: {str(processed).lower()})")
    
    # Check if --update flag is provided
    if "--update" not in sys.argv:
        log("\nUse --update to update the source manifest.")
        return
    
    # Update manifest
    manifest = SCHEMA_ROOT / "source-manifest.jsonl"
    
    # Load existing manifest
    existing_manifest = []
    if manifest.exists():
        with open(manifest, "r") as f:
            for line in f:
                if line.strip():
                    existing_manifest.append(json.loads(line))
    
    # Update processed status
    updated_manifest = []
    for entry in existing_manifest:
        path = entry.get("path", "")
        for sf in source_files:
            sf_name = str(sf.relative_to(VAULT_ROOT))
            if path == sf_name:
                entry["processed"] = True
                updated_manifest.append(entry)
                break
        else:
            updated_manifest.append(entry)
    
    # Add unprocessed sources
    for sf in source_files:
        sf_name = str(sf.relative_to(VAULT_ROOT))
        found = False
        for entry in updated_manifest:
            if entry.get("path") == sf_name:
                found = True
                break
        
        if not found:
            frontmatter = read_yaml_frontmatter(sf)
            title = frontmatter.get("Title", sf.stem)
            updated_manifest.append({
                "path": sf_name,
                "title": title,
                "processed": False,
                "covered_by": [],
                "updated": datetime.now().strftime("%Y-%m-%d"),
            })
    
    # Write manifest
    with open(manifest, "w", encoding="utf-8") as f:
        for entry in updated_manifest:
            f.write(json.dumps(entry) + "\n")
    
    log(f"\n✓ Updated {manifest} ({len(updated_manifest)} entries)")


def source_lint():
    """Validate source frontmatter and coverage state."""
    log("Running source lint...\n")
    
    errors = []
    warnings = []
    
    if not RAW_SOURCES.exists():
        die("Raw/Sources/ folder not found")
    
    for filepath in list_files(RAW_SOURCES):
        frontmatter = read_yaml_frontmatter(filepath)
        filename = filepath.relative_to(VAULT_ROOT)
        
        # Check required fields
        for field in SOURCE_REQUIRED_FIELDS:
            if field not in frontmatter:
                errors.append(f"{filename}: missing required field '{field}'")
        
        # Check tags includes "source"
        if "tags" in frontmatter and "source" not in frontmatter["tags"]:
            errors.append(f"{filename}: tags must include 'source'")
        
        # Check source-lint: if processed but no coverage
        if frontmatter.get("Processed", False):
            # Check if it's in the manifest as covered
            manifest = SCHEMA_ROOT / "source-manifest.jsonl"
            if manifest.exists():
                with open(manifest, "r") as f:
                    manifest_entries = [json.loads(line) for line in f if line.strip()]
                
                entry = next((e for e in manifest_entries if e.get("path") == str(filename)), None)
                if entry and not entry.get("covered_by"):
                    errors.append(f"{filename}: marked as processed but has no Wiki coverage")
    
    if errors:
        for err in errors:
            error(err)
        die("Source lint failed. Fix errors and run again.")
    
    log("✓ All sources passed lint!")


def source_delta():
    """Show Raw sources not represented in manifest."""
    log("Checking source delta...\n")
    
    if not RAW_SOURCES.exists():
        die("Raw/Sources/ folder not found")
    
    source_files = list_files(RAW_SOURCES)
    manifest = SCHEMA_ROOT / "source-manifest.jsonl"
    
    if not manifest.exists():
        log("No manifest found. All sources need coverage.\n")
        for sf in source_files:
            log(f"  - {sf.name}")
        return
    
    manifest_entries = [json.loads(line) for line in open(manifest) if line.strip()]
    manifest_paths = {e.get("path") for e in manifest_entries}
    
    delta = []
    for sf in source_files:
        if str(sf.relative_to(VAULT_ROOT)) not in manifest_paths:
            delta.append(sf.name)
    
    if delta:
        log(f"Found {len(delta)} unregistered source(s):\n")
        for name in delta:
            log(f"  - {name}")
    else:
        log("All sources are registered in the manifest.")


def source_coverage():
    """Show which Raw sources are covered by compiled Wiki notes."""
    log("Checking source coverage...\n")
    
    if not RAW_SOURCES.exists():
        die("Raw/Sources/ folder not found")
    
    source_files = list_files(RAW_SOURCES)
    manifest = SCHEMA_ROOT / "source-manifest.jsonl"
    
    if not manifest.exists():
        log("No manifest found.\n")
        return
    
    manifest_entries = [json.loads(line) for line in open(manifest) if line.strip()]
    
    for entry in manifest_entries:
        path = entry.get("path", "")
        processed = entry.get("processed", False)
        covered_by = entry.get("covered_by", [])
        
        if processed and covered_by:
            log(f"✓ {path} (covered by {len(covered_by)} note(s))")
        elif processed:
            log(f"⚠ {path} (processed but not covered)")
        else:
            log(f"  - {path} (unprocessed)")


def search_catalog():
    """Search compiled Wiki notes through the catalog."""
    log("Searching catalog...\n")
    
    if "--query" not in sys.argv:
        die("Usage: search-catalog --query \"search term\"")
    
    query = sys.argv[sys.argv.index("--query") + 1]
    query_lower = query.lower()
    
    catalog = VAULT_ROOT / "Wiki" / "catalog.jsonl"
    
    if not catalog.exists():
        die("Catalog not found. Run 'build' first.")
    
    matches = []
    with open(catalog, "r") as f:
        for line in f:
            if line.strip():
                entry = json.loads(line)
                
                # Search in title, topics, and content
                title_match = query_lower in entry.get("title", "").lower()
                tag_match = query_lower in entry.get("tag", "").lower()
                topics_match = any(query_lower in t.lower() for t in entry.get("topics", []))
                sources_match = any(query_lower in s.lower() for s in entry.get("sources", []))
                
                if title_match or tag_match or topics_match or sources_match:
                    matches.append(entry)
    
    if not matches:
        log("No matches found.")
        return
    
    log(f"Found {len(matches)} match(es):\n")
    for entry in matches:
        log(f"\n### {entry['title']}")
        log(f"Path: {entry['path']}")
        log(f"Tag: {entry['tag']}")
        if entry.get("topics"):
            log(f"Topics: {', '.join(entry['topics'])}")
        if entry.get("sources"):
            log(f"Sources: {', '.join(entry['sources'])}")


def log_entry():
    """Append entry to Wiki/log.md."""
    log("Adding log entry...\n")
    
    if "--title" not in sys.argv or "--details" not in sys.argv:
        die("Usage: log --title \"title\" --details \"details\"")
    
    title = sys.argv[sys.argv.index("--title") + 1]
    details = sys.argv[sys.argv.index("--details") + 1]
    
    log_file = WIKI_ROOT / "log.md"
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"\n## {title}\n\n")
        f.write(f"{details}\n\n")
        f.write(f"---\n\n")
        f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    
    log(f"✓ Added to {log_file}")


def read_note_body(filepath):
    """Return the text of a markdown file without its frontmatter block."""
    with open(filepath, "r", encoding="utf-8-sig") as f:
        text = f.read()
    return FRONTMATTER_RE.sub("", text, count=1).strip("\n")


def export_wiki(output):
    """Write every compiled Wiki note, with its metadata and text, to a JSON file."""
    log("Exporting Wiki notes...\n")

    notes = []
    for name in ("Topics", "Concepts", "Entities", "Projects", "Logs"):
        for filepath in sorted(list_files(WIKI_ROOT / name)):
            # index.md files are generated by build, not notes
            if filepath.name == "index.md":
                continue
            metadata = read_yaml_frontmatter(filepath)
            title = metadata.get("title") or metadata.get("Title") or filepath.stem
            notes.append({
                "path": "Wiki/" + filepath.relative_to(WIKI_ROOT).as_posix(),
                "title": str(title),
                "metadata": metadata,
                "content": read_note_body(filepath),
            })

    # Serialize before opening the file, so a bad note keeps the previous export
    data = json.dumps({"notes": notes}, ensure_ascii=False, indent=2) + "\n"
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(data, encoding="utf-8")
    except OSError as e:
        die(f"Cannot write export: {e}")

    log(f"✓ Exported {len(notes)} note(s) to {output}")


def main():
    # Piped output on Windows defaults to cp1252, which cannot print "✓"
    sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="LLM Wiki Tool")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # doctor
    subparsers.add_parser("doctor", help="Non-mutating health check")
    
    # build
    subparsers.add_parser("build", help="Generate catalog and indexes")
    
    # lint
    subparsers.add_parser("lint", help="Validate Wiki note frontmatter")
    
    # source-scan
    scan_parser = subparsers.add_parser("source-scan", help="List and scan sources")
    scan_parser.add_argument("--update", action="store_true", help="Update source manifest")
    scan_parser.add_argument("--accept-covered", action="store_true", help="Accept covered sources")
    
    # source-lint
    subparsers.add_parser("source-lint", help="Validate source frontmatter and coverage")
    
    # source-delta
    subparsers.add_parser("source-delta", help="Show unprocessed sources")
    
    # source-coverage
    subparsers.add_parser("source-coverage", help="Show source coverage")
    
    # search-catalog
    search_parser = subparsers.add_parser("search-catalog", help="Search catalog")
    search_parser.add_argument("--query", required=True, help="Search query")
    
    # log
    log_parser = subparsers.add_parser("log", help="Add log entry")
    log_parser.add_argument("--title", required=True, help="Title")
    log_parser.add_argument("--details", required=True, help="Details")

    # export
    export_parser = subparsers.add_parser("export", help="Export Wiki notes to JSON")
    export_parser.add_argument("--output", type=Path, default=DEFAULT_EXPORT,
                               help="JSON file to write (default: exports/wiki.json)")
    
    args = parser.parse_args()
    
    if args.command == "doctor":
        doctor()
    elif args.command == "build":
        build()
    elif args.command == "lint":
        lint()
    elif args.command == "source-scan":
        source_scan()
    elif args.command == "source-lint":
        source_lint()
    elif args.command == "source-delta":
        source_delta()
    elif args.command == "source-coverage":
        source_coverage()
    elif args.command == "search-catalog":
        search_catalog()
    elif args.command == "log":
        log_entry()
    elif args.command == "export":
        export_wiki(args.output)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
