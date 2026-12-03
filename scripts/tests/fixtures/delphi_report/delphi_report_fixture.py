"""Fixture study for the Delphi report tests (report_tex.py, report_tables.py); independent of the analyze tests.

12 panelists (index 0 = P01), proposals P1 and P2, sentinels P1.4, P2.3, P2.4 (P01 rates them 5, 4, 1; the others 1, 2, 1).
R1:  P1.1 3,3,3,5x9 consensus | P1.2 3x3,4x4,5x5 none (IQR 1.25) | P1.3 1x4,2x5,5x3 rejection | P2.1 4x12 consensus |
     P2.2 4x9,3x3 consensus
R2:  P1.2 replaced by its version P1.2v2 (4x12), new item P2.N1 (5x12); P1.3: P02 and P03 1 -> 2; the rest as in R1
R3:  P1.2v2 4x12, P2.N1 4,4,4,5x9 (consensus, but S = 6/24 = 0.25: unstable), P1.3 5,5,5,1x7,5,5 (none; unstable)
Retest (R1-RT): P01 and P06 repeat R1, except P06 rates P1.2 one point higher (4 -> 5).
Hand-computed final picture (non-superseded items P1.1, P1.2v2, P1.3, P2.1, P2.2, P2.N1):
  P1: R1 items 3, R1 consensus 1; final items 3, final-round consensus 2 (P1.1 in R2, P1.2v2 in R3), none 1 (P1.3 in R3);
      final status consensus 2, unstable_after_three 1; consensus after feedback 1 (P1.2v2); supported: no
  P2: R1 items 2, R1 consensus 2; final items 3, final-round consensus 3; final status consensus 2, unstable_after_three 1
      (P2.N1: consensus in its final round, final status unstable, as P4.N1 in the real study: RV-02); supported: yes
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import analyze as an  # noqa: E402

PANEL = [f"P{i:02d}" for i in range(1, 13)]
FIXTURE_ROOT = HERE / "root"            # a tiny repository root with revisions, risk codes, manifest and deviations

R1_VEC = {
    "P1.1": [3, 3, 3, 5, 5, 5, 5, 5, 5, 5, 5, 5],
    "P1.2": [5, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5],
    "P1.3": [5, 1, 1, 1, 1, 2, 2, 2, 2, 2, 5, 5],
    "P2.1": [4] * 12,
    "P2.2": [4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3],
}
SENT = {"P1.4": (5, 1), "P2.3": (4, 2), "P2.4": (1, 1)}
R2_VEC = {k: list(v) for k, v in R1_VEC.items() if k != "P1.2"}
R2_VEC["P1.3"][1] = 2
R2_VEC["P1.3"][2] = 2
R2_VEC.update({"P1.2v2": [4] * 12, "P2.N1": [5] * 12})
R3_VEC = {"P1.2v2": [4] * 12, "P2.N1": [4, 4, 4] + [5] * 9, "P1.3": [5, 5, 5, 1, 1, 1, 1, 1, 1, 1, 5, 5]}

META = {i: {"proposal": i.split(".")[0], "sentinel": False, "origin": "initial", "parent_id": None} for i in R1_VEC}
META.update({s: {"proposal": s.split(".")[0], "sentinel": True, "origin": "initial", "parent_id": None} for s in SENT})
META["P1.2v2"] = {"proposal": "P1", "sentinel": False, "origin": "revised", "parent_id": "P1.2"}
META["P2.N1"] = {"proposal": "P2", "sentinel": False, "origin": "new", "parent_id": None}


def make_round(vecs, sent=SENT):
    out = {}
    for k, pid in enumerate(PANEL):
        out[pid] = {i: v[k] for i, v in vecs.items()}
        for s, (first, rest) in sent.items():
            out[pid][s] = first if k == 0 else rest
    return out


def retest():
    rt = {}
    for pid in ("P01", "P06"):
        k = PANEL.index(pid)
        rt[pid] = {i: v[k] for i, v in R1_VEC.items()}
        rt[pid].update({s: 1 for s in SENT})
    rt["P06"]["P1.2"] += 1
    return rt


def rounds3():
    return {"R1": make_round(R1_VEC), "R2": make_round(R2_VEC), "R3": make_round(R3_VEC)}


def result3():
    """Three-round Track A result with lineage, a new item and the retest."""
    return an.analyze_track(rounds3(), copy.deepcopy(META), "A", retest=retest())


def result2():
    return an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(R2_VEC)}, copy.deepcopy(META), "A",
                            retest=retest())


def descriptives():
    return json.loads((HERE / "descriptives.json").read_text(encoding="utf-8"))


def tt_rows():
    import csv
    with open(HERE / "statements.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_analysis(root, result, desc=None):
    """analysis/*.json as analyze.py writes them (summary without rounds; per-round stats) under `root`."""
    adir = Path(root) / "materials" / "delphi" / "analysis"
    adir.mkdir(parents=True, exist_ok=True)
    summary = {k: v for k, v in result.items() if k != "rounds"}
    (adir / f"track-{result['track']}-summary.json").write_text(json.dumps(summary, ensure_ascii=False), encoding="utf-8")
    for r in result["rounds_order"]:
        (adir / f"{r}-stats.json").write_text(json.dumps(result["rounds"][r], ensure_ascii=False), encoding="utf-8")
    if desc is not None:
        (adir / f"track-{result['track']}-descriptives.json").write_text(json.dumps(desc, ensure_ascii=False),
                                                                        encoding="utf-8")
    return adir
