"""Run every verification of the project in order and print one table (master plan «verify_all»; plan
docs/plans/2026-12-01-delphi-reporting-and-final-sections.md, Task 7).

Usage:
  python scripts/verify_all.py [--e2e] [--network] [--list] [--sentinel-key <path>] [--root <dir>]

Steps (each runs even if an earlier one failed; the exit code is 1 if any step fails):
  1 project-tests  the Project pytest (with --e2e also INS_E2E=1 pytest tests/e2e)
  2 scripts-tests  the scripts pytest, -m "not network"
  3 delphi         analyze.py --track A --check; record_round.py verify; report_tex.py regenerated and compared
                   with my_thesis/generated/delphi_macros.tex (report_tex.py has no --check); report_tables.py
                   --check; report_app.py --check (with --key only if --sentinel-key PATH is given: the path is
                   passed on, this script never opens it; plan GC3, review m12)
  4 simulation     simulate_learners.py --check
  5 bibliography   verify_bib.py, only with --network (it queries Crossref, OpenAlex and arXiv); otherwise WARN
  6 build          build_thesis.py --final --validate (LuaLaTeX into my_thesis/build, veraPDF, text layer)
  7 checks         check_thesis.py --mode final --no-build (judges the build of step 6 instead of rebuilding;
                   --sentinel-key is passed on when given)
  8 git-guard      git_guard.py (scans the staged files)

A script that does not exist fails its step without running. Every command runs with PYTHONUTF8=1.
"""
import argparse
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
SCRIPTS = {
    "analyze": "scripts/delphi/analyze.py",
    "record_round": "scripts/delphi/record_round.py",
    "report_tex": "scripts/delphi/report_tex.py",
    "report_tables": "scripts/delphi/report_tables.py",
    "report_app": "scripts/delphi/report_app.py",
    "simulate": "scripts/sim/simulate_learners.py",
    "verify_bib": "scripts/lit/verify_bib.py",
    "build": "scripts/thesis/build_thesis.py",
    "check": "scripts/thesis/check_thesis.py",
    "git_guard": "scripts/git/git_guard.py",
}
STEPS = ["project-tests", "scripts-tests", "delphi", "simulation", "bibliography", "build", "checks", "git-guard"]
TAIL = 1500


@dataclass
class Cmd:
    step: str
    label: str
    cwd: Path
    argv: Optional[list] = None
    func: Optional[Callable] = None                 # in-process check: func() -> (exit code, output)
    env: dict = field(default_factory=dict)
    needs: list = field(default_factory=list)       # files that must exist before it runs
    names: dict = field(default_factory=dict)       # {path: what it is}, for the «missing» message


def _script(root, step, key, *args, env=None):
    rel = SCRIPTS[key]
    argv = [PY, str(root / rel), *args]
    shown = list(args[:args.index("--root")]) if "--root" in args else list(args)     # the label omits --root
    return Cmd(step, " ".join([rel, *shown]), root, argv, env=env or {}, needs=[root / rel])


def report_tex_drift(root):
    """report_tex.py has no --check: regenerate into a temporary file and compare with the committed one."""
    cur = root / "my_thesis" / "generated" / "delphi_macros.tex"
    if not cur.exists():
        return 1, f"{cur} does not exist"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "delphi_macros.tex"
        p = subprocess.run([PY, str(root / SCRIPTS["report_tex"]), "--root", str(root), "--out", str(out)],
                           cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONUTF8": "1"})
        if p.returncode != 0 or not out.exists():
            return 1, (p.stdout + p.stderr)[-TAIL:]
        if out.read_text(encoding="utf-8") != cur.read_text(encoding="utf-8"):
            return 1, "my_thesis/generated/delphi_macros.tex is out of date (run scripts/delphi/report_tex.py)"
    return 0, "delphi_macros.tex up to date"


def plan(root, e2e=False, network=False, sentinel_key=None):
    """[(step, [Cmd], skip reason or None)] in the order they run."""
    root = Path(root)
    project = root / "Project"
    tests = [Cmd("project-tests", "Project: python -m pytest -q", project, [PY, "-m", "pytest", "-q"],
                 needs=[project])]
    if e2e:
        tests.append(Cmd("project-tests", "Project: INS_E2E=1 python -m pytest tests/e2e -q", project,
                         [PY, "-m", "pytest", "tests/e2e", "-q"], env={"INS_E2E": "1"},
                         needs=[project / "tests" / "e2e"]))
    # the sentinel key only on explicit request (review m12), never because a file exists in the repository
    app_args = ["--check"] + (["--key", str(sentinel_key)] if sentinel_key else [])
    delphi = [
        _script(root, "delphi", "analyze", "--track", "A", "--check", "--root", str(root)),
        _script(root, "delphi", "record_round", "verify", "--root", str(root)),
        Cmd("delphi", f"{SCRIPTS['report_tex']} --out <tmp> (compare with my_thesis/generated/delphi_macros.tex)",
            root, func=lambda: report_tex_drift(root), needs=[root / SCRIPTS["report_tex"]]),
        _script(root, "delphi", "report_tables", "--check", "--root", str(root)),
        _script(root, "delphi", "report_app", *app_args, "--root", str(root)),
    ]
    if sentinel_key:
        delphi[-1].needs.append(Path(sentinel_key))
        delphi[-1].names[Path(sentinel_key)] = "sentinel key"
    check_args = ["--mode", "final", "--no-build"] + (["--sentinel-key", str(sentinel_key)] if sentinel_key else [])
    return [
        ("project-tests", tests, None),
        ("scripts-tests", [Cmd("scripts-tests", 'python -m pytest scripts/tests -q -m "not network"', root,
                               [PY, "-m", "pytest", "scripts/tests", "-q", "-m", "not network"],
                               needs=[root / "scripts" / "tests"])], None),
        ("delphi", delphi, None),
        ("simulation", [_script(root, "simulation", "simulate", "--check")], None),
        ("bibliography", [_script(root, "bibliography", "verify_bib")] if network else [],
         None if network else "skipped: needs --network (Crossref, OpenAlex, arXiv)"),
        ("build", [_script(root, "build", "build", "--final", "--validate")], None),
        ("checks", [_script(root, "checks", "check", *check_args)], None),
        ("git-guard", [_script(root, "git-guard", "git_guard")], None),
    ]


def subprocess_runner(cmd):
    if cmd.func is not None:
        return cmd.func()
    p = subprocess.run(cmd.argv, cwd=cmd.cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", **cmd.env})
    return p.returncode, p.stdout + p.stderr


def run(steps, runner):
    """[(n, step, status, detail, failures)]; status is ok, FAIL or WARN (a skipped step)."""
    rows = []
    for n, (step, cmds, skip_reason) in enumerate(steps, 1):
        if skip_reason:
            rows.append((n, step, "WARN", skip_reason, []))
            continue
        failures = []
        for cmd in cmds:
            missing = [p for p in cmd.needs if not Path(p).exists()]
            if missing:
                failures.append((cmd, "missing " + ", ".join(
                    (cmd.names[p] + " " if p in cmd.names else "") + str(p) for p in missing)))
                continue
            code, out = runner(cmd)
            if code != 0:
                failures.append((cmd, f"exit {code}\n{(out or '').strip()[-TAIL:]}"))
        status = "FAIL" if failures else "ok"
        detail = "; ".join(f"{c.label}: {msg.splitlines()[0]}" for c, msg in failures) or \
            f"{len(cmds)} command{'s' if len(cmds) != 1 else ''}"
        rows.append((n, step, status, detail, failures))
    return rows


def render(rows):
    out = [f"#  {'step':<14} {'status':<6} detail"]
    out += [f"{n}  {step:<14} {status:<6} {detail}" for n, step, status, detail, _f in rows]
    for n, step, _s, _d, failures in rows:
        for cmd, msg in failures:
            out += ["", f"--- step {n} {step}: {cmd.label}"]
            out += ["    " + ln for ln in msg.splitlines()]
    return "\n".join(out)


def main(argv=None, runner=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--e2e", action="store_true", help="also run the Project end-to-end tests (INS_E2E=1)")
    ap.add_argument("--network", action="store_true", help="also run verify_bib.py (internet access)")
    ap.add_argument("--list", action="store_true", help="print the steps and their commands, run nothing")
    ap.add_argument("--sentinel-key", metavar="PATH", help="opt in (main session only, plan GC3): pass this "
                    "sentinel key to report_app.py --key and to check_thesis.py --sentinel-key")
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    steps = plan(a.root, e2e=a.e2e, network=a.network, sentinel_key=a.sentinel_key)
    if a.list:
        for n, (step, cmds, skip_reason) in enumerate(steps, 1):
            print(f"{n}  {step}: " + ("; ".join(c.label for c in cmds) or skip_reason))
        return 0
    rows = run(steps, runner or subprocess_runner)
    print(render(rows))
    code = 1 if any(r[2] == "FAIL" for r in rows) else 0
    print(f"\nverify_all: exit code {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
