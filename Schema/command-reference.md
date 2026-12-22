# Command Reference

## Overview

This document describes all commands available in `scripts/wiki_tool.py`.

## Commands

### doctor

Run a non-mutating health check.

```bash
python3 scripts/wiki_tool.py doctor
```

**Purpose**: Verify system health without making changes.

**Checks**:
- Python version (3.8+ required)
- Folder structure
- Catalog and manifest existence
- Note and source counts

**Exit**: 0 if healthy, 1 if issues found

---

### build

Generate catalog and index files.

```bash
python3 scripts/wiki_tool.py build
```

**Purpose**: Create/up-to-date machine-readable catalog and human-readable indexes.

**Generates**:
- `Wiki/catalog.jsonl` - Machine-readable catalog of all Wiki notes
- `Wiki/index.md` - Main index page
- `Wiki/*/index.md` - Per-folder index files

**When to run**: Before every commit, after adding notes

---

### lint

Validate compiled Wiki note frontmatter.

```bash
python3 scripts/wiki_tool.py lint
```

**Purpose**: Check that all compiled notes follow schema rules.

**Validates**:
- Required frontmatter fields
- Allowed tags (`topic`, `concept`, `entity`, `project`, `log`)
- `source_count` matches `sources` array length
- Source links point to existing files

**Exit**: 0 if all pass, 1 if errors found

---

### source-scan

List and scan Raw sources.

```bash
python3 scripts/wiki_tool.py source-scan
```

Updates the source manifest after Wiki notes cover Raw sources.

```bash
python3 scripts/wiki_tool.py source-scan --update --accept-covered
```

**Purpose**: List sources and optionally update the manifest.

**Flags**:
- `--update`: Update manifest with current sources
- `--accept-covered`: Mark sources as covered if Wiki notes exist

**When to run**: After source ingestion

---

### source-lint

Validate source frontmatter and coverage state.

```bash
python3 scripts/wiki_tool.py source-lint
```

**Purpose**: Check that all Raw sources follow schema rules.

**Validates**:
- Required frontmatter fields
- Tags include `"source"`
- Processed sources have Wiki coverage

**Exit**: 0 if all pass, 1 if errors found

---

### source-delta

Show Raw sources not represented in manifest.

```bash
python3 scripts/wiki_tool.py source-delta
```

**Purpose**: Identify sources that need processing.

**Output**: List of unregistered sources

---

### source-coverage

Show which Raw sources are covered by compiled Wiki notes.

```bash
python3 scripts/wiki_tool.py source-coverage
```

**Purpose**: Track ingestion progress.

**Output**: Each source with coverage status

---

### search-catalog

Search compiled Wiki notes through the catalog.

```bash
python3 scripts/wiki_tool.py search-catalog --query "search term"
```

**Purpose**: Find relevant notes by keyword.

**Searches**: Title, tag, topics, and sources

**Example**:
```bash
python3 scripts/wiki_tool.py search-catalog --query "llm wiki"
```

---

### log

Append entry to Wiki/log.md.

```bash
python3 scripts/wiki_tool.py log --title "title" --details "details"
```

**Purpose**: Record maintenance or ingestion activities.

**Example**:
```bash
python3 scripts/wiki_tool.py log --title "ingest-why-llm-wiki" --details "Added source and compiled 3 concept notes"
```

---

### export

Export compiled Wiki notes to one JSON file.

```bash
python3 scripts/wiki_tool.py export
python3 scripts/wiki_tool.py export --output path/to/file.json
```

**Purpose**: Give other programs the full notes, both metadata and text.

**Includes**: Notes in `Wiki/` (Topics, Concepts, Entities, Projects, Logs). Raw sources and generated `index.md` files are left out, but source paths still appear in each note's metadata.

**Flags**:
- `--output`: File to write, replaced if it exists (default: `exports/wiki.json`, ignored by git)

**Format**:
```json
{
  "notes": [
    {
      "path": "Wiki/Topics/example.md",
      "title": "Example",
      "metadata": {"tags": ["topic"], "status": "seed"},
      "content": "# Example\n\nNote text in Markdown."
    }
  ]
}
```

---

## Maintenance Gate

Before every meaningful commit, run:

```bash
python3 scripts/wiki_tool.py doctor
python3 scripts/wiki_tool.py build
python3 scripts/wiki_tool.py lint
python3 scripts/wiki_tool.py source-lint
python3 scripts/audit_public.py
```

After source ingestion, also run:

```bash
python3 scripts/wiki_tool.py source-scan --update --accept-covered
python3 scripts/wiki_tool.py source-lint
```

---

## Pre-commit Hook

The pre-commit hook runs automatically before each commit (if enabled):

```bash
python3 scripts/wiki_tool.py build
python3 scripts/wiki_tool.py lint
python3 scripts/wiki_tool.py source-lint
```

To enable:

```bash
git config core.hooksPath .githooks
```

Or install via:

```bash
bash scripts/install_hooks.sh
```

---

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Error or validation failed |

---

## Quick Reference

| Goal | Command |
|------|---------|
| Health check | `doctor` |
| Generate indexes | `build` |
| Validate Wiki notes | `lint` |
| Validate sources | `source-lint` |
| Search notes | `search-catalog --query "text"` |
| Add log entry | `log --title "X" --details "Y"` |
| Export notes to JSON | `export` |
| Full maintenance | Run all commands in maintenance gate |
