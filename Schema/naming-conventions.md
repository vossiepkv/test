# Naming Conventions

## File Naming

### Wiki Notes

**Pattern**: `lowercase-with-dashes.md`

Examples:
- `Wiki/Concepts/llm-wiki-overview.md`
- `Wiki/Topics/obsidian-notes.md`
- `Wiki/Entities/john-doe.md`
- `Wiki/Projects/personal-wiki.md`
- `Wiki/Logs/weekly-review-2024-01-15.md`

**Rules**:
- Lowercase letters only
- Use dashes (`-`) for word separation
- No underscores, spaces, or special characters
- No file extensions in the name (just `.md`)
- No leading or trailing dashes
- No consecutive dashes

### Raw Sources

**Pattern**: `lowercase-with-dashes.md`

Examples:
- `Raw/Sources/why-llm-wiki-article.md`
- `Raw/Sources/meeting-notes-2024-01-15.md`
- `Raw/Sources/video-transcript-intro.md`

**Same rules as Wiki notes**.

### Templates

**Pattern**: `_templates/note-type.md`

Examples:
- `_templates/source-note.md`
- `_templates/concept-note.md`
- `_templates/topic-note.md`
- `_templates/entity-note.md`
- `_templates/project-note.md`
- `_templates/log-note.md`

### Index Files

**Pattern**: `index.md` (always in each Wiki folder)

Examples:
- `Wiki/Topics/index.md`
- `Wiki/Concepts/index.md`

### Catalog and Manifest

**Fixed names**:
- `Wiki/catalog.jsonl`
- `Schema/source-manifest.jsonl`

## Note Titles

### General Rules

- **Lowercase with dashes**: `my-title-here`
- **No markdown formatting** in the title (no `**bold**`, no `*italic*`)
- **Descriptive and specific**: Avoid vague titles like "notes" or "ideas"
- **Include context when needed**: `llm-wiki-setup-guide` not just `setup-guide`

### Concept Notes

**Pattern**: `concept-name-description.md`

Examples:
- `Wiki/Concepts/llm-wiki-separation.md`
- `Wiki/Concepts/knowledge-compilation.md`
- `Wiki/Concepts/source-traceability.md`

Avoid:
- `Wiki/Concepts/idea.md` (too vague)
- `Wiki/Concepts/llm-wiki.md` (duplicate name with folder)

### Topic Notes

**Pattern**: `topic-name-overview.md`

Examples:
- `Wiki/Topics/obsidian-workflow.md`
- `Wiki/Topics/second-brain.md`
- `Wiki/Topics/productivity-tools.md`

### Entity Notes

**Pattern**: `entity-name-context.md`

Examples:
- `Wiki/Entities/john-doe-author.md`
- `Wiki/Entities/notion-corporation.md`
- `Wiki/Entities/robert-entman.md`

### Project Notes

**Pattern**: `project-name-status.md`

Examples:
- `Wiki/Projects/personal-wiki-v1.md`
- `Wiki/Projects/llm-wiki-implementation.md`
- `Wiki/Projects/book-summary-project.md`

### Log Notes

**Pattern**: `log-type-date.md` or `log-type-topic-date.md`

Examples:
- `Wiki/Logs/weekly-review-2024-01-15.md`
- `Wiki/Logs/ingest-log-2024-01-20.md`
- `Wiki/Logs/maintenance-log-2024-02-01.md`

## Folder Structure

### Wiki Folders

| Folder | Content |
|--------|---------|
| `Wiki/Topics/` | Topic notes - recurring subjects |
| `Wiki/Concepts/` | Concept notes - principles and ideas |
| `Wiki/Entities/` | Entity notes - people, organizations, things |
| `Wiki/Projects/` | Project notes - work items and initiatives |
| `Wiki/Logs/` | Log notes - chronological records |

### Raw Folders

| Folder | Content |
|--------|---------|
| `Raw/Sources/` | Source notes - original captured material |
| `Raw/Files/` | Binary files, PDFs, other non-Markdown sources |

### Schema Folder

| File | Purpose |
|------|---------|
| `frontmatter-schema.md` | YAML frontmatter definitions |
| `workflow-examples.md` | Workflow examples and flows |
| `lint-checklist.md` | Lint validation checklist |
| `naming-conventions.md` | This file |

## Title Case vs Lowercase

- **File names**: Always lowercase with dashes
- **Titles in content**: Use title case or sentence case as appropriate
- **Frontmatter `Title` field**: Lowercase with dashes (matches filename)

## Examples

### Good

```
Wiki/Concepts/llm-wiki-separation.md
Raw/Sources/why-llm-wiki-article.md
Wiki/Topics/obsidian-setup.md
Wiki/Projects/personal-wiki.md
```

### Bad

```
Wiki/Concepts/LLM-Wiki-Separation.md      # uppercase
Wiki/Concepts/llm_wiki_separation.md      # underscores
Wiki/Concepts/LLM Wiki Separation.md      # spaces
Wiki/Concepts/llm-wiki separation.md      # trailing dash
Wiki/Concepts/llm/wiki/separation.md      # nested folders
```
