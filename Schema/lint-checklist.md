# Lint Checklist

## Compiled Wiki Notes

Before committing any compiled Wiki note to `Wiki/`, verify:

- [ ] **Tag validation**: Exactly one allowed tag: `topic`, `concept`, `entity`, `project`, or `log`
- [ ] **Source count match**: `source_count` equals the number of entries in `sources` array
- [ ] **Source links exist**: All paths in `sources` array point to existing files under `Raw/Sources/`
- [ ] **Required fields present**: `tags`, `topics`, `status`, `created`, `updated`, `sources`, `source_count`, `aliases`
- [ ] **Date format**: `created` and `updated` are in YYYY-MM-DD format
- [ ] **No duplicate notes**: Check for notes with identical titles or content in the same folder
- [ ] **Frontmatter order**: Frontmatter appears at the very top of the file, before any text
- [ ] **No trailing whitespace**: Remove extra spaces at end of lines
- [ ] **No blank lines in frontmatter**: Frontmatter should be continuous YAML block

## Raw Source Notes

Before committing any Raw source to `Raw/Sources/`, verify:

- [ ] **Title field present**: Short descriptive title
- [ ] **Author field present**: Creator of the source
- [ ] **Reference field present**: URL, citation, or identifier
- [ ] **ContentType array present**: Array of content types
- [ ] **Created field present**: Date in YYYY-MM-DD format
- [ ] **Processed field present**: Boolean indicating compilation status
- [ ] **tags array present**: Must include `"source"`
- [ ] **Frontmatter at top**: Frontmatter appears before any text content
- [ ] **No duplicate sources**: Check for sources with identical titles or content

## Source Manifest (`Schema/source-manifest.jsonl`)

Verify each entry:

- [ ] **Path exists**: Each `path` in manifest points to an existing file
- [ ] **Processed flag accurate**: `processed` is `true` only if Wiki notes exist
- [ ] **Coverage accurate**: `covered_by` array matches actual Wiki notes linking to this source
- [ ] **Updated date valid**: Date is in YYYY-MM-DD format
- [ ] **No orphan sources**: All `Raw/Sources/` files are either in manifest or clearly unprocessed

## Catalog (`Wiki/catalog.jsonl`)

Verify each entry:

- [ ] **Path matches file**: Each `path` in catalog points to an existing file in `Wiki/`
- [ ] **Title matches file**: `title` matches the first heading in the file
- [ ] **Tag is valid**: `tag` is one of: `topic`, `concept`, `entity`, `project`, `log`
- [ ] **Topics array present**: Even if empty, `topics` should be an array
- [ ] **Sources array present**: Even if empty, `sources` should be an array
- [ ] **Updated date valid**: Date is in YYYY-MM-DD format
- [ ] **No duplicate entries**: No two catalog entries for the same file

## Index Files

Verify index files in `Wiki/` folders:

- [ ] **Index exists**: Each `Wiki/*/` folder has an `index.md` file
- [ ] **Links valid**: All links in index.md point to existing files
- [ ] **Sorted alphabetically**: Notes are listed in alphabetical order by title
- [ ] **Status badges present**: Notes show current status (seed, draft, review, published)
- [ ] **Source links included**: Index shows which sources contribute to each note

## General Repository Health

- [ ] **No secrets**: No passwords, API keys, or private data in committed files
- [ ] **No local paths**: No machine-specific paths in committed files
- [ ] **No binary files**: No unexpected binary data in text files
- [ ] **Git hooks working**: Pre-commit hook passes all checks
- [ ] **Lint passes**: `python3 scripts/wiki_tool.py lint` returns success
- [ ] **Source lint passes**: `python3 scripts/wiki_tool.py source-lint` returns success
- [ ] **Doctor passes**: `python3 scripts/wiki_tool.py doctor` returns success
- [ ] **Audit passes**: `python3 scripts/audit_public.py` returns success

## Common Lint Errors

| Error | Fix |
|-------|-----|
| `source_count mismatch` | Update `source_count` to match `sources` array length |
| `missing source file` | Add missing source to `Raw/Sources/` or remove from `sources` array |
| `invalid tag` | Change tag to one of: `topic`, `concept`, `entity`, `project`, `log` |
| `missing required field` | Add the missing field to frontmatter |
| `invalid date format` | Convert date to YYYY-MM-DD format |
| `duplicate note` | Merge or delete duplicate content |
| `orphan source` | Add Wiki note covering the source or mark as unprocessed |
