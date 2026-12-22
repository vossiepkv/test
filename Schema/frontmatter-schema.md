# Frontmatter Schema

## Compiled Wiki Notes

All compiled Wiki notes under `Wiki/` must include the following frontmatter fields:

```yaml
---
tags:
  - "concept"  # One of: topic, concept, entity, project, log
topics: []
status: seed
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: []
source_count: 0
aliases: []
---
```

### Required Fields

- **tags**: Exactly one allowed tag: `topic`, `concept`, `entity`, `project`, or `log`
- **topics**: Array of topic strings (for cross-referencing)
- **status**: `seed` (new), `draft`, `review`, or `published`
- **created**: Date note was first created (YYYY-MM-DD)
- **updated**: Date note was last modified (YYYY-MM-DD)
- **sources**: Array of paths to Raw source files (must exist under `Raw/Sources/`)
- **source_count**: Integer count of entries in `sources` array (must match)
- **aliases**: Array of alternative names for the note

### Compiled Note Tags

Allowed values for the `tags` field:

- `topic`: A recurring subject area or domain
- `concept`: A principle, idea, or mental model
- `entity`: A person, organization, or thing
- `project`: A work item or initiative
- `log`: A chronological record or journal entry

### Source Links

Every `sources` entry must:
- Point to a file under `Raw/Sources/`
- Be a valid file path (relative to vault root)
- Match a corresponding file on disk

## Raw Source Notes

All source notes under `Raw/Sources/` must include:

```yaml
---
Title: ""
Author: ""
Reference: ""
ContentType:
  - "markdown"
Created: YYYY-MM-DD
Processed: false
tags:
  - "source"
---
```

### Required Fields

- **Title**: Short descriptive title of the source
- **Author**: Person or entity that created the source
- **Reference**: URL, citation, or identifier linking to the source
- **ContentType**: Array of content types (e.g., `"markdown"`, `"pdf"`, `"video"`)
- **Created**: Date the source was captured/created (YYYY-MM-DD)
- **Processed**: Boolean indicating if this source has been compiled into Wiki notes
- **tags**: Always include `"source"`; may include additional tags

## Naming Conventions

See `Schema/naming-conventions.md` for detailed rules.
