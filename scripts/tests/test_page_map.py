"""Tests for scripts/thesis/page_map.py (Task 7 of docs/plans/2026-12-01-delphi-reporting-and-final-sections.md).

The fixture is the mini thesis of test_checkers.py (scripts/tests/fixtures/thesis/mini): its main.aux and main.toc
give known label pages, and its sections.yaml gives the budgets.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import page_map  # noqa: E402

MINI = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "mini"
AUX = MINI / "my_thesis" / "build" / "main.aux"


def test_page_map_fixture_aux(capsys, tmp_path):
    assert page_map.main(["--root", str(MINI), "--aux", str(AUX), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["labels"]["sec:intro"] == 4 and data["labels"]["app:b"] == 11 and data["labels"]["tab:params"] == 5
    secs = {s["id"]: s for s in data["sections"]}
    # a span ends where the next main-text unit starts; the last one ends at the bibliography (toc: p. 9)
    assert (secs["intro"]["start"], secs["intro"]["end"], secs["intro"]["pages"]) == (4, 4, 1)
    assert secs["s2-1"]["pages"] == 0 and secs["s2-1"]["ok"] is True        # budget 1–1, tolerance ±1
    assert secs["conclusions"]["pages"] == 1 and secs["conclusions"]["end"] == 8
    assert list(secs) == ["intro", "s1-1", "ch1-concl", "s2-1", "ch2-concl", "conclusions"]
    chs = {c["n"]: c for c in data["chapters"]}
    assert (chs[1]["pages"], chs[1]["min"], chs[1]["max"], chs[1]["ok"]) == (2, 1, 2, True)
    assert chs[2]["pages"] == 1 and chs[2]["ok"] is True
    assert data["main_text"] == {"pages": 5, "min": 3, "max": 5, "ok": True}
    # human-readable form; a span over budget is marked, but the exit code stays 0 (a helper, not a check)
    bad = tmp_path / "main.aux"
    bad.write_text(AUX.read_text(encoding="utf-8").replace("\\newlabel{sec:ch1-concl}{{1.1}{6}",
                                                           "\\newlabel{sec:ch1-concl}{{1.1}{9}")
                   .replace("{kdpumainpages@totc}{5}", "{kdpumainpages@totc}{9}"), encoding="utf-8")
    (tmp_path / "main.toc").write_text((AUX.parent / "main.toc").read_text(encoding="utf-8"), encoding="utf-8")
    assert page_map.main(["--root", str(MINI), "--aux", str(bad)]) == 0
    out = capsys.readouterr().out
    assert "sec:intro" in out and "s1-1" in out and "OVER" in out and "main text: 9" in out
