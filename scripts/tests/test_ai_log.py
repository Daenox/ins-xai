"""Tests for scripts/logs/ai_log.py — append-only AI-use log (JSON lines)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "logs"))

import ai_log  # noqa: E402


def test_append_writes_one_json_line_with_required_fields(tmp_path):
    path = ai_log.append(tmp_path, actor="main", model="claude-opus-5-5", effort="xhigh",
                         kind="code", inputs="plan Task 0.1", outputs="scripts/git/git_guard.py",
                         commit="abc123", human_review="pending")
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    for key in ("ts", "actor", "model", "effort", "kind", "inputs", "outputs", "commit", "human_review"):
        assert key in entry
    assert path.name == "main.jsonl"


def test_append_is_append_only(tmp_path):
    ai_log.append(tmp_path, actor="w1", model="m", effort="low", kind="text", inputs="a", outputs="b")
    ai_log.append(tmp_path, actor="w1", model="m", effort="low", kind="text", inputs="c", outputs="d")
    lines = (tmp_path / "w1.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(x)["inputs"] for x in lines] == ["a", "c"]


def test_ukrainian_text_is_stored_readably(tmp_path):
    ai_log.append(tmp_path, actor="main", model="m", effort="low", kind="text",
                  inputs="розділ 1.3", outputs="чернетка")
    assert "розділ 1.3" in (tmp_path / "main.jsonl").read_text(encoding="utf-8")
