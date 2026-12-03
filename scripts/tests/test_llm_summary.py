"""Tests for scripts/llm/llm_summary.py: the pure outcome classifier and counts of a real-tutor run (R1-003)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "llm"))

import llm_summary  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "llm" / "run.jsonl"


def rows():
    return llm_summary.read_jsonl(FIXTURE)


@pytest.mark.parametrize("source, reason, flags, expected", [
    ("llm", None, [], "shown"),
    ("llm", None, ["no_refs"], "labelled"),
    ("llm", None, ["invalid_refs"], "labelled"),
    ("rules", "rejected_refs", ["hint_level_exceeded"], "replaced"),
    ("rules", "guard:answer_leak", ["answer_leak"], "replaced"),
    ("rules", "bad_response", [], "replaced"),
    ("rules", "all_models_failed", [], "api_error"),
    ("rules", "llm_disabled", [], "other"),
    ("rules", "internal_error", [], "other"),
])
def test_classify(source, reason, flags, expected):
    assert llm_summary.classify({"source": source, "fallback_reason": reason, "flags": flags}) == expected


def test_summary_counts_from_fixture():
    s = llm_summary.summarize(rows())
    assert s["run_date"] == "2026-12-02"
    assert s["models_configured"] == ["model-a", "model-b"]
    assert s["total"] == 7
    assert s["scenarios"] == 1                                  # declared scenario lines, not calls
    assert s["by_outcome"] == {"shown": 1, "labelled": 2, "replaced": 3, "api_error": 1, "other": 0}
    assert s["replaced_reasons"] == {"bad_response": 1, "guard": 1, "rejected_refs": 1}
    assert s["guard_codes"] == {"code_too_long": 1, "solution_like": 1}
    assert s["labelled_flags"] == {"invalid_refs": 1, "no_refs": 1}
    assert s["by_model"] == {"model-a": 5, "model-b": 1, "none": 1}       # the model whose reply was used
    assert s["models_used"] == ["model-a", "model-b"]
    assert s["by_scenario_type"]["why"] == {"shown": 1, "replaced": 1}
    assert s["by_scenario_type"]["hint"] == {"labelled": 1, "api_error": 1}
    assert s["by_task"]["t2"] == {"replaced": 2, "api_error": 1, "labelled": 1}
    assert s["api_attempts"] == 9
    assert s["api_attempt_errors"] == {"429 RESOURCE_EXHAUSTED": 2, "503 UNAVAILABLE": 1}
    assert s["calls_with_model_errors"] == 2


def test_summary_is_json_serialisable_and_deterministic():
    a = json.dumps(llm_summary.summarize(rows()), sort_keys=True)
    b = json.dumps(llm_summary.summarize(list(reversed(rows()))), sort_keys=True)
    assert a == b


def test_summary_of_empty_run():
    s = llm_summary.summarize([])
    assert s["total"] == 0 and s["by_outcome"]["shown"] == 0 and s["models_used"] == []
