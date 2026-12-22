"""Tests for scripts/wiki_tool.py and the pre-commit hook."""
import io
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts import wiki_tool
from scripts.wiki_tool import read_yaml_frontmatter

REPO = Path(__file__).resolve().parent
FIXTURES = REPO / "tests" / "fixtures"
HOOK = REPO / ".githooks" / "pre-commit"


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


def run_hook(repo, failing_command=""):
    """Run the real pre-commit hook in a new repo whose wiki_tool.py is a stub.

    The stub logs each command to calls.txt and fails on failing_command.
    Returns the finished process and the commands that ran.
    """
    (repo / "scripts").mkdir(parents=True)
    (repo / "scripts" / "wiki_tool.py").write_text(
        "import sys\n"
        "with open('calls.txt', 'a') as f:\n"
        "    f.write(sys.argv[1] + '\\n')\n"
        f"sys.exit(sys.argv[1] == {failing_command!r})\n",
        encoding="utf-8",
    )
    hook = repo / ".githooks" / "pre-commit"
    hook.parent.mkdir()
    hook.write_bytes(HOOK.read_bytes())
    hook.chmod(0o755)

    # The hook must find the repo itself, not inherit VAULT_ROOT
    env = {k: v for k, v in os.environ.items() if k != "VAULT_ROOT" and not k.startswith("GIT_")}
    subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True)
    result = subprocess.run(
        ["git", "-c", "core.hooksPath=.githooks", "hook", "run", "pre-commit"],
        cwd=repo, env=env, capture_output=True, encoding="utf-8",
    )
    return result, (repo / "calls.txt").read_text().split()


def test_pre_commit_hook_runs_every_check_in_path_with_spaces(tmp_path):
    result, calls = run_hook(tmp_path / "my vault")

    assert result.returncode == 0, result.stderr
    assert calls == ["build", "lint", "source-lint"]


def test_pre_commit_hook_fails_when_a_check_fails(tmp_path):
    result, calls = run_hook(tmp_path / "vault", failing_command="lint")

    assert result.returncode != 0
    assert calls == ["build", "lint"]


def test_installer_writes_the_same_pre_commit_hook():
    installer = (REPO / "scripts" / "install_hooks.sh").read_text(encoding="utf-8")
    template = installer.split("<< 'EOF'\n")[1].split("EOF\n")[0]

    assert template == HOOK.read_text(encoding="utf-8")
