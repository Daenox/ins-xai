"""Tests for scripts/delphi/analyze.py on a fixture study with hand-computed classifications, flags and stability.

Fixture (12 panelists, index 0 = P01), substantive items P1.1-P1.3 (proposal P1) and P2.1-P2.2 (proposal P2),
sentinels P1.4, P2.3, P2.4.  R1 vectors and expected classification (hand computed with Hyndman-Fan type 7):
  P1.1  3,3,3,5x9            Q1 4.5 Q3 5  IQR 0.5   agree 9/12  -> consensus
  P1.2  3x3,4x4,5x5          Q1 3.75 Q3 5 IQR 1.25  agree 9/12  -> none        (IQR condition binds)
  P1.3  1x4,2x5,5x3          disagree 9/12          IQR 1.75    -> rejection
  P2.1  4x12                 IQR 0                  -> consensus
  P2.2  4x9,3x3              Q1 3.75 Q3 4 IQR 0.25 agree 9/12   -> consensus
R2 = R1 except: P1.2 one rating 3->4 (S = 2/24 = 0.0833, stable, now Q1 4 Q3 5 IQR 1 agree 10/12 -> consensus
after feedback); P1.3 two ratings 1->2 (S = 4/24 = 0.1667, unstable, rejection 9/12 still).
"""
import copy
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import analyze as an  # noqa: E402
from dcommon import load_stats  # noqa: E402

ST = load_stats()
PANEL = [f"P{i:02d}" for i in range(1, 13)]

R1_VEC = {
    "P1.1": [3, 3, 3, 5, 5, 5, 5, 5, 5, 5, 5, 5],
    "P1.2": [5, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5],
    "P1.3": [5, 1, 1, 1, 1, 2, 2, 2, 2, 2, 5, 5],
    "P2.1": [4] * 12,
    "P2.2": [4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3],
}
SENT = {"P1.4": (5, 1), "P2.3": (4, 2), "P2.4": (1, 1)}      # (P01's rating, everybody else's rating)
META = {i: {"proposal": i.split(".")[0], "sentinel": False} for i in R1_VEC}
META.update({s: {"proposal": s.split(".")[0], "sentinel": True} for s in SENT})
# the requested panel as frozen in A1 (protocol 7.1, DEV-01): {pid: {"tier", "effort"}}
REQUESTED = {"P01": ("haiku", "medium"), "P02": ("sonnet", "high"), "P03": ("opus", "xhigh"), "P04": ("opus", "max"),
             "P05": ("haiku", "high"), "P06": ("sonnet", "xhigh"), "P07": ("opus", "medium"), "P08": ("opus", "max"),
             "P09": ("haiku", "xhigh"), "P10": ("sonnet", "medium"), "P11": ("opus", "high"), "P12": ("opus", "max")}
REQUESTED = {p: {"tier": t, "effort": e} for p, (t, e) in REQUESTED.items()}


def make_round(vecs, sent=SENT, panel=PANEL):
    out = {}
    for k, pid in enumerate(PANEL):
        if pid not in panel:
            continue
        out[pid] = {i: v[k] for i, v in vecs.items()}
        for s, (first, rest) in sent.items():
            out[pid][s] = first if k == 0 else rest
    return out


R2_VEC = copy.deepcopy(R1_VEC)
R2_VEC["P1.2"][1] = 4          # P02: 3 -> 4
R2_VEC["P1.3"][1] = 2          # P02: 1 -> 2
R2_VEC["P1.3"][2] = 2          # P03: 1 -> 2


@pytest.fixture(scope="module")
def result():
    rounds = {"R1": make_round(R1_VEC), "R2": make_round(R2_VEC)}
    return an.analyze_track(rounds, META, "A", retest=None)


# ------------------------------------------------------------------ item classification

def test_round_one_classification_hand_computed(result):
    it = result["rounds"]["R1"]["items"]
    assert it["P1.1"]["status"] == "consensus" and it["P1.1"]["q1"] == 4.5 and it["P1.1"]["q3"] == 5 and it["P1.1"]["iqr"] == 0.5
    assert it["P1.2"]["status"] == "none" and it["P1.2"]["iqr"] == 1.25 and it["P1.2"]["q1"] == 3.75
    assert it["P1.2"]["agree_count"] == 9 and it["P1.2"]["required_agree"] == 9 and it["P1.2"]["share_agree"] == 0.75
    assert it["P1.3"]["status"] == "rejection" and it["P1.3"]["iqr"] == 1.75 and it["P1.3"]["rejection_iqr"] == 1.75
    assert it["P2.1"]["status"] == "consensus" and it["P2.1"]["iqr"] == 0
    assert it["P2.2"]["status"] == "consensus" and it["P2.2"]["iqr"] == 0.25
    assert it["P1.1"]["counts"] == {"1": 0, "2": 0, "3": 3, "4": 0, "5": 9} and it["P1.1"]["n"] == 12


def test_required_count_follows_ceil_of_three_quarters():
    assert [an._required(n) for n in (9, 10, 11, 12)] == [7, 8, 9, 9]


def test_below_minimum_n_is_described_not_classified():
    r = an.round_stats({p: {"P2.1": 4} for p in PANEL[:8]}, META)
    assert r["items"]["P2.1"]["status"] == "not_classified" and r["items"]["P2.1"]["status_if_classified"] == "consensus"
    assert r["classified"] is False


def test_sentinels_are_excluded_from_item_statistics(result):
    assert not (set(result["rounds"]["R1"]["items"]) & set(SENT))
    assert set(result["rounds"]["R1"]["sentinels"]) == set(SENT)


# ------------------------------------------------------------------ stability

def test_stability_values_hand_computed(result):
    st = result["stability"]["R1->R2"]
    assert st["P1.1"]["S"] == 0 and st["P1.1"]["stable"] is True and st["P1.1"]["n_pair"] == 12
    assert st["P1.2"]["S"] == pytest.approx(2 / 24, abs=1e-9) and st["P1.2"]["stable"] is True
    assert st["P1.3"]["S"] == pytest.approx(4 / 24, abs=1e-9) and st["P1.3"]["stable"] is False
    assert st["P1.2"]["change_rate"] == pytest.approx(1 / 12, abs=1e-9) and st["P1.3"]["change_rate"] == pytest.approx(2 / 12, abs=1e-9)
    assert not (set(st) & set(SENT))


def test_stability_uses_the_paired_set_only():
    rounds = {"R1": make_round(R1_VEC), "R2": make_round(R2_VEC, panel=PANEL[1:])}
    st = an.analyze_track(rounds, META, "A")["stability"]["R1->R2"]
    assert st["P1.1"]["n_pair"] == 11


def test_stability_not_classified_with_a_small_pair():
    rounds = {"R1": make_round(R1_VEC, panel=PANEL[:8]), "R2": make_round(R2_VEC, panel=PANEL[:8])}
    st = an.analyze_track(rounds, META, "A")["stability"]["R1->R2"]
    assert st["P1.1"]["stable"] is None


# ------------------------------------------------------------------ final statuses

def test_final_statuses(result):
    f = result["items_final"]
    assert f["P1.1"]["final_status"] == "consensus" and f["P1.1"]["consensus_after_feedback"] is False
    assert f["P1.2"]["final_status"] == "consensus" and f["P1.2"]["consensus_after_feedback"] is True
    assert f["P1.3"]["final_status"] == "open" and f["P1.3"]["last_pair_stable"] is False
    assert f["P2.1"]["final_status"] == "consensus" and f["P2.2"]["final_status"] == "consensus"
    assert f["P1.2"]["status_by_round"] == {"R1": "none", "R2": "consensus"}


def test_stable_non_consensus_single_round_and_unstable_after_three():
    one = an.analyze_track({"R1": make_round(R1_VEC)}, META, "A")
    assert {v["final_status"] for v in one["items_final"].values()} == {"single_round"}
    v3 = copy.deepcopy(R2_VEC)
    v3["P1.3"] = [5, 5, 5, 1, 1, 1, 1, 1, 1, 1, 5, 5]               # moves 3 ratings back and forth vs R2
    three = an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(R2_VEC), "R3": make_round(v3)}, META, "A")
    assert three["items_final"]["P1.3"]["final_status"] == "unstable_after_three"
    assert three["items_final"]["P1.2"]["final_status"] == "consensus"
    both_same = an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(R1_VEC)}, META, "A")
    assert both_same["items_final"]["P1.2"]["final_status"] == "stable_no_consensus"
    assert both_same["items_final"]["P1.3"]["final_status"] == "rejection"


# ------------------------------------------------------------------ Kendall W

def test_w_matches_stats_py_on_independently_built_matrix(result):
    items = sorted(R1_VEC)
    matrix = [[R1_VEC[i][k] for i in items] for k in range(12)]
    expect = ST.kendall_w(matrix)
    w = result["rounds"]["R1"]["w"]
    assert w["W"] == pytest.approx(expect["W"], abs=1e-9) and w["chi2"] == pytest.approx(expect["chi2"], abs=1e-8)
    assert w["df"] == 4 and w["m"] == 12 and w["n"] == 5 and w["p"] == pytest.approx(expect["p"], abs=1e-9)
    assert w["items"] == items and w["raters"] == PANEL


def test_w_is_one_for_perfect_concordance_and_has_no_p_for_track_b():
    ratings = {f"P{i:02d}": {"P1.1": 1, "P1.2": 2, "P1.3": 3, "P2.1": 4, "P2.2": 5} for i in range(1, 13)}
    a = an.round_stats(ratings, META, with_p=True)
    assert a["w"]["W"] == pytest.approx(1.0) and a["w"]["p"] < 1e-6
    b = an.round_stats(ratings, META, with_p=False)
    assert "p" not in b["w"] and "chi2" not in b["w"]


def test_w_uses_complete_cases_only():
    ratings = {p: {i: v[k] for i, v in R1_VEC.items()} for k, p in enumerate(PANEL)}
    del ratings["P05"]["P2.2"]
    w = an.round_stats(ratings, META)["w"]
    assert w["m"] == 11 and "P05" not in w["raters"]


def test_per_proposal_w_is_descriptive_without_p(result):
    wp = result["rounds"]["R1"]["w_by_proposal"]
    assert set(wp) == {"P1", "P2"} and "p" not in wp["P1"] and wp["P1"]["n"] == 3


def test_w_on_unchanged_items_across_rounds(result):
    c = result["w_common_items"]["R1->R2"]
    assert c["items"] == 5 and c["raters"] == 12 and "W_R1" in c and "W_R2" in c


# ------------------------------------------------------------------ sentinels, flags, sensitivity

def test_sentinel_medians_warning_and_flags(result):
    s = result["sentinels"]
    assert {i: v["median"] for i, v in s["per_sentinel_first_round"].items()} == {"P1.4": 1, "P2.3": 2, "P2.4": 1}
    assert s["panel_warning"] is False
    assert s["flagged"] == ["P01"]                                  # P01 rated P1.4 = 5 and P2.3 = 4 (two of three >= 4)


def test_flag_needs_two_of_three_and_panel_warning_when_median_above_two():
    sent = {"P1.4": (5, 1), "P2.3": (3, 2), "P2.4": (5, 1)}
    r = an.analyze_track({"R1": make_round(R1_VEC, sent)}, META, "A")
    assert r["sentinels"]["flagged"] == ["P01"]
    sent = {"P1.4": (5, 1), "P2.3": (3, 2), "P2.4": (1, 1)}
    assert an.analyze_track({"R1": make_round(R1_VEC, sent)}, META, "A")["sentinels"]["flagged"] == []
    bad = {"P1.4": (4, 4), "P2.3": (1, 1), "P2.4": (1, 1)}
    assert an.analyze_track({"R1": make_round(R1_VEC, bad)}, META, "A")["sentinels"]["panel_warning"] is True


def test_sensitivity_s1_reports_classification_changes(result):
    s1 = result["sensitivity"]["S1_flagged"]
    assert s1["needed"] is True and s1["excluded"] == ["P01"]
    r1 = s1["rounds"]["R1"]
    assert r1["n_valid"] == 11 and r1["classified"] is True
    flip = [{"item": "P2.2", "from": "consensus", "to": "none"}]      # 9 of 12 agree; without P01 (a 4) only 8 of 11 = 0.727
    assert r1["changed_items"] == flip
    assert s1["rounds"]["R2"]["changed_items"] == flip


def test_sensitivity_flip_is_detected():
    v = copy.deepcopy(R1_VEC)
    v["P2.2"] = [4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3]                  # P01 holds a 4: 9/12 agree -> consensus; without P01 8/11
    r = an.analyze_track({"R1": make_round(v)}, META, "A")
    assert r["sensitivity"]["S1_flagged"]["rounds"]["R1"]["changed_items"] == [{"item": "P2.2", "from": "consensus", "to": "none"}]


def test_sensitivity_without_flags_has_the_pre_registered_note():
    r = an.analyze_track({"R1": make_round(R1_VEC, {"P1.4": (1, 1), "P2.3": (1, 1), "P2.4": (1, 1)})}, META, "A")
    assert r["sensitivity"]["S1_flagged"]["needed"] is False
    assert r["sensitivity"]["S1_flagged"]["note"] == "аналіз чутливості не знадобився (позначених учасників немає)"


def test_sensitivity_s2_for_blocked_panelists_and_small_panels_are_descriptive():
    r = an.analyze_track({"R1": make_round(R1_VEC)}, META, "A", blocked_panelists=["P05", "P06", "P07", "P08"])
    s2 = r["sensitivity"]["S2_blocked_attempts"]
    assert s2["needed"] and s2["rounds"]["R1"]["n_valid"] == 8 and s2["rounds"]["R1"]["classified"] is False
    assert {c["to"] for c in s2["rounds"]["R1"]["changed_items"]} == {"not_classified"}


def test_flag_override_for_track_b():
    r = an.analyze_track({"R1-B": make_round({"P1.1": R1_VEC["P1.1"], "P1.2": R1_VEC["P1.2"]}, {})},
                         {k: v for k, v in META.items() if k in ("P1.1", "P1.2")}, "B", flagged=["P03"])
    assert r["sensitivity"]["S1_flagged"]["excluded"] == ["P03"] and "p" not in r["rounds"]["R1-B"]["w"]


# ------------------------------------------------------------------ test-retest

def test_retest_agreement_numbers():
    rounds = {"R1": make_round(R1_VEC)}
    rt = {}
    for pid in ("P01", "P06"):
        k = PANEL.index(pid)
        rt[pid] = {i: v[k] for i, v in R1_VEC.items()}
        rt[pid].update({s: 3 for s in SENT})                       # sentinels must be ignored
    rt["P06"]["P1.2"] += 1                                         # 4 -> 5: one +1 disagreement out of five items
    out = an.analyze_track(rounds, META, "A", retest=rt)["retest"]
    assert out["per_panelist"]["P01"] == {"n": 5, "kappa_quadratic": 1.0, "exact": 1.0, "within_one": 1.0}
    p6 = out["per_panelist"]["P06"]
    a = [R1_VEC[i][5] for i in sorted(R1_VEC)]
    b = list(a)
    b[sorted(R1_VEC).index("P1.2")] += 1
    assert p6["n"] == 5 and p6["exact"] == 0.8 and p6["within_one"] == 1.0
    assert p6["kappa_quadratic"] == pytest.approx(ST.weighted_kappa(a, b, weights="quadratic"), abs=1e-9)
    assert out["pooled"]["n"] == 10 and out["pooled"]["exact"] == 0.9


def test_retest_never_enters_round_statistics():
    rounds = {"R1": make_round(R1_VEC)}
    a = an.analyze_track(rounds, META, "A", retest=None)["rounds"]["R1"]
    b = an.analyze_track(rounds, META, "A", retest={"P01": {i: 1 for i in META}})["rounds"]["R1"]
    assert a == b


# ------------------------------------------------------------------ secondary analyses

def test_proposal_level_shares(result):
    p = result["secondary"]["proposals"]
    assert p["P1"]["consensus_first_round"] == 1 and p["P1"]["consensus_final"] == 2 and p["P1"]["supported"] is False
    assert p["P2"]["share_final"] == 1.0 and p["P2"]["supported"] is True and p["P2"]["rejection_final"] == 0


def test_conformity_index_hand_computed(result):
    c = result["secondary"]["conformity_first_to_second"]
    # P1.2: P02 3->4 (R1 median 4): toward; P1.3: P02 and P03 1->2 (R1 median 2): toward
    assert (c["toward"], c["away"], c["lateral"], c["changes"]) == (3, 0, 0, 3)
    assert c["paired_ratings"] == 60 and c["change_share"] == pytest.approx(0.05) and c["index"] == 1.0
    assert c["iqr_change"]["P1.2"] == pytest.approx(1 - 1.25)


def test_conformity_away_and_lateral():
    v2 = copy.deepcopy(R1_VEC)
    v2["P2.2"][0] = 1            # 4 -> 1 with R1 median 4: away
    v2["P1.1"][1] = 4            # 3 -> 4, median 5: |4-5|=1 < |3-5|=2: toward
    v2["P1.2"][2] = 5            # 3 -> 5, median 4: |5-4| = |3-4|: lateral
    c = an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(v2)}, META, "A")["secondary"]["conformity_first_to_second"]
    assert (c["toward"], c["away"], c["lateral"]) == (1, 1, 1) and c["index"] == 0.0


# ------------------------------------------------------------------ straight-lining

def test_straight_lining_is_reported():
    ratings = {p: {i: v[k] for i, v in R1_VEC.items()} for k, p in enumerate(PANEL)}
    ratings["P03"] = {i: 4 for i in R1_VEC}
    assert an.round_stats(ratings, META)["straight_lining"] == ["P03"]


# ------------------------------------------------------------------ unknown items

def test_item_missing_from_metadata_is_an_error():
    with pytest.raises(ValueError):
        an.round_stats({"P01": {"P9.9": 3}}, META)


# ------------------------------------------------------------------ loading from files and --check

def write_study(root):
    from test_delphi_feedback import BANK as _unused  # noqa: F401  (imported to share the fixture directory layout)
    # real layout (A1): the bank has no sentinel flags; the key is bank/sentinels.private.json
    base = root / "materials" / "delphi"
    (base / "bank").mkdir(parents=True)
    bank = {"proposals": []}
    for prop in ("P1", "P2"):
        items = [{"item_id": i} for i in META if META[i]["proposal"] == prop]
        bank["proposals"].append({"proposal_id": prop, "items": items})
    (base / "bank" / "items.json").write_text(json.dumps(bank), encoding="utf-8")
    key = {"bank_file": "materials/delphi/bank/items.json",
           "sentinels": [{"item_id": i} for i in META if META[i]["sentinel"]]}
    (base / "bank" / "sentinels.private.json").write_text(json.dumps(key), encoding="utf-8")
    (base / "requested-panel.json").write_text(json.dumps(REQUESTED), encoding="utf-8")      # arms for 11.7 c (A-28)
    return base


def test_load_meta_takes_sentinels_from_the_private_key(tmp_path):
    write_study(tmp_path)
    meta = an.load_meta(tmp_path)
    assert set(meta) == set(META)
    assert {i for i, m in meta.items() if m["sentinel"]} == {i for i in META if META[i]["sentinel"]}
    assert all(meta[i]["proposal"] == META[i]["proposal"] for i in META)


def test_load_meta_adds_items_of_later_round_banks(tmp_path):
    base = write_study(tmp_path)
    (base / "R2").mkdir()
    r2 = {"proposals": [{"proposal_id": "P1", "items": [{"item_id": "P1.2v2", "origin": "revised", "parent_id": "P1.2"}]},
                        {"proposal_id": "P2", "items": [{"item_id": "P2.N1", "origin": "new", "parent_id": None}]}]}
    (base / "R2" / "items-R2.json").write_text(json.dumps(r2), encoding="utf-8")
    meta = an.load_meta(tmp_path)
    assert meta["P2.N1"] == {"proposal": "P2", "sentinel": False, "origin": "new", "parent_id": None}
    assert meta["P1.2v2"] == {"proposal": "P1", "sentinel": False, "origin": "revised", "parent_id": "P1.2"}
    assert meta["P1.2"]["parent_id"] is None and meta["P1.4"]["sentinel"] is True       # A1 bank items keep their fields


def test_load_meta_rejects_an_item_in_two_proposals(tmp_path):
    base = write_study(tmp_path)
    (base / "R2").mkdir()
    r2 = {"proposals": [{"proposal_id": "P2", "items": [{"item_id": "P1.1"}]}]}
    (base / "R2" / "items-R2.json").write_text(json.dumps(r2), encoding="utf-8")
    with pytest.raises(ValueError):
        an.load_meta(tmp_path)


def test_load_meta_rejects_a_sentinel_missing_from_the_bank(tmp_path):
    base = write_study(tmp_path)
    key = {"sentinels": [{"item_id": "P9.9"}]}
    (base / "bank" / "sentinels.private.json").write_text(json.dumps(key), encoding="utf-8")
    with pytest.raises(ValueError):
        an.load_meta(tmp_path)


def write_round(base, rcode, rnd, track="A"):
    import build_instrument as bi
    bank = {"master_seed": "S", "proposals": []}
    for prop in ("P1", "P2"):
        items = [{"item_id": i, "text": f"Твердження номер {i} для перевірки.", "origin": "initial", "packet_refs": ["P1-§1"],
                  "images": [], "change_note": None} for i in META if META[i]["proposal"] == prop]
        bank["proposals"].append({"proposal_id": prop, "title": f"Пропозиція {prop}", "packet_file": f"{prop}.md", "track": "A", "items": items})
    rd = base / rcode
    views = None
    if rcode in bi.FEEDBACK_ROUNDS:      # a feedback round needs feedback in its instruments, or no response is valid
        import feedback as fb
        prev = {"R2": "R1", "R3": "R2", "R2-B": "R1-B", "R3-B": "R2-B"}[rcode]
        views = fb.build_feedback(fb.load_previous_responses(base / prev, PANEL), bank, prev, rcode, "S", PANEL)["panelists"]
    for k, pid in enumerate(PANEL):
        if views is not None:
            bi.write_instrument(rd / "instruments", bi.build_instrument(bank, rcode, pid, feedback=views[pid])["instrument"],
                                overwrite=True)
        else:
            inst = bi.build_instrument(bank, "R1", pid)["instrument"]
            if rcode != "R1":
                inst["round"], inst["instrument_id"], inst["track"] = rcode, f"{rcode}-{pid}", track
            (rd / "instruments").mkdir(parents=True, exist_ok=True)
            (rd / "instruments" / f"{pid}.json").write_text(json.dumps(inst, ensure_ascii=False), encoding="utf-8")
        resp = {"schema_version": "1.0", "instrument_id": f"{rcode}-{pid}", "round": rcode, "panelist_id": pid,
                "ratings": [{"item_id": i, "rating": r} for i, r in rnd[pid].items()],
                "proposals": [{"proposal_id": p, "main_risk": "Ризик, достатньо довгий текст.", "what_to_change": "Зміна, достатньо довгий текст.",
                               "new_items": []} for p in ("P1", "P2")]}
        (rd / "responses").mkdir(exist_ok=True)
        (rd / "responses" / f"{pid}.json").write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")


def test_load_study_and_check_mode(tmp_path):
    base = write_study(tmp_path)
    write_round(base, "R1", make_round(R1_VEC))
    write_round(base, "R2", make_round(R2_VEC))
    study = an.load_study(tmp_path, "A")
    assert list(study["rounds"]) == ["R1", "R2"] and len(study["rounds"]["R1"]) == 12
    assert len(study["rounds"]["R2"]) == 12                     # R2 responses valid (instruments carry feedback)
    assert study["meta"]["P1.4"]["sentinel"] is True and study["retest"] is None
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    adir = base / "analysis"
    assert sorted(f.name for f in adir.iterdir()) == ["R1-stats.json", "R2-stats.json", "track-A-descriptives.json",
                                                      "track-A-summary.json"]
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 0
    f = adir / "R1-stats.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    data["items"]["P1.1"]["median"] = 4
    f.write_text(json.dumps(data), encoding="utf-8")
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 1


def test_load_study_skips_audit_failed_attempts(tmp_path):
    base = write_study(tmp_path)
    write_round(base, "R1", make_round(R1_VEC))
    (base / "R1" / "audit").mkdir()
    audit = {"spawns": {"P03": {"passed": False, "guard_blocked_attempts": 0}, "P04": {"passed": True, "guard_blocked_attempts": 2}}}
    (base / "R1" / "audit" / "audit.json").write_text(json.dumps(audit), encoding="utf-8")
    study = an.load_study(tmp_path, "A")
    assert "P03" not in study["rounds"]["R1"] and len(study["rounds"]["R1"]) == 11
    assert study["blocked"] == ["P04"]


def test_json_output_is_deterministic(result):
    a = json.dumps(an.outputs(result), sort_keys=True, ensure_ascii=False)
    rounds = {"R1": make_round(R1_VEC), "R2": make_round(R2_VEC)}
    b = json.dumps(an.outputs(an.analyze_track(rounds, META, "A")), sort_keys=True, ensure_ascii=False)
    assert a == b


def test_track_b_inherits_flags_from_track_a_round_one(tmp_path):
    """Protocol 6.4: the flag from Track A R1 holds for Track B; Track B has no sentinel data of its own."""
    base = write_study(tmp_path)
    write_round(base, "R1", make_round(R1_VEC))                                    # P01 rates two sentinels >= 4
    quiet = {"P1.4": (1, 1), "P2.3": (1, 1), "P2.4": (1, 1)}
    write_round(base, "R1-B", make_round(R1_VEC, quiet), track="B")
    res = an.compute(tmp_path, "B")
    assert res["sentinels"]["flagged"] == ["P01"]
    assert res["sensitivity"]["S1_flagged"]["needed"] is True and res["sensitivity"]["S1_flagged"]["excluded"] == ["P01"]
    assert res["rounds"]["R1-B"]["w"].get("p") is None                             # Track B: descriptive W only


def test_compute_flags_helper():
    assert an.compute_flags(make_round(R1_VEC), META) == ["P01"]
    assert an.compute_flags(make_round(R1_VEC, {"P1.4": (1, 1), "P2.3": (1, 1), "P2.4": (1, 1)}), META) == []


# ------------------------------------------------------------------ item lineage (plan 2026-11-30 A-11, Task 4.3)
# R2 of the lineage study: P1.2 (no consensus in R1) is replaced by its new version P1.2v2, and P2 gets a new item P2.N1;
# everything else is carried as in R2_VEC.  P1.2v2: 4 x 12 (consensus); P2.N1: 5 x 12 (consensus).

LMETA = dict(META)
LMETA["P1.2"] = dict(META["P1.2"], origin="initial", parent_id=None)
LMETA["P1.2v2"] = {"proposal": "P1", "sentinel": False, "origin": "revised", "parent_id": "P1.2"}
LMETA["P2.N1"] = {"proposal": "P2", "sentinel": False, "origin": "new", "parent_id": None}
L2_VEC = {k: v for k, v in R2_VEC.items() if k != "P1.2"}
L2_VEC.update({"P1.2v2": [4] * 12, "P2.N1": [5] * 12})
NO_FINAL = {"consensus": 0, "rejection": 0, "stable_no_consensus": 0, "unstable_after_three": 0, "open": 0,
            "single_round": 0, "not_determined": 0}


@pytest.fixture(scope="module")
def lineage():
    return an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(L2_VEC)}, LMETA, "A")


def test_superseded_parent_is_marked_and_excluded_from_final_counts(lineage):
    f = lineage["items_final"]
    assert f["P1.2"]["final_status"] == "superseded" and f["P1.2"]["superseded_by"] == "P1.2v2"
    assert f["P1.2"]["rounds"] == ["R1"] and f["P1.2"]["consensus_after_feedback"] is False
    fc = lineage["final_counts"]
    assert fc["items"] == 6 and fc["superseded"] == 1                    # P1.1 P1.2v2 P1.3 P2.1 P2.2 P2.N1
    assert fc["final_status"] == dict(NO_FINAL, consensus=3, open=3)
    assert fc["final_round_status"] == {"consensus": 5, "rejection": 1, "none": 0, "not_classified": 0}
    assert fc["consensus_after_feedback"] == 0
    assert fc["new_items"] == {"items": 1, "final_round_status": {"consensus": 1, "rejection": 0, "none": 0, "not_classified": 0},
                               "final_status": dict(NO_FINAL, open=1)}
    first = lineage["first_round_counts"]                                # the parent counts in R1 only
    assert first == {"round": "R1", "items": 5, "status": {"consensus": 3, "rejection": 1, "none": 1, "not_classified": 0}}


def test_revised_and_new_items_are_open_after_r2(lineage):
    f = lineage["items_final"]
    for iid in ("P1.2v2", "P2.N1"):
        assert f[iid]["rounds"] == ["R2"] and f[iid]["final_status"] == "open" and "last_pair" not in f[iid]
    assert f["P1.2v2"]["parent_id"] == "P1.2" and "parent_id" not in f["P2.N1"]
    assert "P1.2v2" not in lineage["stability"]["R1->R2"]                 # no stability between parent and version (11.3)
    assert lineage["rounds"]["R2"]["items"]["P1.2v2"]["status"] == "consensus"


def test_open_after_last_round_lists_unstable_and_first_rated_items(lineage):
    assert lineage["open_after_last_round"] == ["P1.2v2", "P1.3", "P2.N1"]   # P1.3 unstable; the other two first rated in R2
    # R3 with the open items (10.5): nothing stays open after R3; the version takes the parent's R1 status for 11.8
    v3 = {"P1.2v2": [4] * 12, "P2.N1": [5] * 12, "P1.3": [5, 5, 5, 1, 1, 1, 1, 1, 1, 1, 5, 5]}
    three = an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(L2_VEC), "R3": make_round(v3)}, LMETA, "A")
    f = three["items_final"]
    assert three["open_after_last_round"] == []
    assert f["P1.2v2"]["final_status"] == "consensus" and f["P1.2v2"]["consensus_after_feedback"] is True   # parent R1: none
    assert f["P2.N1"]["final_status"] == "consensus" and f["P2.N1"]["consensus_after_feedback"] is False
    assert f["P1.3"]["final_status"] == "unstable_after_three" and f["P1.2"]["final_status"] == "superseded"
    assert f["P1.1"]["final_status"] == "consensus" and f["P1.1"]["rounds"] == ["R1", "R2"]
    assert three["final_counts"]["consensus_after_feedback"] == 1
    # after R1 alone nothing is listed: open/closed is defined from R2 on (10.5), and every item is single_round
    one = an.analyze_track({"R1": make_round(R1_VEC)}, META, "A")
    assert one["open_after_last_round"] == []
    assert {v["final_status"] for v in one["items_final"].values()} == {"single_round"}


def test_proposal_final_share_counts_new_items_not_parents(lineage):
    p = lineage["secondary"]["proposals"]
    assert p["P1"] == {"items_first_round": 3, "items_final": 3, "new_items": 0, "consensus_first_round": 1,
                       "consensus_final": 2, "share_first": round(1 / 3, 10), "share_final": round(2 / 3, 10),
                       "rejection_final": 1, "supported": False}            # P1.1, P1.2v2 consensus; P1.3 rejection
    assert p["P2"] == {"items_first_round": 2, "items_final": 3, "new_items": 1, "consensus_first_round": 2,
                       "consensus_final": 3, "share_first": 1.0, "share_final": 1.0, "rejection_final": 0, "supported": True}


def _write_lineage_r2(base, rnd):
    """R2 bank (A-02 path) with P1.2 -> P1.2v2 and the new P2.N1; with `rnd`, also R2 instruments built with feedback
    from the R1 files, and the R2 responses."""
    import build_instrument as bi
    import feedback as fb

    def item(iid, origin="initial", parent=None, note=None):
        return {"item_id": iid, "text": f"Твердження номер {iid} для перевірки.", "origin": origin, "parent_id": parent,
                "packet_refs": ["P1-§1"], "images": [], "change_note": note}
    p1 = [item("P1.1"), item("P1.2v2", "revised", "P1.2", "Уточнено формулювання."), item("P1.3"), item("P1.4")]
    p2 = [item("P2.1"), item("P2.2"), item("P2.3"), item("P2.4"),
          item("P2.N1", "new", None, "Нове твердження, запропоноване кількома учасниками.")]
    bank = {"bank_version": "R2", "master_seed": "S", "proposals": [
        {"proposal_id": "P1", "title": "Пропозиція P1", "packet_file": "P1.md", "track": "A", "items": p1},
        {"proposal_id": "P2", "title": "Пропозиція P2", "packet_file": "P2.md", "track": "A", "items": p2}]}
    rd = base / "R2"
    rd.mkdir(exist_ok=True)
    (rd / "items-R2.json").write_text(json.dumps(bank, ensure_ascii=False), encoding="utf-8")
    if rnd is None:
        return
    prev = fb.load_previous_responses(base / "R1", PANEL)
    views = fb.build_feedback(prev, bank, "R1", "R2", "S", PANEL)["panelists"]
    (rd / "responses").mkdir(exist_ok=True)
    for pid in PANEL:
        bi.write_instrument(rd / "instruments", bi.build_instrument(bank, "R2", pid, feedback=views[pid])["instrument"])
        resp = {"schema_version": "1.0", "instrument_id": f"R2-{pid}", "round": "R2", "panelist_id": pid,
                "ratings": [{"item_id": i, "rating": r} for i, r in rnd[pid].items()],
                "proposals": [{"proposal_id": p, "main_risk": "Ризик, достатньо довгий текст.",
                               "what_to_change": "Зміна, достатньо довгий текст.", "new_items": []} for p in ("P1", "P2")]}
        (rd / "responses" / f"{pid}.json").write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")


def test_r1_stats_unchanged_when_round_banks_are_added(tmp_path):
    base = write_study(tmp_path)
    write_round(base, "R1", make_round(R1_VEC))
    adir = base / "analysis"
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    r1_bytes = (adir / "R1-stats.json").read_bytes()
    # the R2 bank exists but R2 has not been run: R1 statistics and final statuses are untouched
    _write_lineage_r2(base, None)
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    assert (adir / "R1-stats.json").read_bytes() == r1_bytes
    summary = json.loads((adir / "track-A-summary.json").read_text(encoding="utf-8"))
    assert summary["items_final"]["P1.2"]["final_status"] == "single_round"     # a version nobody has rated supersedes nothing
    # R2 recorded
    _write_lineage_r2(base, make_round(L2_VEC))
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    assert (adir / "R1-stats.json").read_bytes() == r1_bytes
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 0
    summary = json.loads((adir / "track-A-summary.json").read_text(encoding="utf-8"))
    assert summary["items_final"]["P1.2"]["final_status"] == "superseded"
    assert summary["items_final"]["P1.2"]["superseded_by"] == "P1.2v2"
    assert summary["open_after_last_round"] == ["P1.2v2", "P1.3", "P2.N1"]
    r2 = json.loads((adir / "R2-stats.json").read_text(encoding="utf-8"))
    assert set(r2["items"]) == {"P1.1", "P1.2v2", "P1.3", "P2.1", "P2.2", "P2.N1"} and r2["n_valid"] == 12


# ------------------------------------------------------------------ three rounds (plan 2026-12-01 Task 2; A-15, A-16, A-22, A-23)
# R3 of the lineage study holds the items open after R2 (P1.2v2, P1.3, P2.N1) and the sentinels, carried as in A-16
# (origin "initial", change_note None, parent_id as in R2).  P1.3 moves again in R3 (unstable R2 -> R3).

L3_VEC = {"P1.2v2": [4] * 12, "P2.N1": [5] * 12, "P1.3": [5, 5, 5, 1, 1, 1, 1, 1, 1, 1, 5, 5]}
OPEN_AFTER_L2 = ["P1.2v2", "P1.3", "P2.N1"]


def _write_lineage_r3(base, rnd, responses=True):
    """R3 bank (A-15 path) in the carried form of A-16; with `rnd`, also R3 instruments built with feedback from the R2
    files and, unless responses=False (a round frozen but not yet run), the R3 responses."""
    import build_instrument as bi
    import feedback as fb

    def item(iid, parent=None):
        return {"item_id": iid, "text": f"Твердження номер {iid} для перевірки.", "origin": "initial", "parent_id": parent,
                "packet_refs": ["P1-§1"], "images": [], "change_note": None}
    p1 = [item("P1.2v2", "P1.2"), item("P1.3"), item("P1.4")]
    p2 = [item("P2.3"), item("P2.4"), item("P2.N1")]
    bank = {"bank_version": "R3", "master_seed": "S", "proposals": [
        {"proposal_id": "P1", "title": "Пропозиція P1", "packet_file": "P1.md", "track": "A", "items": p1},
        {"proposal_id": "P2", "title": "Пропозиція P2", "packet_file": "P2.md", "track": "A", "items": p2}]}
    rd = base / "R3"
    rd.mkdir(exist_ok=True)
    (rd / "items-R3.json").write_text(json.dumps(bank, ensure_ascii=False), encoding="utf-8")
    if rnd is None:
        return
    prev = fb.load_previous_responses(base / "R2", PANEL)
    views = fb.build_feedback(prev, bank, "R2", "R3", "S", PANEL)["panelists"]
    for pid in PANEL:
        bi.write_instrument(rd / "instruments", bi.build_instrument(bank, "R3", pid, feedback=views[pid])["instrument"])
        if not responses:
            continue
        (rd / "responses").mkdir(exist_ok=True)
        resp = {"schema_version": "1.0", "instrument_id": f"R3-{pid}", "round": "R3", "panelist_id": pid,
                "ratings": [{"item_id": i, "rating": r} for i, r in rnd[pid].items()],
                "proposals": [{"proposal_id": p, "main_risk": "Ризик, достатньо довгий текст.",
                               "what_to_change": "Зміна, достатньо довгий текст.", "new_items": []} for p in ("P1", "P2")]}
        (rd / "responses" / f"{pid}.json").write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")


def _three_round_study(tmp_path, r3=True):
    base = write_study(tmp_path)
    write_round(base, "R1", make_round(R1_VEC))
    _write_lineage_r2(base, make_round(L2_VEC))
    if r3:
        _write_lineage_r3(base, make_round(L3_VEC))
    return base


def test_load_meta_keeps_lineage_origin_when_a_later_bank_carries_the_item(tmp_path):
    base = write_study(tmp_path)
    _write_lineage_r2(base, None)
    _write_lineage_r3(base, None)                     # carries P1.2v2 and P2.N1 as "initial" (A-16)
    meta = an.load_meta(tmp_path)
    assert meta["P1.2v2"] == {"proposal": "P1", "sentinel": False, "origin": "revised", "parent_id": "P1.2"}
    assert meta["P2.N1"]["origin"] == "new" and meta["P2.N1"]["parent_id"] is None
    assert meta["P1.4"]["sentinel"] is True


def test_load_meta_rejects_a_parent_changed_by_a_later_bank(tmp_path):
    base = write_study(tmp_path)
    _write_lineage_r2(base, None)
    (base / "R3").mkdir()
    r3 = {"proposals": [{"proposal_id": "P1", "items": [{"item_id": "P1.2v2", "origin": "initial", "parent_id": None}]}]}
    (base / "R3" / "items-R3.json").write_text(json.dumps(r3), encoding="utf-8")
    with pytest.raises(ValueError):
        an.load_meta(tmp_path)


def test_load_study_skips_a_round_without_valid_responses(tmp_path):
    base = _three_round_study(tmp_path, r3=False)
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    adir = base / "analysis"
    before = {f.name: f.read_bytes() for f in adir.iterdir()}
    _write_lineage_r3(base, make_round(L3_VEC), responses=False)          # R3 frozen, batch not run yet
    assert (base / "R3" / "instruments").is_dir() and not (base / "R3" / "responses").exists()
    for _ in range(2):                                                    # no responses dir, then an empty one
        assert list(an.load_study(tmp_path)["rounds"]) == ["R1", "R2"]
        assert an.compute(tmp_path)["open_after_last_round"] == OPEN_AFTER_L2
        assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 0
        (base / "R3" / "responses").mkdir(exist_ok=True)
    assert {f.name: f.read_bytes() for f in adir.iterdir()} == before


def test_open_after_r2_is_reproducible_after_r3_exists(tmp_path):
    base = _three_round_study(tmp_path, r3=False)
    assert an.open_after(tmp_path, "R2") == OPEN_AFTER_L2
    _write_lineage_r3(base, make_round(L3_VEC))
    assert list(an.load_study(tmp_path)["rounds"]) == ["R1", "R2", "R3"]
    assert an.open_after(tmp_path, "R2") == OPEN_AFTER_L2
    assert an.open_after(tmp_path, "R2", track="A") == OPEN_AFTER_L2
    assert an.open_after(tmp_path, "R3") == []
    assert an.open_after(tmp_path, "R1") == []                            # open/closed is defined from R2 on
    with pytest.raises(ValueError):
        an.open_after(tmp_path, "R4")


def test_conformity_second_to_third_hand_computed(lineage):
    three = an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(L2_VEC), "R3": make_round(L3_VEC)}, LMETA, "A")
    c = three["secondary"]["conformity_second_to_third"]
    # m = R2 median.  P1.3 (R2 median 2): P02, P03 2 -> 5 and P06-P10 2 -> 1 are away; P1.2v2 and P2.N1 unchanged
    assert (c["toward"], c["away"], c["lateral"], c["changes"]) == (0, 7, 0, 7)
    assert c["paired_ratings"] == 36 and c["index"] == -1.0 and c["change_share"] == pytest.approx(7 / 36)
    assert c["iqr_change"]["P1.3"] == pytest.approx(3.25)                 # IQR 0.75 in R2 -> 4 in R3
    assert "conformity_second_to_third" not in lineage["secondary"]
    assert three["secondary"]["conformity_first_to_second"] == lineage["secondary"]["conformity_first_to_second"]
    assert "conformity_second_to_third_retest_panelists" not in three["secondary"]
    rt = {pid: {i: v[PANEL.index(pid)] for i, v in R1_VEC.items()} for pid in ("P02", "P06")}
    with_rt = an.analyze_track({"R1": make_round(R1_VEC), "R2": make_round(L2_VEC), "R3": make_round(L3_VEC)}, LMETA, "A",
                               retest=rt)["secondary"]
    c4 = with_rt["conformity_second_to_third_retest_panelists"]
    assert (c4["toward"], c4["away"], c4["lateral"], c4["paired_ratings"]) == (0, 2, 0, 6) and c4["iqr_change"] == {}
    assert with_rt["conformity_second_to_third"] == c


def test_r1_and_r2_stats_unchanged_when_r3_is_recorded(tmp_path):
    base = _three_round_study(tmp_path, r3=False)
    adir = base / "analysis"
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    r1_bytes, r2_bytes = (adir / "R1-stats.json").read_bytes(), (adir / "R2-stats.json").read_bytes()
    _write_lineage_r3(base, make_round(L3_VEC))
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    assert (adir / "R1-stats.json").read_bytes() == r1_bytes and (adir / "R2-stats.json").read_bytes() == r2_bytes
    assert sorted(f.name for f in adir.iterdir()) == ["R1-stats.json", "R2-stats.json", "R3-stats.json",
                                                      "track-A-descriptives.json", "track-A-summary.json"]
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 0
    summary = json.loads((adir / "track-A-summary.json").read_text(encoding="utf-8"))
    assert summary["items_final"]["P1.3"]["final_status"] == "unstable_after_three"
    assert summary["final_counts"]["new_items"]["items"] == 1                # P2.N1 is still a new item (A-11, A-16)
    assert summary["open_after_last_round"] == []
    assert summary["secondary"]["conformity_second_to_third"]["changes"] == 7


# ------------------------------------------------------------------ 11.7 c-d: descriptives (reporting plan Task 3; A-28, A-29, A-30)
# Hand-computed on two constructed responses; the end-to-end test pins the bytes of the existing outputs of the fixture
# study (sha256 recorded with analyze.py before 11.7 c-d were added, 2026-12-01).

OLD_OUTPUT_SHA256 = {
    "R1-stats.json": "c97b7c6e700a2db591485ed1a347dca69e15acf947015c59a9dc8877e8fea7b2",
    "R2-stats.json": "b9a65ce57cfd9ae98a1a99e1b7439f7afce6e14f761ad2b7c636851a8fb4e8ce",
    "track-A-summary.json": "e8156989bbf4b2362c34a0213fb4aef96e0881cf2451cb775cf01f6df050da5f",
}
C_ROLE = "Як учитель, я вважаю це корисним. Учителі можуть погодитися."     # 1 role self-reference (first sentence)
C_COMP = "  Це поза межами моєї основної компетентності.  "                  # 1 competence note; stripped for length
RISK_1, RISK_2 = "Наші учні можуть розгубитися.", "Ризик для даних учнів."
CHANGE_1, CHANGE_2 = "Ми як методисти радимо спростити. Додати приклад!", "Обмежити збір даних."
NEW_TEXT, NEW_WHY = "Як розробник, я пропоную журнал.", "Поза  межами професійної компетентності не оцінюю."


def _resp(pid, ratings, comments=None, blocks=None):
    comments = comments or {}
    return {"panelist_id": pid,
            "ratings": [dict({"item_id": i, "rating": r}, **({"comment": comments[i]} if i in comments else {}))
                        for i, r in ratings.items()],
            "proposals": blocks or []}


def _block(prop, risk, change, new_items=()):
    return {"proposal_id": prop, "main_risk": risk, "what_to_change": change, "new_items": list(new_items)}


DESC_RESPONSES = {
    "P01": _resp("P01", {"P1.1": 5, "P1.2": 4, "P1.3": 2, "P2.1": 3, "P2.2": 1, "P1.4": 5, "P2.3": 1, "P2.4": 2},
                 {"P1.1": C_ROLE, "P1.2": "   ", "P2.1": C_COMP},
                 [_block("P1", RISK_1, CHANGE_1), _block("P2", RISK_2, CHANGE_2, [{"text": NEW_TEXT, "rationale": NEW_WHY}])]),
    "P02": _resp("P02", {"P1.1": 4, "P1.2": 4, "P1.3": 4, "P2.1": 4, "P2.2": 4, "P1.4": 1, "P2.3": 1, "P2.4": 1}, {},
                 [_block("P1", "Ризик.", "Зміна."), _block("P2", "Ризик.", "Зміна.")]),
}


def test_arm_of_maps_tiers_and_opus_max():
    assert an.ARM_ORDER == ("haiku", "sonnet", "opus", "opus-max")
    assert an.arm_of("haiku", "medium") == "haiku" and an.arm_of("sonnet", "xhigh") == "sonnet"
    assert an.arm_of("opus", "high") == "opus" and an.arm_of("opus", "max") == "opus-max"
    assert an.arm_of("haiku", "max") == "haiku"                       # only opus at max is the fourth arm (DEV-01)
    arms = an.arms_from_panel(REQUESTED)
    assert list(arms) == list(an.ARM_ORDER)
    assert arms == {"haiku": ("P01", "P05", "P09"), "sonnet": ("P02", "P06", "P10"), "opus": ("P03", "P07", "P11"),
                    "opus-max": ("P04", "P08", "P12")}


def test_groups_match_protocol_section_7_1():
    import re
    text = (ROOT / "docs" / "specs" / "delphi-protocol.md").read_text(encoding="utf-8")
    sec = text.split("### 7.1 ", 1)[1].split("\n### ", 1)[0]
    rows = {}
    for line in sec.splitlines():
        m = re.match(r"\|\s*(Practice|Research|Governance)\s*\|", line)
        if m:
            rows[m.group(1).lower()] = tuple(re.findall(r"\*\*(P\d\d)\*\*", line))
    assert rows == {k: tuple(v) for k, v in an.GROUPS.items()}
    assert list(an.GROUPS) == ["practice", "research", "governance"]
    assert sorted(p for v in an.GROUPS.values() for p in v) == PANEL


def test_competence_notes_and_role_refs_follow_a28():
    assert an.count_role_refs("Як учитель, я вважаю, що це корисно.") == 1
    assert an.count_role_refs("Учителі можуть не встигнути.") == 0
    assert an.count_role_refs("Наші учні можуть розгубитися.") == 0
    assert an.count_role_refs(C_ROLE) == 1
    assert an.count_role_refs("Я вчителька. Ми, педагоги, бачимо це щодня! Мені як психологу тривожно… Інше.") == 3
    assert an.count_role_refs("Сім’я учителя теж важлива.") == 0          # «сім’я» is one word, not «я»
    assert an.count_role_refs("") == 0
    assert an.count_competence("поза межами моєї основної компетентності") == 1
    assert an.count_competence("Це ПОЗА  межами компетентності; і знову поза межами моєї професійної компетентн.") == 2
    assert an.count_competence("за межами моєї компетентності") == 0
    assert an.COMPETENCE_RX.pattern == r"поза\s+межами\s+(?:моєї\s+)?(?:основної\s+)?(?:професійної\s+)?компетентн"
    assert "я" in an.FIRST_PERSON and "нашою" in an.FIRST_PERSON and len(an.FIRST_PERSON) == 30
    assert an.ROLE_STEMS == ("учител", "вчител", "методист", "викладач", "дослідни", "психолог", "фахів", "заступни",
                             "директор", "інженер", "розробни", "педагог")


def test_panelist_descriptives_hand_computed():
    d = an.panelist_descriptives(DESC_RESPONSES, META)
    assert sorted(d) == ["P01", "P02"]
    p1 = d["P01"]
    assert set(p1) == {"n_items", "mean_rating", "share_45", "sentinel_ratings", "n_comments", "comment_chars_mean",
                       "risk_chars_mean", "change_chars_mean", "competence_notes", "role_refs"}
    assert p1["n_items"] == 5 and p1["mean_rating"] == 3.0 and p1["share_45"] == 0.4     # 5,4,2,3,1 (sentinels out)
    assert p1["sentinel_ratings"] == {"P1.4": 5, "P2.3": 1, "P2.4": 2}
    assert p1["n_comments"] == 2                                                         # the blank comment is not one
    assert p1["comment_chars_mean"] == pytest.approx((len(C_ROLE) + len(C_COMP.strip())) / 2)
    assert p1["risk_chars_mean"] == pytest.approx((len(RISK_1) + len(RISK_2)) / 2)
    assert p1["change_chars_mean"] == pytest.approx((len(CHANGE_1) + len(CHANGE_2)) / 2)
    assert p1["competence_notes"] == 2          # the comment and the new item's rationale
    assert p1["role_refs"] == 3                 # the comment's first sentence, CHANGE_1's first sentence, the new item's text
    p2 = d["P02"]
    assert p2 == {"n_items": 5, "mean_rating": 4.0, "share_45": 1.0, "sentinel_ratings": {"P1.4": 1, "P2.3": 1, "P2.4": 1},
                  "n_comments": 0, "comment_chars_mean": None, "risk_chars_mean": 6.0, "change_chars_mean": 6.0,
                  "competence_notes": 0, "role_refs": 0}


def test_aggregate_by_arm_and_group_hand_computed():
    d = an.panelist_descriptives(DESC_RESPONSES, META)
    agg = an.aggregate(d, {"a": ("P01", "P02"), "b": ("P03", "P99")})
    a = agg["a"]
    # every per-panelist field is aggregated as the mean of the panelist values (same key); counts also get <key>_sum
    assert set(a) == {"panelists", "n_panelists", "n_items", "mean_rating", "share_45", "sentinel_ratings_mean",
                      "n_comments", "comment_chars_mean", "risk_chars_mean", "change_chars_mean", "competence_notes",
                      "role_refs", "n_items_sum", "n_comments_sum", "competence_notes_sum", "role_refs_sum"}
    assert list(agg) == ["a", "b"] and a["panelists"] == ["P01", "P02"] and a["n_panelists"] == 2
    assert a["mean_rating"] == 3.5 and a["share_45"] == 0.7
    assert a["comment_chars_mean"] == pytest.approx(d["P01"]["comment_chars_mean"])     # P02 has no comment: undefined
    assert a["risk_chars_mean"] == pytest.approx((d["P01"]["risk_chars_mean"] + 6) / 2)
    assert (a["n_comments_sum"], a["n_comments"]) == (2, 1.0)
    assert (a["competence_notes_sum"], a["competence_notes"]) == (2, 1.0)
    assert (a["role_refs_sum"], a["role_refs"]) == (3, 1.5)
    assert (a["n_items_sum"], a["n_items"]) == (10, 5.0)
    assert a["sentinel_ratings_mean"] == {"P1.4": 3.0, "P2.3": 1.0, "P2.4": 1.5}
    b = agg["b"]
    assert b["panelists"] == [] and b["n_panelists"] == 0 and b["mean_rating"] is None and b["n_comments_sum"] == 0
    # 12 panelists: mean_rating = panelist number, one role reference for P04 only
    per = {p: {"n_items": 5, "mean_rating": float(k), "share_45": 0.5, "sentinel_ratings": {"P1.4": 1},
               "n_comments": k, "comment_chars_mean": None, "risk_chars_mean": 10.0, "change_chars_mean": 20.0,
               "competence_notes": 0, "role_refs": int(p == "P04")} for k, p in enumerate(PANEL, start=1)}
    by_arm = an.aggregate(per, an.arms_from_panel(REQUESTED))
    assert {k: v["mean_rating"] for k, v in by_arm.items()} == {"haiku": 5.0, "sonnet": 6.0, "opus": 7.0, "opus-max": 8.0}
    assert {k: v["role_refs_sum"] for k, v in by_arm.items()} == {"haiku": 0, "sonnet": 0, "opus": 0, "opus-max": 1}
    assert by_arm["opus"]["n_comments_sum"] == 3 + 7 + 11 and by_arm["haiku"]["comment_chars_mean"] is None
    by_group = an.aggregate(per, an.GROUPS)
    assert {k: v["mean_rating"] for k, v in by_group.items()} == {"practice": 2.5, "research": 6.5, "governance": 10.5}
    assert all(v["n_panelists"] == 4 for v in by_group.values())


def test_spearman_known_values():
    assert an.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert an.spearman([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == pytest.approx(-1.0)
    # ties: y ranks 1.5, 1.5, 3, 4 against 1..4 -> 4.5 / sqrt(5 * 4.5) = sqrt(0.9)
    assert an.spearman([1, 2, 3, 4], [1, 1, 2, 3]) == pytest.approx(math.sqrt(0.9), abs=1e-12)
    assert an.spearman([1, 2, 3, 4], [3, 3, 3, 3]) is None
    assert an.spearman([2, 2, 2], [1, 2, 3]) is None
    assert an.spearman([1, 2], [1, 2]) is None
    assert an.spearman([], []) is None


def _write_inst(path, pid, blocks, part=None):
    d = {"panelist_id": pid, "proposals": [{"proposal_id": prop, "position": pos,
                                            "items": [{"item_id": i, "position": ip} for i, ip in items]}
                                           for prop, pos, items in blocks]}
    if part:
        d["part"] = {"index": part[0], "count": part[1]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def test_load_positions_merges_parts_in_reading_order(tmp_path):
    rd = tmp_path / "R2"
    # P01 in two parts: part1 holds blocks 1-2, part2 holds block 3; items listed out of order inside the blocks
    _write_inst(rd / "instruments" / "P01.part1.json", "P01",
                [("P2", 1, [("P2.2", 2), ("P2.1", 1)]), ("P1", 2, [("P1.3", 3), ("P1.1", 1), ("P1.4", 2)])], (1, 2))
    _write_inst(rd / "instruments" / "P01.part2.json", "P01", [("P3", 3, [("P3.1", 1), ("P3.N1", 2)])], (2, 2))
    _write_inst(rd / "instruments" / "P02.json", "P02", [("P1", 2, [("P1.1", 1)]), ("P2", 1, [("P2.1", 1), ("P2.2", 2)])])
    (rd / "instruments" / "notes.txt").write_text("not an instrument", encoding="utf-8")
    pos = an.load_positions(rd)
    assert sorted(pos) == ["P01", "P02"]
    assert pos["P01"] == {"P2.1": 1, "P2.2": 2, "P1.1": 3, "P1.4": 4, "P1.3": 5, "P3.1": 6, "P3.N1": 7}
    assert pos["P02"] == {"P2.1": 1, "P2.2": 2, "P1.1": 3}


def test_position_effect_excludes_sentinels_from_rho():
    order = ["P1.1", "P1.4", "P1.2", "P1.3", "P2.3", "P2.1", "P2.2"]          # P1.4 and P2.3 are sentinels
    positions = {p: {i: k for k, i in enumerate(order, start=1)} for p in ("P01", "P02", "P03", "P04")}
    positions["P04"] = {"P1.1": 1, "P1.4": 2, "P1.2": 3}
    ratings = {
        "P01": {"P1.1": 1, "P1.4": 5, "P1.2": 2, "P1.3": 3, "P2.3": 1, "P2.1": 4, "P2.2": 5},   # rises; sentinels break it
        "P02": {"P1.1": 5, "P1.4": 1, "P1.2": 4, "P1.3": 3, "P2.3": 5, "P2.1": 2, "P2.2": 1},   # falls
        "P03": {"P1.1": 4, "P1.4": 1, "P1.2": 4, "P1.3": 4, "P2.3": 1, "P2.1": 4, "P2.2": 4},   # constant
        "P04": {"P1.1": 4, "P1.4": 1, "P1.2": 5, "P1.3": 3, "P2.3": 1, "P2.1": 4, "P2.2": 4},   # 2 positioned items
    }
    pe = an.position_effect(ratings, positions, META)
    assert pe["panelists"]["P01"] == {"n": 5, "rho": 1.0}
    assert pe["panelists"]["P02"] == {"n": 5, "rho": -1.0}
    assert pe["panelists"]["P03"] == {"n": 5, "rho": None}
    assert pe["panelists"]["P04"] == {"n": 2, "rho": None}
    assert pe["summary"] == {"n_defined": 2, "median": 0.0, "min": -1.0, "max": 1.0}
    assert an.position_effect({"P03": ratings["P03"]}, positions, META)["summary"] == \
        {"n_defined": 0, "median": None, "min": None, "max": None}


def test_descriptives_written_and_existing_outputs_byte_identical(tmp_path):
    import hashlib
    base = write_study(tmp_path)
    write_round(base, "R1", make_round(R1_VEC))
    write_round(base, "R2", make_round(R2_VEC))
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    adir = base / "analysis"
    names = sorted(f.name for f in adir.iterdir())
    assert names == ["R1-stats.json", "R2-stats.json", "track-A-descriptives.json", "track-A-summary.json"]
    for name, sha in OLD_OUTPUT_SHA256.items():                         # the existing outputs are byte-identical
        assert hashlib.sha256((adir / name).read_bytes()).hexdigest() == sha, name
    assert "descriptives" not in json.loads((adir / "track-A-summary.json").read_text(encoding="utf-8"))
    desc = json.loads((adir / "track-A-descriptives.json").read_text(encoding="utf-8"))
    assert set(desc) == {"track", "definitions", "rounds"} and desc["track"] == "A"
    assert list(desc["rounds"]) == ["R1", "R2"]
    assert desc["definitions"]["label"] == "додатковий аналіз; автоматичний підрахунок за шаблонами"
    assert desc["definitions"]["competence_regex"] == an.COMPETENCE_RX.pattern
    for block in desc["rounds"].values():
        assert set(block) == {"panelists", "by_arm", "by_group", "position_effect"}
        assert sorted(block["panelists"]) == PANEL
        assert list(block["by_arm"]) == list(an.ARM_ORDER) and list(block["by_group"]) == list(an.GROUPS)
        assert all(v["n_panelists"] == 3 for v in block["by_arm"].values())
        assert set(block["position_effect"]) == {"panelists", "summary"}
        p1 = block["panelists"]["P01"]
        assert p1["sentinel_ratings"] == {"P1.4": 5, "P2.3": 4, "P2.4": 1} and p1["n_items"] == 5
        assert p1["risk_chars_mean"] == len("Ризик, достатньо довгий текст.") and p1["n_comments"] == 0
    # the position effect is computed from the panelist's own instrument (positions differ per panelist)
    pos = an.load_positions(base / "R1")
    assert desc["rounds"]["R1"]["position_effect"] == json.loads(json.dumps(an.position_effect(make_round(R1_VEC), pos, META)))
    assert an.descriptives(tmp_path) == desc
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 0
    # --check covers the new file: a changed or a missing descriptives file fails it
    f = adir / "track-A-descriptives.json"
    bad = copy.deepcopy(desc)
    bad["rounds"]["R1"]["panelists"]["P01"]["mean_rating"] = 1.5
    f.write_text(json.dumps(bad), encoding="utf-8")
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 1
    f.unlink()
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 1
    assert an.main(["--root", str(tmp_path), "--track", "A"]) == 0
    assert an.main(["--root", str(tmp_path), "--track", "A", "--check"]) == 0
    for name, sha in OLD_OUTPUT_SHA256.items():
        assert hashlib.sha256((adir / name).read_bytes()).hexdigest() == sha, name
    # R1-RT is never part of the descriptives (A-28); a track without recorded rounds has none
    assert list(an.descriptives(tmp_path)["rounds"]) == ["R1", "R2"]
    assert an.descriptives(tmp_path, "B") is None
