# LLM Wiki

A small Markdown wiki. Raw sources live in `Raw/Sources/`, and the notes compiled from them live in `Wiki/`.

## What `scripts/wiki_tool.py` does

It is a command-line tool that checks the wiki's notes and sources, builds its indexes and searches it. It reads the YAML front matter at the top of each Markdown file.

| Command | What it does |
|---------|--------------|
| `doctor` | Checks the Python version and folder structure, without changing anything |
| `build` | Generates `Wiki/catalog.jsonl` and the index pages |
| `lint` | Checks the front matter of the notes in `Wiki/` |
| `source-scan` | Lists raw sources; add `--update` to update the source manifest |
| `source-lint` | Checks the front matter and coverage of raw sources |
| `source-delta` | Lists raw sources missing from the manifest |
| `source-coverage` | Shows which raw sources are covered by wiki notes |
| `search-catalog` | Searches the catalog, using `--query "text"` (run `build` first) |
| `log` | Adds an entry to `Wiki/log.md`, using `--title` and `--details` |

See [Schema/command-reference.md](Schema/command-reference.md) for details.

## Setup

You need Python 3.8 or newer, PyYAML, and pytest for the tests:

```
python -m pip install pyyaml pytest
```

Run the commands below from the project folder.

## Run the lint

```
python scripts/wiki_tool.py lint
```

This checks that each note has the required fields and an allowed tag, that `source_count` matches its list of sources, and that those sources exist. It exits with code 1 if it finds a problem.

## Run the tests

```
python -m pytest test_fm.py
```
