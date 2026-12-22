# Agent Rules for LLM Wiki

## Overview

This LLM Wiki separates captured source material from compiled knowledge. Follow these rules strictly when interacting with the repository.

## Raw/Wiki Distinction

### `Raw/Sources/` - Source Material ONLY

- **Purpose**: Store original captured content
- **Content**: Raw notes, transcripts, articles, meeting notes
- **Status**: Not compiled into reusable knowledge yet
- **Do NOT**:
  - Edit or rewrite content here
  - Compile knowledge directly in this folder
  - Create reusable notes here
  - Delete sources without creating Wiki notes first

### `Wiki/` - Compiled Knowledge ONLY

- **Purpose**: Store concise, reusable knowledge notes
- **Content**: Focused notes extracted from Raw sources
- **Status**: Ready for querying and reuse
- **Do**:
  - Create new notes here
  - Update existing notes
  - Link to Raw sources
  - Keep claims traceable to sources

## Compilation Rules

### Create Wiki Notes From Raw Sources

1. **Read the Raw source** in `Raw/Sources/`
2. **Identify extractable knowledge**: What reusable insights, concepts, or facts exist?
3. **Create focused Wiki notes** in appropriate `Wiki/*/` folder
4. **DO NOT duplicate entire sources**: Extract only valuable, reusable knowledge
5. **Link each Wiki note** to its Raw source via the `sources` array
6. **Keep `source_count` accurate**: Must match the number of sources linked

### Linking to Sources

Every compiled Wiki note must:
- Include `sources` array with paths to Raw files
- Keep `source_count` equal to the length of `sources` array
- Ensure all source paths point to existing files
- Example:
```yaml
---
tags:
  - "concept"
sources:
  - "Raw/Sources/example.md"
source_count: 1
---
```

## Query Rules

### Search Catalog First

Before opening Raw sources:

1. **Start with `Wiki/index.md`** to understand the knowledge base
2. **Search the catalog**:
   ```bash
   python3 scripts/wiki_tool.py search-catalog --query "user topic"
   ```
3. **Open relevant Wiki notes** from search results
4. **Open Raw sources only when**:
   - The compiled note is insufficient
   - Source-level verification is needed
   - The user explicitly requests it

### Cite Sources

When answering questions:
- Cite the compiled Wiki note
- Cite the Raw source if the answer depends on source material
- Link to both in your response

## Schema Rules

### Frontmatter Validation

All Wiki notes must include:
- `tags`: Exactly one of `topic`, `concept`, `entity`, `project`, `log`
- `topics`: Array of related topics
- `status`: `seed`, `draft`, `review`, or `published`
- `created`: YYYY-MM-DD
- `updated`: YYYY-MM-DD
- `sources`: Array of Raw source paths
- `source_count`: Integer matching `sources` array length
- `aliases`: Array of alternative names

All Raw sources must include:
- `Title`: Short descriptive title
- `Author`: Creator of the source
- `Reference`: URL, citation, or identifier
- `ContentType`: Array of content types
- `Created`: YYYY-MM-DD
- `Processed`: Boolean
- `tags`: Must include `"source"`

### Allowed Tags

Only use these tags for compiled Wiki notes:
- `topic`: Recurring subject area
- `concept`: Principle, idea, or mental model
- `entity`: Person, organization, or thing
- `project`: Work item or initiative
- `log`: Chronological record

## Build Rules

### Before Committing Changes

Always run the maintenance gate:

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

### Commit Rules

1. Run all maintenance checks first
2. Fix any lint errors
3. Commit only after all checks pass
4. Use descriptive commit messages
5. Include tutorial step commits for initial setup

## Citation Rules

### When Citing

- Always cite Raw sources when making claims from source material
- Include the full path in citations
- Keep source links current and valid

### Citation Format

In Wiki note content:
```
[Source: Raw/Sources/example.md]

This concept was extracted from the source material...
```

In frontmatter:
```yaml
sources:
  - "Raw/Sources/example.md"
  - "Raw/Sources/another-source.md"
source_count: 2
```

## No Invention

### Do NOT

- Invent citations or sources
- Create unsupported claims
- Fabricate source information
- Make claims without source backing

### DO

- Only compile knowledge that exists in Raw sources
- Keep claims traceable to sources
- Mark notes as `status: draft` when source backing is incomplete
- Update sources with additional references as needed

## Deterministic Operations

### Build Command

```bash
python3 scripts/wiki_tool.py build
```

**Generates**:
- `Wiki/catalog.jsonl` - Machine-readable catalog of all Wiki notes
- `Wiki/index.md` - Human-readable index
- Per-folder `index.md` files - Folder-level indexes

### Lint Command

```bash
python3 scripts/wiki_tool.py lint
```

**Validates**:
- Frontmatter structure
- Allowed tags
- Source links
- `source_count` accuracy

### Source Commands

```bash
# Scan and update manifest
python3 scripts/wiki_tool.py source-scan --update --accept-covered

# Validate sources
python3 scripts/wiki_tool.py source-lint

# Show unprocessed sources
python3 scripts/wiki_tool.py source-delta

# Show coverage
python3 scripts/wiki_tool.py source-coverage
```

## Error Handling

### If Lint Fails

1. Read the lint error message
2. Check `Schema/lint-checklist.md` for the fix
3. Correct the frontmatter or source links
4. Re-run lint
5. Only commit when lint passes

### If Doctor Fails

1. Review the health check output
2. Fix missing folders or files
3. Re-run doctor
4. Only commit when doctor passes

## Skills Location

Agent skills are located in `.agents/skills/`:

- `llm-wiki-ingest/` - For ingesting new sources
- `llm-wiki-query/` - For querying the Wiki
- `llm-wiki-lint/` - For linting and validation
- `llm-wiki-maintain/` - For maintenance operations

Refer to each skill's `SKILL.md` for specific instructions.
