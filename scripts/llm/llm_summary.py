"""Pure summary of a real LLM-tutor run (R1-003): JSONL rows -> outcome counts for summary.json and thesis macros.

Rows (materials/data/llm-samples/<date>-run.jsonl):
  {"type": "meta", "run_date", "models_configured", ...}   one line, written before any call
  {"type": "scenario", "scenario_id", ...}                   the fixed scenario set, written before any call
  {"type": "call", "seq", "scenario_id", "scenario_type", "task_slug", "source", "model", "fallback_reason",
   "flags", "api_calls": [{"model", "error": null | {"class", "code", "status"}}], ...}

Outcome of one chat reply (what the pupil was shown), from the server's tutor/2 record:
  shown      LLM reply passed every check and was shown with the label «Згенеровано ШІ…»;
  labelled   LLM reply shown with an extra label (flags invalid_refs / no_refs);
  replaced   the model answered, but the server replaced the reply with the rule-based tutor
             (rejected_refs, guard:<codes>, bad_response);
  api_error  no model answered (all_models_failed) -> rule-based tutor;
  other      any other fallback (llm_disabled, internal_error).
Standard library only.
"""
import json
from collections import Counter
from pathlib import Path

OUTCOMES = ("shown", "labelled", "replaced", "api_error", "other")
LABEL_FLAGS = ("invalid_refs", "no_refs")
REPLACED_REASONS = ("rejected_refs", "bad_response")


def read_jsonl(path):
    return [json.loads(ln) for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]


def classify(row):
    """Outcome category of one call row (see the module docstring)."""
    reason = str(row.get("fallback_reason") or "")
    if row.get("source") == "llm":
        return "labelled" if set(row.get("flags") or ()) & set(LABEL_FLAGS) else "shown"
    if reason == "all_models_failed":
        return "api_error"
    if reason in REPLACED_REASONS or reason.startswith("guard:"):
        return "replaced"
    return "other"


def _error_key(err):
    return " ".join(str(x) for x in (err.get("code"), err.get("status")) if x not in (None, "")) \
        or str(err.get("class") or "error")


def _sorted(counter):
    return dict(sorted(counter.items()))


def summarize(rows):
    """Counts of a run; deterministic (order of rows does not matter) and JSON-serialisable."""
    rows = list(rows)
    meta = next((r for r in rows if r.get("type") == "meta"), {})
    calls = sorted((r for r in rows if r.get("type") == "call"), key=lambda r: r.get("seq") or 0)
    by_outcome = Counter({k: 0 for k in OUTCOMES})
    reasons, guard_codes, label_flags, by_model = Counter(), Counter(), Counter(), Counter()
    by_type, by_task = {}, {}
    attempts, attempt_errors, with_errors = 0, Counter(), 0
    for r in calls:
        outcome = classify(r)
        by_outcome[outcome] += 1
        reason = str(r.get("fallback_reason") or "")
        if outcome == "replaced":
            if reason.startswith("guard:"):
                reasons["guard"] += 1
                guard_codes.update(c for c in reason[len("guard:"):].split(",") if c)
            else:
                reasons[reason] += 1
        if outcome == "labelled":
            label_flags.update(f for f in r.get("flags") or () if f in LABEL_FLAGS)
        by_model[r.get("model") or "none"] += 1
        by_type.setdefault(r.get("scenario_type"), Counter())[outcome] += 1
        by_task.setdefault(r.get("task_slug"), Counter())[outcome] += 1
        api = r.get("api_calls") or []
        attempts += len(api)
        errs = [a["error"] for a in api if a.get("error")]
        with_errors += bool(errs)
        attempt_errors.update(_error_key(e) for e in errs)
    return {
        "run_date": meta.get("run_date"),
        "models_configured": list(meta.get("models_configured") or []),
        "total": len(calls),
        "scenarios": sum(1 for r in rows if r.get("type") == "scenario"),
        "by_outcome": {k: by_outcome[k] for k in OUTCOMES},
        "replaced_reasons": _sorted(reasons),
        "guard_codes": _sorted(guard_codes),
        "labelled_flags": _sorted(label_flags),
        "by_model": _sorted(by_model),
        "models_used": sorted(m for m in by_model if m != "none"),
        "by_scenario_type": {k: dict(v) for k, v in sorted(by_type.items(), key=lambda kv: str(kv[0]))},
        "by_task": {k: dict(v) for k, v in sorted(by_task.items(), key=lambda kv: str(kv[0]))},
        "api_attempts": attempts,
        "api_attempt_errors": _sorted(attempt_errors),
        "calls_with_model_errors": with_errors,
    }
