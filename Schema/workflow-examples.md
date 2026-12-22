# Workflow Examples

## Ingest Workflow

When adding a new source:

1. Place cleaned Markdown in `Raw/Sources/`
2. Run `search-catalog` for related existing topics
3. Open only the most relevant compiled Wiki notes
4. Create or update focused notes in `Wiki/`
5. Add Raw source links to `sources` array
6. Keep `source_count` accurate
7. Run maintenance commands:

```bash
python3 scripts/wiki_tool.py build
python3 scripts/wiki_tool.py lint
python3 scripts/wiki_tool.py source-scan --update --accept-covered
python3 scripts/wiki_tool.py source-lint
```
8. Add a log entry if the ingest meaningfully changed the Wiki

## Query Workflow

When answering a question from the Wiki:

1. Start with `Wiki/index.md`
2. Search the catalog:

```bash
python3 scripts/wiki_tool.py search-catalog --query "user topic"
```
3. Open the most relevant Wiki notes
4. Open Raw sources only when the compiled note is insufficient or source-level verification is needed
5. Cite both the compiled note and Raw source when the answer depends on source material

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

## Note Creation Flow

### Creating a New Concept Note

1. Copy `_templates/concept-note.md` to `Wiki/Concepts/new-concept.md`
2. Fill in frontmatter:
   - Set `tags: ["concept"]`
   - Add relevant `topics`
   - Leave `sources` empty initially
   - Set `source_count: 0`
3. Write the concept content
4. Run `python3 scripts/wiki_tool.py lint` to validate
5. Add to `sources` when linked to Raw sources
6. Update `source_count` and `updated` date

### Creating a New Topic Note

1. Copy `_templates/topic-note.md` to `Wiki/Topics/new-topic.md`
2. Fill in frontmatter with `tags: ["topic"]`
3. Write content summarizing the topic
4. Link to relevant concepts via `topics` array
5. Validate with lint command

### Creating a Project Note

1. Copy `_templates/project-note.md` to `Wiki/Projects/new-project.md`
2. Fill in frontmatter with `tags: ["project"]`
3. Document project scope, goals, and status
4. Link related concepts and entities

## Compilation Flow

When compiling from Raw to Wiki:

1. Read Raw source from `Raw/Sources/`
2. Identify extractable, reusable knowledge
3. Create focused Wiki notes (avoid duplicating entire sources)
4. Link each Wiki note to its Raw source via `sources` array
5. Ensure `source_count` matches array length
6. Run `build` to update catalog and indexes
7. Run `lint` to validate the new notes
