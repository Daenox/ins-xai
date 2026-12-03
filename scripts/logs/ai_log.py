"""Append-only AI-use log (Закон № 4742-IX, Art. 8 п. 4): one JSON line per AI-produced artefact.

Usage:
  python scripts/logs/ai_log.py --actor main --model claude-opus-5-5 --effort xhigh \
      --kind code --inputs "plan Task 0.1" --outputs "scripts/git/git_guard.py" [--commit SHA] [--review pending]
Log files: docs/logs/ai-use/<actor>.jsonl
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parents[2] / "docs" / "logs" / "ai-use"


def append(log_dir, actor, model, effort, kind, inputs, outputs, commit="", human_review="pending"):
    log_dir = Path(log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "actor": actor, "model": model, "effort": effort, "kind": kind,
        "inputs": inputs, "outputs": outputs, "commit": commit, "human_review": human_review,
    }
    path = log_dir / f"{actor}.jsonl"
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("actor", "model", "effort", "kind", "inputs", "outputs"):
        ap.add_argument(f"--{name}", required=True)
    ap.add_argument("--commit", default="")
    ap.add_argument("--review", default="pending")
    ap.add_argument("--dir", default=str(DEFAULT_DIR))
    a = ap.parse_args(argv)
    path = append(a.dir, a.actor, a.model, a.effort, a.kind, a.inputs, a.outputs, a.commit, a.review)
    print(f"logged -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
