"""Tests for scripts/git/git_guard.py — pre-commit guard over STAGED blobs."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "git"))

import git_guard  # noqa: E402


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "t@example.invalid")
    git(tmp_path, "config", "user.name", "t")
    return tmp_path


def stage(repo, rel, content):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        p.write_bytes(content)
    else:
        p.write_text(content, encoding="utf-8")
    git(repo, "add", "-f", rel)


def test_clean_staged_tree_has_no_problems(repo):
    stage(repo, "notes/readme.md", "Звичайний текст без секретів.\n")
    assert git_guard.scan(repo) == []


def test_blocks_dotenv_file(repo):
    stage(repo, "Project/.env", "SECRET_KEY=abc\n")
    problems = git_guard.scan(repo)
    assert any("Project/.env" in p for p in problems)


def test_blocks_settings_local_json_even_in_hidden_dir(repo):
    stage(repo, "sub/.claude/settings.local.json", "{}\n")
    problems = git_guard.scan(repo)
    assert any("settings.local.json" in p for p in problems)


def test_blocks_sqlite_db(repo):
    stage(repo, "Project/ins.db", b"SQLite format 3\x00")
    assert any("ins.db" in p for p in git_guard.scan(repo))


def test_blocks_google_api_key_pattern(repo):
    stage(repo, "a.txt", "key = AIza" + "B" * 35 + "\n")
    assert any("a.txt" in p and "secret" in p for p in git_guard.scan(repo))


def test_blocks_anthropic_and_github_tokens(repo):
    stage(repo, "b.txt", "x sk-ant-api03-" + "A" * 20 + "\n")
    stage(repo, "c.txt", "ghp_" + "C" * 36 + "\n")
    problems = git_guard.scan(repo)
    assert any("b.txt" in p for p in problems)
    assert any("c.txt" in p for p in problems)


def test_blocks_gemini_key_assignment_but_not_placeholder_name(repo):
    stage(repo, "d.cfg", "GEMINI_API_" + "KEY=realvalue123456\n")
    stage(repo, "e.md", "Set GEMINI_API_KEY in your .env file.\n")
    problems = git_guard.scan(repo)
    assert any("d.cfg" in p for p in problems)
    assert not any("e.md" in p for p in problems)


def test_example_placeholder_value_is_allowed(repo):
    stage(repo, "Project/.env.example", "GEMINI_API_KEY=your-gemini-api-key\n")
    assert git_guard.scan(repo) == []


def test_blocks_private_key_block(repo):
    stage(repo, "k.pem.txt", "-----BEGIN RSA " + "PRIVATE KEY-----\nMII\n")
    assert any("k.pem.txt" in p for p in git_guard.scan(repo))


def test_blocks_file_over_size_limit(repo):
    stage(repo, "big.bin", b"0" * 2048)
    problems = git_guard.scan(repo, max_bytes=1024)
    assert any("big.bin" in p and "size" in p for p in problems)


def test_only_staged_content_is_scanned(repo):
    stage(repo, "f.txt", "clean\n")
    (repo / "f.txt").write_text("ghp_" + "D" * 36 + "\n", encoding="utf-8")  # unstaged change
    assert git_guard.scan(repo) == []


def test_deleted_files_are_ignored(repo):
    stage(repo, "g.txt", "clean\n")
    git(repo, "commit", "-q", "-m", "init")
    git(repo, "rm", "-q", "g.txt")
    assert git_guard.scan(repo) == []


def test_blocks_delphi_canary_left_in_claude_md_or_dot_claude(repo):
    # a session cut off between `canaries.py plant` and `remove` must not commit canary K2 (protocol §9.1)
    stage(repo, "CLAUDE.md", "# CLAUDE.md\r\nDLPH-0A1B2C3D\r\n")
    stage(repo, ".claude/agents/x.md", "DLPH-FFFF0000\n")
    problems = git_guard.scan(repo)
    assert any(p.startswith("CLAUDE.md") and "canary" in p for p in problems)
    assert any(p.startswith(".claude/agents/x.md") and "canary" in p for p in problems)


def test_delphi_canary_elsewhere_and_the_placeholder_form_are_allowed(repo):
    stage(repo, "materials/delphi/S0/denied/probe.txt", "DLPH-989DD071\n")
    stage(repo, "docs/CLAUDE.md", "рядки вигляду DLPH-XXXXXXXX, де X — шістнадцяткові символи\n")
    assert git_guard.scan(repo) == []
