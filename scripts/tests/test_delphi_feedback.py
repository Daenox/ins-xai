"""Tests for scripts/delphi/feedback.py: R2/R3 controlled feedback (protocol 10.2-10.4, 12.1)."""
import copy
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import build_instrument as bi  # noqa: E402
import feedback as fb  # noqa: E402
import validate as V  # noqa: E402
from dcommon import load_stats  # noqa: E402

BANK = json.loads((ROOT / "scripts" / "tests" / "fixtures" / "delphi" / "bank_fixture.json").read_text(encoding="utf-8"))
PANEL = [f"P{i:02d}" for i in range(1, 13)]
VERBATIM_RE = re.compile(r"^(C|RISK)-[A-Za-z0-9.-]+-[0-9]{2,3}$")
ST = load_stats()


def dc(x):
    return copy.deepcopy(x)


def all_items(bank=BANK):
    return [it["item_id"] for p in bank["proposals"] for it in p["items"]]


def rating_for(pid, item_id):
    # deterministic, varied ratings: 1..5 depending on panelist and item
    return 1 + (int(pid[1:]) * 7 + sum(map(ord, item_id))) % 5


def make_response(pid, comments=None, risks=None, round_code="R1", bank=BANK, skip_items=()):
    comments = comments or {}
    ratings = []
    for it in all_items(bank):
        if it in skip_items:
            continue
        r = {"item_id": it, "rating": rating_for(pid, it)}
        if it in comments.get(pid, {}):
            r["comment"] = comments[pid][it]
        ratings.append(r)
    props = []
    for p in bank["proposals"]:
        pr = (risks or {}).get(pid, {})
        props.append({"proposal_id": p["proposal_id"], "main_risk": pr.get(p["proposal_id"], f"Ризик {p['proposal_id']} від учасника №{pid[1:]}, довгий текст."),
                      "what_to_change": f"Зміна {p['proposal_id']} від учасника №{pid[1:]}, довгий текст.", "new_items": []})
    return {"schema_version": "1.0", "instrument_id": f"{round_code}-{pid}", "round": round_code, "panelist_id": pid,
            "ratings": ratings, "proposals": props}


def responses(comments=None, risks=None, panel=PANEL):
    return {pid: make_response(pid, comments, risks) for pid in panel}


def r2_bank():
    b = dc(BANK)
    return b


# ------------------------------------------------------------------ text helpers

def test_normalize_text():
    assert fb.normalize_text("  Той САМИЙ   коментар. ") == fb.normalize_text("той самий коментар")
    assert fb.normalize_text("«Так!»") == fb.normalize_text("так")
    assert fb.normalize_text("é") == fb.normalize_text("é")        # NFC
    assert fb.normalize_text("А.Б") != fb.normalize_text("АБ")           # only the ends are stripped


def test_anonymize_removes_panelist_ids_only():
    assert fb.anonymize("P03 і Р04 вважають, що P5.2 слабкий.") == "і вважають, що P5.2 слабкий."
    assert fb.anonymize("Зауваження PL1 та PL2.") == "Зауваження та ."
    assert fb.anonymize("Див. P3.4v2 і P8 та P1.") == "Див. P3.4v2 і P8 та P1."
    assert fb.anonymize("Р12: ні") == ": ні"            # Cyrillic Р
    assert fb.anonymize("Без ідентифікаторів  з  пробілами") == "Без ідентифікаторів з пробілами"


# ------------------------------------------------------------------ statistics

def test_item_stats_use_stats_py():
    vec = [3, 3, 3] + [5] * 9
    s = fb.item_stats(vec)
    assert s == {"n": 12, "median": 5, "q1": 4.5, "q3": 5, "iqr": 0.5, "counts": {"1": 0, "2": 0, "3": 3, "4": 0, "5": 9}}
    vec = [3, 3, 3] + [4] * 4 + [5] * 5
    assert fb.item_stats(vec)["iqr"] == 1.25


# ------------------------------------------------------------------ pool: dedupe, ids, shuffle

def test_pool_dedupes_exact_normalised_matches_and_keeps_panelist_map():
    com = {"P01": {"P5.2": "Варто уточнити, що таке повний розв’язок."},
           "P02": {"P5.2": "варто уточнити, що таке повний розв’язок"},
           "P03": {"P5.2": "Зовсім інший коментар."}}
    pool = fb.build_pool(responses(com), "R1", "TESTSEED")
    entries = [e for e in pool["entries"] if e["kind"] == "C" and e["item"] == "P5.2"]
    assert len(entries) == 2
    dup = [e for e in entries if len(e["panelists"]) == 2][0]
    assert dup["panelists"] == ["P01", "P02"]
    assert all(VERBATIM_RE.match(e["id"]) for e in entries)
    assert all(e["id"].startswith("C-R1-P5.2-") for e in entries)


def test_pool_ids_are_not_ordered_by_panelist():
    com = {pid: {"P5.2": f"Унікальний коментар номер {i}."} for i, pid in enumerate(PANEL)}
    pool = fb.build_pool(responses(com), "R1", "TESTSEED")
    entries = sorted((e for e in pool["entries"] if e["item"] == "P5.2"), key=lambda e: e["id"])
    order = [e["panelists"][0] for e in entries]
    assert order != sorted(order) and sorted(order) == PANEL
    pool2 = fb.build_pool(dict(reversed(list(responses(com).items()))), "R1", "TESTSEED")
    assert {e["id"]: e["text"] for e in pool["entries"]} == {e["id"]: e["text"] for e in pool2["entries"]}   # input order is irrelevant
    pool3 = fb.build_pool(responses(com), "R1", "OTHERSEED")
    assert {e["id"]: e["text"] for e in pool["entries"]} != {e["id"]: e["text"] for e in pool3["entries"]}


def test_pool_kinds_and_id_formats():
    r = responses()
    r["P04"]["proposals"][1]["new_items"] = [{"text": "Учень бачить рівень підказки.", "rationale": None}]
    pool = fb.build_pool(r, "R1", "TESTSEED")
    kinds = {e["kind"] for e in pool["entries"]}
    assert kinds == {"RISK", "CHG", "NEW"}                        # no item comments in these responses
    ids = [e["id"] for e in pool["entries"]]
    assert any(re.fullmatch(r"RISK-R1-P5-\d\d", i) for i in ids)
    assert any(re.fullmatch(r"CHG-R1-P7-\d\d", i) for i in ids)
    assert any(re.fullmatch(r"NEW-R1-P5-\d\d", i) for i in ids)
    assert len(ids) == len(set(ids))


def test_pool_anonymises_and_skips_empty_comments():
    com = {"P01": {"P5.2": "P04 вважає інакше, ніж я."}, "P02": {"P5.2": ""}, "P03": {"P5.2": None}}
    pool = fb.build_pool(responses(com), "R1", "TESTSEED")
    texts = [e["text"] for e in pool["entries"] if e["item"] == "P5.2"]
    assert texts == ["вважає інакше, ніж я."]


# ------------------------------------------------------------------ building the views

def build_all(com=None, risks=None, bank=None, panel=PANEL, prev=None, budget=90000, pids=None):
    return fb.build_feedback(prev or responses(com, risks, panel), bank or r2_bank(), "R1", "R2", "TESTSEED",
                             pids or PANEL, budget=budget)


def test_carried_items_get_stats_comments_and_own_previous():
    com = {"P01": {"P5.2": "Коментар одного з учасників до сервера."}, "P06": {"P5.2": "Ще один коментар про блокування."}}
    out = build_all(com)
    view = out["panelists"]["P03"]["proposals"]["P5"]
    it = view["items"]["P5.2"]
    vec = [rating_for(p, "P5.2") for p in PANEL]
    assert it["feedback"]["stats"] == fb.item_stats(vec)
    assert it["feedback"]["comments"]["total"] == 2 and not it["feedback"]["comments"]["sampled"]
    assert {c["text"] for c in it["feedback"]["comments"]["shown"]} == {"Коментар одного з учасників до сервера.", "Ще один коментар про блокування."}
    assert it["own_previous"] == {"rating": rating_for("P03", "P5.2"), "comment": None}
    assert view["own_previous"] == {"main_risk": "Ризик P5 від учасника №03, довгий текст.", "what_to_change": "Зміна P5 від учасника №03, довгий текст."}
    assert view["panel_risks"]["total"] == 12


def test_own_previous_comment_is_returned_verbatim_not_anonymised():
    com = {"P03": {"P5.2": "Мій власний коментар."}}
    out = build_all(com)
    assert out["panelists"]["P03"]["proposals"]["P5"]["items"]["P5.2"]["own_previous"]["comment"] == "Мій власний коментар."


def test_sentinels_get_feedback_like_everything_else():
    out = build_all()
    for pid in ("P01", "P09"):
        for prop, iid in (("P3", "P3.4"), ("P5", "P5.4"), ("P7", "P7.4")):
            assert out["panelists"][pid]["proposals"][prop]["items"][iid]["feedback"]["stats"]["n"] == 12


def test_revised_item_uses_parent_stats_and_new_item_has_none():
    b = r2_bank()
    b["proposals"][1]["items"][1].update({"item_id": "P5.2v2", "origin": "revised", "parent_id": "P5.2", "change_note": "Уточнено."})
    b["proposals"][1]["items"].append({"item_id": "P5.N1", "text": "Учень бачить рівень підказки.", "origin": "new", "packet_refs": [],
                                       "images": [], "change_note": "Нове.", "sentinel": False})
    com = {"P01": {"P5.2": "Коментар до батьківського твердження."}}
    out = build_all(com, bank=b)
    items = out["panelists"]["P03"]["proposals"]["P5"]["items"]
    assert items["P5.2v2"]["feedback"]["stats"] == fb.item_stats([rating_for(p, "P5.2") for p in PANEL])
    assert items["P5.2v2"]["own_previous"]["rating"] == rating_for("P03", "P5.2")
    assert items["P5.2v2"]["feedback"]["comments"]["shown"][0]["id"].startswith("C-R1-P5.2-")
    assert items["P5.N1"] == {"feedback": None, "own_previous": None}


def test_missing_previous_panelist_has_no_own_previous():
    out = build_all(prev=responses(panel=PANEL[:11]), pids=PANEL)
    v = out["panelists"]["P12"]["proposals"]["P5"]
    assert v["own_previous"] is None and all(i["own_previous"] is None for i in v["items"].values())
    assert v["items"]["P5.2"]["feedback"]["stats"]["n"] == 11


def test_per_panelist_shuffle_is_deterministic_and_differs():
    com = {pid: {"P5.2": f"Унікальний коментар №{i} до сервера."} for i, pid in enumerate(PANEL)}
    a = build_all(com)
    b = build_all(com)
    assert a == b
    orders = {pid: [c["id"] for c in a["panelists"][pid]["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]["shown"]] for pid in PANEL}
    assert len({tuple(o) for o in orders.values()}) > 1
    assert all(sorted(o) == sorted(orders["P01"]) for o in orders.values())


def test_no_status_labels_or_individual_ratings_or_ids_in_views():
    com = {"P01": {"P5.2": "P02 і P03 не згодні."}}
    text = json.dumps(build_all(com)["panelists"], ensure_ascii=False).lower()
    for banned in ("consensus", "консенсус", "sentinel", "flaw", "rejection"):
        assert banned not in text
    shown = json.dumps([c for pid in PANEL for c in build_all(com)["panelists"][pid]["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]["shown"]], ensure_ascii=False)
    assert "P02" not in shown and "P03" not in shown


# ------------------------------------------------------------------ budget

def long_comments(n_each, length):
    return {pid: {"P5.2": "к" * length + f" №{pid[1:]}"} for pid in PANEL}


def shown_chars(view):
    total = 0
    for p in view["proposals"].values():
        total += sum(len(c["text"]) for i in p["items"].values() if i["feedback"] for c in i["feedback"]["comments"]["shown"])
        total += sum(len(c["text"]) for c in p["panel_risks"]["shown"])
    return total


def test_budget_not_exceeded_is_no_cap():
    out = build_all(long_comments(1, 50), budget=90000)
    v = out["panelists"]["P01"]
    assert not v["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]["sampled"]
    assert out["meta"]["P01"]["k"] is None


def test_budget_cap_largest_uniform_k_and_seeded_subsets():
    com = long_comments(1, 500)                     # 12 comments x ~504 chars on P5.2, plus 12 short risks per proposal
    out = build_all(com, budget=3000)
    for pid in PANEL:
        v = out["panelists"][pid]
        assert shown_chars(v) <= 3000
        k = out["meta"][pid]["k"]
        assert k is not None and k >= 1
        c = v["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]
        assert c["total"] == 12 and len(c["shown"]) == min(k, 12) and c["sampled"] is (12 > k)
        # k is maximal: k + 1 would not fit
        assert fb.chars_with_cap(out["lists"][pid], k + 1) > 3000
        assert fb.chars_with_cap(out["lists"][pid], k) <= 3000
    a = out["panelists"]["P01"]["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]["shown"]
    again = build_all(com, budget=3000)["panelists"]["P01"]["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]["shown"]
    assert a == again                                                      # seeded
    others = [out["panelists"][p]["proposals"]["P5"]["items"]["P5.2"]["feedback"]["comments"]["shown"] for p in PANEL]
    assert len({tuple(c["id"] for c in o) for o in others}) > 1             # subsets differ between panelists


def test_own_previous_answers_do_not_count_toward_the_budget():
    prev = responses()
    prev["P01"]["proposals"][1]["main_risk"] = "р" * 600
    out = build_all(prev=prev, budget=90000)
    assert out["panelists"]["P01"]["proposals"]["P5"]["own_previous"]["main_risk"] == "р" * 600
    assert out["meta"]["P01"]["k"] is None


# ------------------------------------------------------------------ integration with build_instrument

def test_views_produce_valid_r2_instruments():
    com = {"P01": {"P5.2": "Коментар один."}, "P02": {"P3.1": "Коментар два."}}
    out = build_all(com)
    for pid in ("P01", "P08", "P12"):
        r = bi.build_instrument(r2_bank(), "R2", pid, feedback=out["panelists"][pid])
        assert V.validate_instrument(r["instrument"]) == []
        text = json.dumps(r["instrument"], ensure_ascii=False)
        assert "sentinel" not in text and "flaw_kind" not in text


def test_every_comment_id_in_views_is_schema_conformant():
    com = {pid: {"P3.1": f"Коментар {pid} до першого."} for pid in PANEL}
    out = build_all(com)
    ids = [c["id"] for pid in PANEL for p in out["panelists"][pid]["proposals"].values()
           for i in p["items"].values() if i["feedback"] for c in i["feedback"]["comments"]["shown"]]
    ids += [c["id"] for pid in PANEL for p in out["panelists"][pid]["proposals"].values() for c in p["panel_risks"]["shown"]]
    assert ids and all(VERBATIM_RE.match(i) for i in ids)


# ------------------------------------------------------------------ loading valid attempts only

def test_load_previous_responses_uses_first_valid_attempts(tmp_path):
    rd = tmp_path / "R1"
    inst = bi.build_instrument(BANK, "R1", "P03")["instrument"]
    bi.write_instrument(rd / "instruments", inst)
    good = make_response("P03", comments={"P03": {"P5.2": ""}})
    (rd / "responses").mkdir()
    bad = dc(good)
    bad["ratings"][0]["rating"] = 9
    (rd / "responses" / "P03.json").write_text(json.dumps(bad), encoding="utf-8")
    (rd / "responses" / "P03.try2.json").write_text(json.dumps(good), encoding="utf-8")
    out = fb.load_previous_responses(rd, ["P03", "P04"])
    assert list(out) == ["P03"]
    assert "comment" not in out["P03"]["ratings"][0]                    # empty comments normalised away


# ------------------------------------------------------------------ R2 fixes (plan 2026-11-30 Task 4.2)

def test_feedback_ignores_proposals_of_another_track():
    """Defect (a): a bank that also holds Track B proposals must not fail ("no previous ratings for item P8.1")."""
    b = r2_bank()
    b["proposals"].append({"proposal_id": "P8", "title": "Пропозиція другого треку", "packet_file": "P8.md", "track": "B",
                           "items": [{"item_id": "P8.1", "text": "Твердження другого треку для перевірки.", "origin": "initial",
                                      "packet_refs": ["P8-§1"], "images": [], "change_note": None}]})
    out = build_all(bank=b)
    for pid in PANEL:
        assert "P8" not in out["panelists"][pid]["proposals"]
        assert "RISK:P8" not in out["lists"][pid] and "C:P8.1" not in out["lists"][pid]
    assert out["panelists"] == build_all()["panelists"]                      # Track A views unchanged by the Track B block
    r = bi.build_instrument(b, "R2", "P05", feedback=out["panelists"]["P05"])
    assert V.validate_instrument(r["instrument"]) == [] and "P8" not in r["proposal_order"]


def test_load_previous_responses_skips_audit_failed_attempts(tmp_path):
    rd = tmp_path / "R1"
    for pid in ("P03", "P04", "P05"):
        bi.write_instrument(rd / "instruments", bi.build_instrument(BANK, "R1", pid)["instrument"])
    (rd / "responses").mkdir()
    first = make_response("P03")
    second = make_response("P03")
    second["ratings"][0]["rating"] = 1 + second["ratings"][0]["rating"] % 5    # tells the two attempts apart
    (rd / "responses" / "P03.json").write_text(json.dumps(first), encoding="utf-8")
    (rd / "responses" / "P03.try2.json").write_text(json.dumps(second), encoding="utf-8")
    (rd / "responses" / "P04.json").write_text(json.dumps(make_response("P04")), encoding="utf-8")
    (rd / "responses" / "P05.json").write_text(json.dumps(make_response("P05")), encoding="utf-8")
    before = fb.load_previous_responses(rd, ["P03", "P04", "P05"])
    assert before["P03"]["ratings"][0]["rating"] == first["ratings"][0]["rating"]
    (rd / "audit").mkdir()
    audit = {"round": "R1", "spawns": {"P03": {"passed": False, "guard_blocked_attempts": 0},
                                       "P03.try2": {"passed": True, "guard_blocked_attempts": 0},
                                       "P04": {"passed": False, "guard_blocked_attempts": 1},
                                       "P05": {"passed": True, "guard_blocked_attempts": 3}}}
    (rd / "audit" / "audit.json").write_text(json.dumps(audit), encoding="utf-8")
    out = fb.load_previous_responses(rd, ["P03", "P04", "P05"])
    assert sorted(out) == ["P03", "P05"]                                       # P04's only attempt failed the audit
    assert out["P03"]["ratings"][0]["rating"] == second["ratings"][0]["rating"]   # first attempt failed: try2 counts


# ------------------------------------------------------------------ R3 characterization (plan 2026-12-01 Task 3; A-16, A-17)
# The fixture bank has proposals P3, P5 and P7, so the R2 version and new item are P5.2v2 (from P5.2) and P5.N1 (the plan's
# P1.2v2 / P2.N1).  Sentinels of the fixture: P3.4, P5.4, P7.4.  These tests pin existing behaviour: feedback.py uses the
# parent only for origin "revised".

R3_SENTINELS = ("P3.4", "P5.4", "P7.4")


def _r2_lineage_bank():
    b = r2_bank()
    b["bank_version"] = "R2"
    b["proposals"][1]["items"][1].update({"item_id": "P5.2v2", "origin": "revised", "parent_id": "P5.2",
                                          "change_note": "Уточнено."})
    b["proposals"][1]["items"].append({"item_id": "P5.N1", "text": "Учень бачить рівень підказки.", "origin": "new",
                                       "parent_id": None, "packet_refs": ["P5-§1"], "images": [], "change_note": "Нове.",
                                       "sentinel": False, "claims": [], "spec_ids": []})
    return b


def _r3_carried_bank(r2b, carried):
    """A-16: kept items carried at their R2 version with origin "initial" and change_note None, parent_id unchanged."""
    b = dc(r2b)
    b["bank_version"] = "R3"
    for p in b["proposals"]:
        p["items"] = [dict(it, origin="initial", change_note=None) for it in p["items"] if it["item_id"] in carried]
    b["proposals"] = [p for p in b["proposals"] if p["items"]]
    return b


def _r2_responses(r2b, com=None):
    return {pid: make_response(pid, com, round_code="R2", bank=r2b) for pid in PANEL}


def test_r3_carried_versions_and_new_items_get_their_own_previous_round_feedback():
    r2b = _r2_lineage_bank()
    com = {"P01": {"P5.2v2": "Коментар до нової версії."}, "P02": {"P5.N1": "Коментар до нового твердження."}}
    b3 = _r3_carried_bank(r2b, {"P5.2v2", "P5.N1", *R3_SENTINELS})
    assert _items_of(b3)["P5.2v2"]["parent_id"] == "P5.2" and _items_of(b3)["P5.N1"]["origin"] == "initial"
    out = fb.build_feedback(_r2_responses(r2b, com), b3, "R2", "R3", "TESTSEED", PANEL)
    for pid in ("P01", "P02", "P07"):
        items = out["panelists"][pid]["proposals"]["P5"]["items"]
        for iid in ("P5.2v2", "P5.N1"):
            it = items[iid]
            assert it["feedback"]["stats"] == fb.item_stats([rating_for(p, iid) for p in PANEL]), (pid, iid)
            assert it["own_previous"]["rating"] == rating_for(pid, iid), (pid, iid)
            assert it["feedback"]["comments"]["total"] == 1
            assert it["feedback"]["comments"]["shown"][0]["id"].startswith(f"C-R2-{iid}-")
        assert out["lists"][pid]["C:P5.2v2"] == ["Коментар до нової версії."]
        assert out["lists"][pid]["C:P5.N1"] == ["Коментар до нового твердження."]
    # the parent's ratings would differ: the version's own vector is used, not P5.2's
    assert fb.item_stats([rating_for(p, "P5.2v2") for p in PANEL]) != fb.item_stats([rating_for(p, "P5.2") for p in PANEL])
    assert out["panelists"]["P01"]["proposals"]["P5"]["items"]["P5.2v2"]["own_previous"]["comment"] == "Коментар до нової версії."
    assert set(out["panelists"]["P01"]["proposals"]) == {"P3", "P5", "P7"}
    r = bi.build_instrument(b3, "R3", "P05", feedback=out["panelists"]["P05"])
    assert V.validate_instrument(r["instrument"]) == []


def test_r3_revised_item_takes_its_r2_parents_feedback():
    r2b = _r2_lineage_bank()
    com = {"P03": {"P5.2v2": "Коментар до версії другого раунду."}}
    b3 = _r3_carried_bank(r2b, {"P5.2v2", "P5.N1", *R3_SENTINELS})
    v3 = _items_of(b3)["P5.2v2"]
    v3.update({"item_id": "P5.2v3", "origin": "revised", "parent_id": "P5.2v2", "change_note": "Виправлено опис системи."})
    out = fb.build_feedback(_r2_responses(r2b, com), b3, "R2", "R3", "TESTSEED", PANEL)
    for pid in ("P03", "P09"):
        it = out["panelists"][pid]["proposals"]["P5"]["items"]["P5.2v3"]
        assert it["feedback"]["stats"] == fb.item_stats([rating_for(p, "P5.2v2") for p in PANEL])
        assert it["own_previous"]["rating"] == rating_for(pid, "P5.2v2")
        assert [c["id"][:len("C-R2-P5.2v2-")] for c in it["feedback"]["comments"]["shown"]] == ["C-R2-P5.2v2-"]
    assert out["panelists"]["P03"]["proposals"]["P5"]["items"]["P5.2v3"]["own_previous"]["comment"] == \
        "Коментар до версії другого раунду."


def _items_of(bank):
    return {it["item_id"]: it for p in bank["proposals"] for it in p["items"]}
