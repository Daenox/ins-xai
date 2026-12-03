"""Pre-flight checks before a panel batch (docs/specs/delphi-protocol.md 8.5 step 3, 8.8).

The advisor server tool is inherited by subagents from the user settings (`advisorModel`) and is not removed by
`tools`, `disallowedTools` or `/advisor off` (S0 runs 2-4). Panel batches therefore run in a Claude Code process
started with CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1 (PowerShell: `$env:CLAUDE_CODE_DISABLE_ADVISOR_TOOL="1"; claude -c`).
Tool processes do not see the user's CLAUDE_CODE_* variables (checked 2026-11-29), so the variable cannot be read
here: right before the batch the main session calls advisor() itself, and only if that call fails as unavailable
does it pass --advisor-unavailable (an attestation, recorded in the run log).

CLI: python scripts/delphi/preflight.py --advisor-unavailable
     -> exit 0 if every check passes, 1 otherwise (problems on stdout)
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dcommon  # noqa: E402

FORBIDDEN_ENV = ("CLAUDE_CODE_EFFORT_LEVEL", "CLAUDE_CODE_SUBAGENT_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE")


def check_advisor(attested):
    if attested:
        return []
    return ["advisor not attested as unavailable: call advisor() in the main session first; if it answers, "
            "restart Claude Code with CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1"]


def check_env(environ):
    problems = []
    for k in FORBIDDEN_ENV:
        if environ.get(k):
            problems.append(f"{k} is set ({environ[k]}): it would override the per-spawn model/effort")
    return problems


def check_tree(porcelain):
    lines = [l for l in porcelain.splitlines() if l.strip()]
    return [f"working tree not clean ({len(lines)} entries): commit first"] if lines else []


def check_active_round(root):
    f = Path(root) / "materials" / "delphi" / "ACTIVE_ROUND"
    value = f.read_text(encoding="utf-8").strip() if f.exists() else "NONE"
    return [] if value == "NONE" else [f"ACTIVE_ROUND is {value!r}, expected NONE before the batch"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--advisor-unavailable", action="store_true",
                    help="attest that the main session's own advisor() call just failed as unavailable")
    a = ap.parse_args(argv)
    root = dcommon.REPO_ROOT
    porcelain = subprocess.run(["git", "status", "--porcelain"], cwd=root, capture_output=True, text=True).stdout
    problems = (check_advisor(a.advisor_unavailable) + check_env(os.environ) + check_tree(porcelain)
                + check_active_round(root))
    for p in problems:
        print(p)
    if not problems:
        print("preflight OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
