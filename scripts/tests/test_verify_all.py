"""Tests for scripts/verify_all.py (Task 7 of docs/plans/2026-12-01-delphi-reporting-and-final-sections.md).

No real step runs here: the runner is replaced by a fake that records the commands and returns chosen exit
codes, and the repository is a temporary tree with empty stand-ins for the scripts the steps call.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verify_all  # noqa: E402

STEP_ORDER = ["project-tests", "scripts-tests", "delphi", "simulation", "bibliography", "build", "checks",
              "git-guard"]


def fake_root(tmp_path):
    root = tmp_path / "repo"
    for rel in verify_all.SCRIPTS.values():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("", encoding="utf-8")
    (root / "Project" / "tests" / "e2e").mkdir(parents=True)
    (root / "scripts" / "tests").mkdir(parents=True)
    return root


class Runner:
    def __init__(self, fail_steps=()):
        self.calls = []
        self.fail_steps = set(fail_steps)

    def __call__(self, cmd):
        self.calls.append(cmd)
        return (1 if cmd.step in self.fail_steps else 0), f"output of {cmd.label}"


def test_verify_all_order_and_exit_codes(tmp_path, capsys):
    root = fake_root(tmp_path)
    run = Runner()
    assert verify_all.main(["--root", str(root)], runner=run) == 0
    steps = [c.step for c in run.calls]
    assert steps == sorted(steps, key=STEP_ORDER.index)                  # commands run in step order
    assert set(steps) == set(STEP_ORDER) - {"bibliography"}
    out = capsys.readouterr().out
    assert [ln.split()[1] for ln in out.splitlines() if ln[:1].isdigit()] == STEP_ORDER   # the table
    labels = " | ".join(c.label for c in run.calls)
    for what in ("analyze.py --track A --check", "record_round.py verify", "report_tex.py", "report_tables.py --check",
                 "report_app.py --check", "simulate_learners.py --check", "build_thesis.py --final --validate",
                 "check_thesis.py --mode final", "git_guard.py"):
        assert what in labels, what
    assert "--key" not in labels
    assert all("tests/e2e" not in c.label for c in run.calls)            # e2e only with --e2e
    # a failing step makes the exit code 1, and the later steps still run
    run = Runner(fail_steps={"build"})
    assert verify_all.main(["--root", str(root)], runner=run) == 1
    assert run.calls[-1].step == "git-guard"
    out = capsys.readouterr().out
    assert any(ln.split()[1] == "build" and "FAIL" in ln for ln in out.splitlines() if ln[:1].isdigit())
    # a missing script fails its step without running it
    (root / verify_all.SCRIPTS["report_app"]).unlink()
    conventional = root / "materials" / "delphi" / "bank" / "sentinels.private.json"
    conventional.parent.mkdir(parents=True, exist_ok=True)
    conventional.write_text("{}", encoding="utf-8")                      # a fixture key at the usual path
    key = tmp_path / "fixture-key.json"                                  # a fixture key, never the real one
    key.write_text("{}", encoding="utf-8")
    run = Runner()
    assert verify_all.main(["--root", str(root)], runner=run) == 1
    assert not any("report_app.py" in c.label for c in run.calls)
    assert "missing" in capsys.readouterr().out
    (root / verify_all.SCRIPTS["report_app"]).write_text("", encoding="utf-8")
    run = Runner()
    assert verify_all.main(["--root", str(root), "--e2e"], runner=run) == 0
    # review m12: the key is passed only with an explicit --sentinel-key, never because a file exists
    app = next(c for c in run.calls if "report_app.py" in c.label)
    assert "--key" not in app.argv
    run = Runner()
    assert verify_all.main(["--root", str(root), "--sentinel-key", str(key)], runner=run) == 0
    app = next(c for c in run.calls if "report_app.py" in c.label)
    assert app.argv[app.argv.index("--key") + 1] == str(key)
    assert all("--key" not in c.argv for c in run.calls if c.argv and "report_app.py" not in c.label)
    run = Runner()
    assert verify_all.main(["--root", str(root), "--sentinel-key", str(tmp_path / "absent.json")], runner=run) == 1
    assert not any("report_app.py" in c.label for c in run.calls)
    assert "sentinel key" in capsys.readouterr().out
    run = Runner()
    assert verify_all.main(["--root", str(root), "--e2e"], runner=run) == 0
    e2e = [c for c in run.calls if "tests/e2e" in c.label]
    assert len(e2e) == 1 and e2e[0].env.get("INS_E2E") == "1" and e2e[0].step == "project-tests"
    # --list prints the plan and runs nothing
    run = Runner()
    assert verify_all.main(["--root", str(root), "--list"], runner=run) == 0
    assert run.calls == [] and "git_guard.py" in capsys.readouterr().out


def test_verify_all_skips_network_without_flag(tmp_path, capsys):
    root = fake_root(tmp_path)
    run = Runner()
    assert verify_all.main(["--root", str(root)], runner=run) == 0
    assert not any("verify_bib.py" in c.label for c in run.calls)
    line = next(ln for ln in capsys.readouterr().out.splitlines() if ln[:1].isdigit() and "bibliography" in ln)
    assert "WARN" in line and "--network" in line
    run = Runner()
    assert verify_all.main(["--root", str(root), "--network"], runner=run) == 0
    bib = [c for c in run.calls if "verify_bib.py" in c.label]
    assert len(bib) == 1 and bib[0].step == "bibliography"
    line = next(ln for ln in capsys.readouterr().out.splitlines() if ln[:1].isdigit() and "bibliography" in ln)
    assert "ok" in line
