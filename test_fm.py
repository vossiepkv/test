"""Tests for front matter reading and lint output in scripts/wiki_tool.py."""
import io
import sys
from pathlib import Path

import pytest

from scripts import wiki_tool
from scripts.wiki_tool import read_yaml_frontmatter

FIXTURES = Path(__file__).resolve().parent / "tests" / "fixtures"


def test_normal_frontmatter():
    # The date stays a string, and an empty list field becomes [].
    assert read_yaml_frontmatter(FIXTURES / "normal.md") == {
        "title": "Sample Note",
        "status": "draft",
        "created": "2024-01-15",
        "source_count": 2,
        "Processed": False,
        "aliases": [],
    }


def test_no_frontmatter_returns_empty_dict():
    assert read_yaml_frontmatter(FIXTURES / "no_frontmatter.md") == {}


def test_lists_and_quoted_values():
    assert read_yaml_frontmatter(FIXTURES / "lists_and_quotes.md") == {
        "title": "Quoted: with a colon",
        "subtitle": "Single quoted",
        "version": "42",
        "tags": ["topic"],
        "topics": ["knowledge management", "second brain", "plain item"],
        "aliases": ["one, with comma", "two", "three"],
        "sources": [],
    }


def test_invalid_yaml_exits_and_names_the_file(tmp_path, capsys):
    note = tmp_path / "broken.md"
    note.write_text("---\ntags: [unclosed\n---\n", encoding="utf-8")

    with pytest.raises(SystemExit):
        read_yaml_frontmatter(note)

    assert "broken.md" in capsys.readouterr().err


def test_lint_prints_success_when_output_is_cp1252(tmp_path, monkeypatch):
    output = io.BytesIO()
    stdout = io.TextIOWrapper(output, encoding="cp1252")
    monkeypatch.setattr(wiki_tool, "WIKI_ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["wiki_tool.py", "lint"])
    monkeypatch.setattr(sys, "stdout", stdout)

    wiki_tool.main()

    stdout.flush()
    assert "✓ All compiled Wiki notes passed lint!" in output.getvalue().decode("utf-8")
