"""Offline tests for scripts/llm/real_tutor_run.py: argument handling and pure helpers (no API, no database)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "llm"))

import real_tutor_run as rtr  # noqa: E402


def test_pause_default_zero_and_value():
    assert rtr.parse_args([]).pause == 0
    assert rtr.parse_args(["--pause", "7"]).pause == 7.0
    assert rtr.parse_args(["--pause", "6.5", "--dry-run"]).pause == 6.5


def test_pause_must_not_be_negative():
    with pytest.raises(SystemExit):
        rtr.parse_args(["--pause", "-1"])


def test_fixed_scenario_set():
    sc = rtr.scenarios()
    assert len(sc) == 24 and len({s["scenario_id"] for s in sc}) == 24
    assert {s["task_slug"] for s in sc} == {"if-else-01", "for-range-01", "list-filter-sum-01"}


def test_scrub_problems_names_only():
    secrets_ = {"KEY": "abc123secret"}
    assert rtr.scrub_problems("clean text https://example.org", secrets_) == []
    assert rtr.scrub_problems("has abc123secret", secrets_) == ["KEY"]
    assert rtr.scrub_problems('path "C:\\Users\\x"', secrets_) == ["absolute path"]
