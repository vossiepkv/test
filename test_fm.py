"""Tests for scripts/wiki_tool.py and the pre-commit hook that runs it."""
import io
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import wiki_tool
from scripts.wiki_tool import read_yaml_frontmatter

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "tests" / "fixtures"
HOOK = ROOT / ".githooks" / "pre-commit"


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


VALID_NOTE = """---
tags: [topic]
topics: []
status: draft
created: 2024-01-15
updated: 2024-01-15
sources: []
source_count: 0
aliases: []
---
"""


def run_lint(vault, monkeypatch, notes, *options):
    """Run lint through main() on a temporary vault holding the given notes."""
    for path, text in notes.items():
        note = vault / "Wiki" / path
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(text, encoding="utf-8")
    monkeypatch.setattr(wiki_tool, "VAULT_ROOT", vault)
    monkeypatch.setattr(wiki_tool, "WIKI_ROOT", vault / "Wiki")
    monkeypatch.setattr(sys, "argv", ["wiki_tool.py", "lint", *options])
    wiki_tool.main()


# Notes in more than one folder, plus a file lint does not check
SEVERAL_NOTES = {
    "Topics/a.md": VALID_NOTE,
    "Topics/b.md": VALID_NOTE,
    "Logs/c.md": VALID_NOTE,
    "index.md": "# Index\n",
}


@pytest.mark.parametrize("notes, expected", [({}, 0), (SEVERAL_NOTES, 3)])
def test_lint_count_prints_notes_checked(tmp_path, monkeypatch, capsys, notes, expected):
    run_lint(tmp_path, monkeypatch, notes, "--count")

    lines = capsys.readouterr().out.splitlines()
    assert f"Notes checked: {expected}" in lines
    assert "✓ All compiled Wiki notes passed lint!" in lines


def test_lint_count_includes_failing_notes_and_still_fails(tmp_path, monkeypatch, capsys):
    notes = {"Topics/good.md": VALID_NOTE, "Concepts/bad.md": "no frontmatter\n"}

    with pytest.raises(SystemExit) as exit_info:
        run_lint(tmp_path, monkeypatch, notes, "--count")

    assert exit_info.value.code == 1
    output = capsys.readouterr()
    assert "Notes checked: 2" in output.out.splitlines()
    assert "bad.md" in output.err


def test_lint_without_count_does_not_print_it(tmp_path, monkeypatch, capsys):
    run_lint(tmp_path, monkeypatch, SEVERAL_NOTES)

    assert "Notes checked" not in capsys.readouterr().out


def run_pre_commit(tmp_path, python3_exit, python_exit):
    """Run the hook through git with stand-in python3 and python commands.

    Returns the finished process and the wiki_tool.py calls, as "<python> <command>".
    """
    # A space in the path checks that the hook quotes it
    repo = tmp_path / "my vault"
    hooks = repo / ".githooks"
    hooks.mkdir(parents=True)
    hook = hooks / "pre-commit"
    hook.write_bytes(HOOK.read_bytes())
    hook.chmod(0o755)

    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls = tmp_path / "calls.txt"
    for name, code in (("python3", python3_exit), ("python", python_exit)):
        stub = bin_dir / name
        stub.write_text(
            "#!/bin/sh\n"
            f'[ "$1" = "-c" ] || echo "{name}|$1|$2" >> "$CALLS"\n'
            f"exit {code}\n",
            encoding="utf-8",
            newline="\n",
        )
        stub.chmod(0o755)

    # Drop GIT_* so the tests use the temporary repo even when run from a git hook
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["PATH"] = str(bin_dir) + os.pathsep + env["PATH"]
    env["CALLS"] = calls.as_posix()
    subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=.githooks", "hook", "run", "pre-commit"],
        cwd=repo, env=env, capture_output=True, encoding="utf-8",
    )

    lines = calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []
    commands = []
    for line in lines:
        name, script, command = line.split("|")
        assert Path(script).resolve() == (repo / "scripts" / "wiki_tool.py").resolve()
        commands.append(f"{name} {command}")
    return result, commands


# 127: command not found. 49: the Windows Store shortcut with no Python behind it.
@pytest.mark.parametrize(
    "python3_exit, expected",
    [(0, "python3"), (127, "python"), (49, "python")],
)
def test_pre_commit_picks_a_working_python(tmp_path, python3_exit, expected):
    result, commands = run_pre_commit(tmp_path, python3_exit, python_exit=0)

    assert result.returncode == 0, result.stderr
    assert commands == [f"{expected} build", f"{expected} lint", f"{expected} source-lint"]


def test_pre_commit_fails_when_no_python_works(tmp_path):
    result, commands = run_pre_commit(tmp_path, python3_exit=127, python_exit=127)

    assert result.returncode != 0
    assert "neither python3 nor python works" in result.stderr
    assert commands == []


def test_install_script_writes_the_same_pre_commit_hook():
    installer = (ROOT / "scripts" / "install_hooks.sh").read_text(encoding="utf-8")
    embedded = installer.split("<< 'EOF'\n")[1].split("\nEOF\n")[0] + "\n"
    assert embedded == HOOK.read_text(encoding="utf-8")
