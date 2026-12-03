"""Tests for scripts/llm/replay_guards.py: offline replay of stored model replies (D58). No network.

The integration test runs the script in a subprocess (it imports Project/ai_tutor.py with a dummy key), on a tiny
run JSONL built here for the real task list-filter-sum-01.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "llm" / "replay_guards.py"
sys.path.insert(0, str(ROOT / "scripts" / "llm"))

import replay_guards as rg  # noqa: E402

CODE = ("a = list(map(int, input().split()))   # список чисел з одного рядка\ns = 0\nfor x in a:\n"
        "    s += x\n    print(s)\n")


def packet():
    ev = [{"id": "task", "from": "system", "kind": "task", "title": "Сума елементів", "statement": "…"},
          {"id": "diag:M-LOOPOUT-01", "from": "system", "kind": "diagnosis", "text": "Виведення в циклі."}]
    ev += [{"id": f"code:L{n}", "from": "pupil", "kind": "code_line", "text": ln}
           for n, ln in enumerate(CODE.splitlines(), start=1)]
    return {"schema": "packet/1", "allowed_hint_level": 3, "evidence": ev}


def llm_raw(reply, used=("task", "code:L5"), level=3):
    return json.dumps({"reply": reply, "used_evidence": list(used), "explanation": "Пояснення.",
                       "hint_level": level, "confidence": 90}, ensure_ascii=False)


def call_row(seq, raw, outcome="shown", error=None):
    api = [{"model": "model-x", "latency_ms": 1, "error": error, "raw": raw}]
    source = "llm" if outcome in ("shown", "labelled") else "rules"
    reason = "all_models_failed" if outcome == "api_error" else None
    return {"type": "call", "seq": seq, "scenario_id": f"T3-s{seq}", "scenario_type": "x",
            "task_slug": "list-filter-sum-01", "message": "Поясни", "source": source, "model": "model-x",
            "fallback_reason": reason, "flags": [], "outcome": outcome,
            "teacher_record": {"packet": packet()}, "api_calls": api}


INLINE = "Аналогічний приклад: s = 0; for i in [1, 2]: s += i; print(s)."
FINE = "Зверни увагу на рядок 5: виведення стоїть усередині циклу."


def test_raw_reply_picks_the_answering_attempt():
    row = {"api_calls": [{"model": "a", "error": {"code": 503}, "raw": None}, {"model": "b", "error": None,
                                                                              "raw": "{}"}]}
    assert rg.raw_reply(row) == ("b", "{}")
    assert rg.raw_reply({"api_calls": [{"model": "a", "error": {"code": 429}, "raw": None}]}) == (None, None)


def test_totals():
    reps = [{"original_outcome": "shown", "replay_outcome": "replaced", "changed": True, "now_blocked": {},
             "not_replayed": []},
            {"original_outcome": "api_error", "replay_outcome": None, "changed": False, "not_replayed": ["x"]}]
    t = rg.totals(reps)
    assert t == {"replies": 2, "original": {"api_error": 1, "shown": 1}, "replay": {"not_replayed": 1,
                                                                                    "replaced": 1},
                 "changed": 1, "now_blocked": 1, "not_replayed": 1}


def test_replay_end_to_end_offline(tmp_path):
    run = tmp_path / "run.jsonl"
    rows = [{"type": "meta"}, call_row(1, llm_raw(INLINE)), call_row(2, llm_raw(FINE)),
            call_row(3, None, outcome="api_error", error={"class": "ClientError", "code": 429}),
            call_row(4, llm_raw("Глянь на рядок code:L9."))]
    run.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    out = tmp_path / "replay.json"
    env = {k: v for k, v in os.environ.items() if not k.startswith("GEMINI_") and k != "INS_CONTENT_PATH"}
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, str(SCRIPT), "--runs", str(run), "--out", str(out),
                        "--readme", str(tmp_path / "README.md")], cwd=str(tmp_path),
                       env=env, capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert p.returncode == 0, p.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    reps = data["runs"]["run.jsonl"]["replies"]
    assert [r["jsonl_line"] for r in reps] == [2, 3, 4, 5]
    assert reps[0]["replay_outcome"] == "replaced" and reps[0]["replay"]["fallback_reason"].startswith("guard:")
    assert "code_too_long" in reps[0]["replay"]["flags"] and reps[0]["now_blocked"]["reply"] == INLINE
    assert reps[1]["replay_outcome"] == "shown" and not reps[1]["changed"]
    assert reps[2]["replay_outcome"] is None and reps[2]["not_replayed"]
    assert reps[3]["replay"]["fallback_reason"] == "rejected_refs" and "invalid_line_ref" in reps[3]["replay"]["flags"]
    assert data["runs"]["run.jsonl"]["totals"]["changed"] == 2
    assert data["meta"]["network"] is False
    assert rg.DUMMY_KEY not in out.read_text(encoding="utf-8")


def test_readme_section_is_replaced_not_duplicated(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("# Run\n\nbody\n", encoding="utf-8")
    result = {"meta": {"curriculum_version": "v1", "code_sha256": {"guards.py": "ab", "ai_tutor.py": "cd"}},
              "runs": {"r.jsonl": {"totals": {"replies": 2, "original": {"shown": 2}, "replay": {"shown": 1,
                                                                                                 "replaced": 1},
                                              "changed": 1, "now_blocked": 1, "not_replayed": 0},
                                   "replies": [{"jsonl_line": 7, "scenario_id": "T3-x", "changed": True,
                                                "original_outcome": "shown", "replay_outcome": "replaced",
                                                "replay": {"fallback_reason": "guard:code_too_long",
                                                           "flags": ["code_too_long"]}}]}}}
    rg.update_readme(readme, result, "replay.json")
    rg.update_readme(readme, result, "replay.json")
    text = readme.read_text(encoding="utf-8")
    assert text.startswith("# Run\n\nbody\n")
    assert text.count(rg.README_BEGIN) == 1 and text.count(rg.README_END) == 1
    assert "`r.jsonl`" in text and "line 7" in text and "guard:code_too_long" in text and "replay.json" in text
