"""Offline replay of stored real-model replies through the CURRENT server-side checks (D58). No network.

Usage (from the repository root):
  PYTHONUTF8=1 python scripts/llm/replay_guards.py            # runs 1 and 2 -> materials/data/llm-samples/2026-12-02-replay.json
  PYTHONUTF8=1 python scripts/llm/replay_guards.py --runs A.jsonl B.jsonl --out X.json

For every chat reply of a run JSONL (scripts/llm/real_tutor_run.py) the raw text of the model attempt that answered
(`api_calls[].raw`) is fed back into `ai_tutor.ask_tutor` with the stored evidence packet (`teacher_record.packet`,
already redacted) and the guard context of the task (reference solution and hidden outputs from
Project/content/curriculum.json). The fake client returns the stored text, so the whole current pipeline runs:
JSON parsing (response/2), reference validation (V-1), line references (V-2, incl. code:L<n>), the hint level (V-3)
and the solution guard (G-1..G-3) on reply and explanation. Nothing is sent anywhere: GEMINI_API_KEY is set to a
dummy value BEFORE Project/.env could be read, and the client is replaced.

Not replayable: replies where no model answered (api_error: no raw text stored), or a record without a packet.
The pupil-history-dependent parts (the «first rules reply» note) do not affect the outcome and are not replayed.
"""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Project"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm_summary  # noqa: E402

SAMPLES = ROOT / "materials" / "data" / "llm-samples"
DEFAULT_RUNS = (SAMPLES / "2026-12-02-run1-before-guard-fixes.jsonl", SAMPLES / "2026-12-02-run.jsonl")
DEFAULT_OUT = SAMPLES / "2026-12-02-replay.json"
CHECKS = ("parse", "refs", "line_refs", "hint_level", "solution_guard")
DUMMY_KEY = "offline-replay-no-network"


def raw_reply(row):
    """(model, raw text) of the attempt that answered, or (None, None) if no model answered."""
    for call in reversed(row.get("api_calls") or []):
        if not call.get("error") and call.get("raw") is not None:
            return call.get("model"), call["raw"]
    return None, None


def guard_contexts(curriculum_path):
    data = json.loads(Path(curriculum_path).read_text(encoding="utf-8"))
    return data.get("version"), {
        t["id"]: {"reference_solution": t.get("reference_solution"),
                  "hidden_expected": [x["expected"] for x in t.get("tests", []) if not x.get("visible")],
                  "known_names": []}
        for t in data["tasks"]}


def _reasons(rec):
    return {"fallback_reason": rec.get("fallback_reason"), "flags": list(rec.get("flags") or [])}


def load_pipeline():
    """Import the app's tutor with a dummy key (set before load_dotenv can read Project/.env)."""
    os.environ["GEMINI_API_KEY"] = DUMMY_KEY
    os.environ.pop("INS_CONTENT_PATH", None)
    sys.path.insert(0, str(PROJECT))
    import ai_tutor  # noqa: E402
    return ai_tutor


def replay_row(ai_tutor, row, ctx):
    """One reply: original outcome and reasons, replay outcome and reasons, and what could not be replayed."""
    out = {"seq": row.get("seq"), "scenario_id": row.get("scenario_id"), "task_slug": row.get("task_slug"),
           "original_outcome": row.get("outcome") or llm_summary.classify(row),
           "original": _reasons(row), "replay_outcome": None, "replay": None, "not_replayed": [],
           "changed": False}
    model, raw = raw_reply(row)
    packet = (row.get("teacher_record") or {}).get("packet")
    if raw is None:
        out["not_replayed"] = [f"{c}: no model reply stored ({out['original_outcome']})" for c in CHECKS]
        return out
    if not packet or ctx is None:
        out["not_replayed"] = [f"{c}: no evidence packet or task context in the record" for c in CHECKS]
        return out
    os.environ["GEMINI_MODELS"] = model
    ai_tutor._get_client = lambda: SimpleNamespace(models=SimpleNamespace(
        generate_content=lambda model, contents, config: SimpleNamespace(text=raw)))
    rec = ai_tutor.ask_tutor(row.get("message") or "", packet, [], ctx)
    out["replay_outcome"] = llm_summary.classify(rec)
    out["replay"] = _reasons(rec)
    out["changed"] = out["replay_outcome"] != out["original_outcome"] or out["replay"] != out["original"]
    if out["original_outcome"] in ("shown", "labelled") and out["replay_outcome"] == "replaced":
        out["now_blocked"] = {"reply": rec.get("blocked_reply"),
                              "explanation": (rec.get("blocked_meta") or {}).get("explanation")}
    return out


def totals(replies):
    orig = Counter(r["original_outcome"] for r in replies)
    rep = Counter(r["replay_outcome"] or "not_replayed" for r in replies)
    return {"replies": len(replies), "original": dict(sorted(orig.items())), "replay": dict(sorted(rep.items())),
            "changed": sum(r["changed"] for r in replies),
            "now_blocked": sum("now_blocked" in r for r in replies),
            "not_replayed": sum(bool(r["not_replayed"]) for r in replies)}


README_BEGIN = "<!-- replay_guards.py: begin (generated; rerun scripts/llm/replay_guards.py) -->"
README_END = "<!-- replay_guards.py: end -->"


def update_readme(readme, result, out_name):
    """Write (or replace) the generated «Offline replay» section of the samples README."""
    lines = [README_BEGIN, "## Offline replay through the current server-side checks", "",
             f"`{out_name}` (written by `scripts/llm/replay_guards.py`): the stored raw text of every model reply "
             "is fed back into `ai_tutor.ask_tutor` with the stored evidence packet and the task's guard context "
             f"(curriculum version {result['meta']['curriculum_version']}); no network, a dummy key, a fake client. "
             "Checks: " + ", ".join(CHECKS) + ". Replies where no model answered cannot be replayed.",
             "Code replayed: " + ", ".join(f"`{f}` sha256 `{h[:12]}…`"
                                           for f, h in sorted(result["meta"]["code_sha256"].items())) + ".", ""]
    for name, run in result["runs"].items():
        t = run["totals"]
        lines.append(f"- `{name}`: {t['replies']} replies; original {json.dumps(t['original'])}; replay "
                     f"{json.dumps(t['replay'])}; changed {t['changed']}, shown before but blocked now "
                     f"{t['now_blocked']}, not replayable {t['not_replayed']}.")
        for r in run["replies"]:
            if r["changed"]:
                lines.append(f"  - line {r['jsonl_line']} ({r['scenario_id']}): {r['original_outcome']} -> "
                             f"{r['replay_outcome']} ({r['replay']['fallback_reason'] or ', '.join(r['replay']['flags'])})")
    lines += ["", README_END]
    section = "\n".join(lines)
    text = Path(readme).read_text(encoding="utf-8") if Path(readme).exists() else ""
    if README_BEGIN in text and README_END in text:
        head, rest = text.split(README_BEGIN, 1)
        text = head + section + rest.split(README_END, 1)[1]
    else:
        text = text.rstrip("\n") + "\n\n" + section + "\n"
    Path(readme).write_text(text, encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="+", default=[str(p) for p in DEFAULT_RUNS])
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--content", default=str(PROJECT / "content" / "curriculum.json"))
    ap.add_argument("--readme", default=str(SAMPLES / "README.md"), help="README to update ('' to skip)")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ai_tutor = load_pipeline()
    version, contexts = guard_contexts(a.content)
    result = {"meta": {"what": "offline replay of stored model replies through the current server-side checks",
                       "checks": list(CHECKS), "curriculum_version": version, "network": False,
                       "code_sha256": {f: hashlib.sha256((PROJECT / f).read_bytes()).hexdigest()
                                       for f in ("guards.py", "ai_tutor.py")}},
              "runs": {}}
    for path in a.runs:
        rows = [r for r in llm_summary.read_jsonl(path) if r.get("type") == "call"]
        replies = []
        for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("type") != "call":
                continue
            rep = replay_row(ai_tutor, row, contexts.get(row.get("task_slug")))
            rep["jsonl_line"] = n
            replies.append(rep)
        assert len(replies) == len(rows)
        name = Path(path).name
        result["runs"][name] = {"totals": totals(replies), "replies": replies}
        t = result["runs"][name]["totals"]
        print(f"{name}: {t}")
        for r in replies:
            if r["changed"]:
                print(f"  CHANGED line {r['jsonl_line']} {r['scenario_id']}: {r['original_outcome']} -> "
                      f"{r['replay_outcome']} {r['replay']}")
    Path(a.out).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {Path(a.out).name}")
    if a.readme:
        update_readme(a.readme, result, Path(a.out).name)
        print(f"updated {Path(a.readme).name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
