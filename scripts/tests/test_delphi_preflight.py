"""Tests for scripts/delphi/preflight.py: environment checks before a panel batch (protocol 8.5 step 3, 8.8)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import preflight as pf  # noqa: E402


def test_advisor_needs_an_attestation():
    """Tool processes do not see the user's CLAUDE_CODE_* variables (checked 2026-11-29), so the main session
    attests that its own advisor() call failed right before the batch."""
    assert pf.check_advisor(attested=True) == []
    assert any("advisor" in p for p in pf.check_advisor(attested=False))


def test_env_ok_without_overrides():
    assert pf.check_env({"PATH": "x"}) == []


def test_env_rejects_effort_and_model_overrides():
    env = {"CLAUDE_CODE_EFFORT_LEVEL": "high", "CLAUDE_CODE_SUBAGENT_MODEL": "haiku", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}
    assert len(pf.check_env(env)) == 3


def test_cli_without_attestation_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(pf, "check_tree", lambda porcelain: [])
    monkeypatch.setattr(pf, "check_active_round", lambda root: [])
    assert pf.main([]) == 1
    assert pf.main(["--advisor-unavailable"]) == 0


def test_tree_must_be_clean():
    assert pf.check_tree("") == []
    assert pf.check_tree(" M CLAUDE.md\n") != []


def test_active_round_must_be_none_before_the_batch(tmp_path):
    f = tmp_path / "materials" / "delphi" / "ACTIVE_ROUND"
    f.parent.mkdir(parents=True)
    f.write_text("NONE")
    assert pf.check_active_round(tmp_path) == []
    f.write_text("R1")
    assert pf.check_active_round(tmp_path) != []
