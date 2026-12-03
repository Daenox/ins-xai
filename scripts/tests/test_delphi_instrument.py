"""Tests for scripts/delphi/build_instrument.py: item bank -> personal shuffled instruments (protocol 5, 5.8, 5.9, 10.3)."""
import copy
import hashlib
import json
import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import build_instrument as bi  # noqa: E402
import validate as V  # noqa: E402

BANK = json.loads((ROOT / "scripts" / "tests" / "fixtures" / "delphi" / "bank_fixture.json").read_text(encoding="utf-8"))
INTERNAL_MARKERS = ["sentinel", "flaw_kind", "S-A", "S-B", "S-C", "claims", "spec_ids", "parent_id", "RQ-0", "TESTSEED"]
ALL_ITEMS = {it["item_id"] for p in BANK["proposals"] for it in p["items"]}


def dc(x):
    return copy.deepcopy(x)


def build(pid="P03", rnd="R1", bank=None, **kw):
    return bi.build_instrument(bank or BANK, rnd, pid, **kw)


def item_ids(instr):
    return [it["item_id"] for p in instr["proposals"] for it in p["items"]]


# ------------------------------------------------------------------ seeds and order

def test_seed_formula_is_the_protocol_formula():
    expect = int(hashlib.sha256(b"TESTSEED|R1|P03").hexdigest()[:8], 16)
    assert build()["seed"] == expect == bi.seed_for("TESTSEED", "R1", "P03")


def test_order_is_reproducible_from_the_seed_alone():
    r = build()
    rng = random.Random(r["seed"])
    props = [dc(p) for p in BANK["proposals"]]
    rng.shuffle(props)
    expected = []
    for p in props:
        items = [it["item_id"] for it in p["items"]]
        rng.shuffle(items)
        expected += items
    assert item_ids(r["instrument"]) == expected


def test_golden_order_for_fixture_seed():
    # pinned from the first run of the implementation: guards against accidental changes of the shuffle procedure
    r = build("P03")
    assert [p["proposal_id"] for p in r["instrument"]["proposals"]] == GOLDEN_BLOCKS
    assert item_ids(r["instrument"]) == GOLDEN_ITEMS


GOLDEN_BLOCKS = ["P7", "P5", "P3"]
GOLDEN_ITEMS = ["P7.2", "P7.1", "P7.4", "P7.3", "P5.4", "P5.2", "P5.1", "P5.3", "P3.1", "P3.3", "P3.2", "P3.4"]


def test_deterministic_and_panelist_specific():
    a1, a2 = build("P03"), build("P03")
    assert a1 == a2
    orders = {pid: tuple(item_ids(build(pid)["instrument"])) for pid in ("P01", "P02", "P03", "P04", "P05", "P06")}
    assert len(set(orders.values())) > 1
    assert bi.seed_for("TESTSEED", "R1", "P03") != bi.seed_for("TESTSEED", "R2", "P03")
    assert bi.seed_for("TESTSEED", "R1", "P03") != bi.seed_for("OTHER", "R1", "P03")


def test_every_item_exactly_once_and_positions_are_sequential():
    ins = build("P07")["instrument"]
    ids = item_ids(ins)
    assert sorted(ids) == sorted(ALL_ITEMS) and len(ids) == len(set(ids))
    assert [p["position"] for p in ins["proposals"]] == [1, 2, 3]
    for p in ins["proposals"]:
        assert [it["position"] for it in p["items"]] == list(range(1, len(p["items"]) + 1))


# ------------------------------------------------------------------ no internal fields, schema validity

@pytest.mark.parametrize("pid", ["P01", "P05", "P12"])
def test_instrument_is_schema_valid_and_leaks_nothing(pid):
    r = build(pid)
    assert V.validate_instrument(r["instrument"]) == []
    text = json.dumps(r["instrument"], ensure_ascii=False)
    for marker in INTERNAL_MARKERS:
        assert marker not in text, marker


def test_sentinels_are_structurally_indistinguishable():
    ins = build()["instrument"]
    sentinel_ids = {"P3.4", "P5.4", "P7.4"}
    key_sets = {tuple(sorted(it)) for p in ins["proposals"] for it in p["items"]}
    assert len(key_sets) == 1
    s = [it for p in ins["proposals"] for it in p["items"] if it["item_id"] in sentinel_ids]
    assert len(s) == 3 and all(it["origin"] == "initial" and it["feedback"] is None for it in s)


def test_warns_when_initial_items_have_empty_packet_refs():
    r = build()
    assert any("packet_refs" in w and "N7" in w for w in r["warnings"])
    full = dc(BANK)
    for p in full["proposals"]:
        for it in p["items"]:
            it["packet_refs"] = it["packet_refs"] or [p["proposal_id"] + "-§1.1"]
    assert build(bank=full)["warnings"] == []


def test_reading_order_and_track_per_round():
    r1 = build(rnd="R1")["instrument"]
    assert r1["track"] == "A" and r1["reading_order"][:2] == ["00-instructions.md", "01-context.md"]
    assert "changes.md" not in r1["reading_order"]
    assert r1["reading_order"][2:] == [p["packet_file"] for p in r1["proposals"]]
    assert r1["instrument_id"] == "R1-P03"
    b = dc(BANK)
    for p in b["proposals"]:
        p["track"] = "B"
    assert build(rnd="R1-B", bank=b)["instrument"]["track"] == "B"


def test_pilot_round_uses_pilot_persona_ids():
    ins = build("PL1", "R0")["instrument"]
    assert ins["instrument_id"] == "R0-PL1" and V.validate_instrument(ins) == []
    with pytest.raises(ValueError):
        build("P03", "R0")


# ------------------------------------------------------------------ R2: feedback blocks

def fake_feedback(bank):
    st = {"n": 12, "median": 4, "q1": 4, "q3": 5, "iqr": 1, "counts": {"1": 0, "2": 0, "3": 2, "4": 5, "5": 5}}
    fb = {"proposals": {}}
    for p in bank["proposals"]:
        fb["proposals"][p["proposal_id"]] = {
            "own_previous": {"main_risk": "Попередній ризик, достатньо довгий.", "what_to_change": "Попередня зміна, достатньо довга."},
            "panel_risks": {"total": 0, "sampled": False, "shown": []},
            "items": {it["item_id"]: {"feedback": {"stats": st, "comments": {"total": 0, "sampled": False, "shown": []}},
                                      "own_previous": {"rating": 4, "comment": None}} for it in p["items"]}}
    return fb


def test_r2_requires_feedback_for_carried_items_and_accepts_it():
    with pytest.raises(ValueError):
        build(rnd="R2")
    r = build(rnd="R2", feedback=fake_feedback(BANK))
    ins = r["instrument"]
    assert V.validate_instrument(ins) == []
    assert ins["reading_order"][2] == "changes.md"
    for p in ins["proposals"]:
        assert p["own_previous"]["main_risk"].startswith("Попередній") and p["panel_risks"]["total"] == 0
        assert all(it["feedback"]["stats"]["n"] == 12 and it["own_previous"]["rating"] == 4 for it in p["items"])


def test_r2_new_items_get_no_feedback_and_revised_need_change_note():
    b = dc(BANK)
    b["proposals"][1]["items"].append({"item_id": "P5.N1", "text": "Учень бачить, на якому рівні підказки він перебуває.", "origin": "new",
                                       "packet_refs": [], "images": [], "change_note": "Нове твердження, запропоноване кількома учасниками.",
                                       "sentinel": False})
    b["proposals"][1]["items"][0].update({"item_id": "P5.1v2", "origin": "revised", "change_note": "Формулювання уточнено."})
    fb = fake_feedback(BANK)
    fb["proposals"]["P5"]["items"]["P5.1v2"] = fb["proposals"]["P5"]["items"].pop("P5.1")
    r = build(rnd="R2", bank=b, feedback=fb)
    items = {it["item_id"]: it for p in r["instrument"]["proposals"] for it in p["items"]}
    assert items["P5.N1"]["feedback"] is None and items["P5.N1"]["own_previous"] is None
    assert items["P5.1v2"]["feedback"] is not None
    bad = dc(b)
    bad["proposals"][1]["items"][0]["change_note"] = None
    with pytest.raises(ValueError):
        build(rnd="R2", bank=bad, feedback=fb)


def test_first_round_rejects_non_initial_items():
    b = dc(BANK)
    b["proposals"][0]["items"][0].update({"origin": "revised", "change_note": "x"})
    with pytest.raises(ValueError):
        build(bank=b)


# ------------------------------------------------------------------ bank checks

def test_check_bank_finds_problems():
    assert bi.check_bank(BANK) == []
    b = dc(BANK)
    b["proposals"][0]["items"].append(dc(b["proposals"][0]["items"][0]))
    assert any("P3.1" in e for e in bi.check_bank(b))
    b = dc(BANK)
    b["proposals"][0]["items"][0]["text"] = "коротко"
    assert bi.check_bank(b)
    b = dc(BANK)
    del b["master_seed"]
    assert any("master_seed" in e for e in bi.check_bank(b))
    b = dc(BANK)
    b["proposals"][0]["items"][0]["item_id"] = "S1"
    assert bi.check_bank(b)


# ------------------------------------------------------------------ writing files, size split

def big_feedback(bank, pad):
    fb = fake_feedback(bank)
    for pp in fb["proposals"].values():
        for v in pp["items"].values():
            v["feedback"]["comments"] = {"total": pad, "sampled": False, "shown": [
                {"id": f"C-R1-P3.1-{i:02d}", "text": "к" * 590} for i in range(pad)]}
    return fb


def test_small_instrument_is_one_file_with_indent_1_utf8_lf(tmp_path):
    r = build()
    files = bi.write_instrument(tmp_path, r["instrument"])
    assert [f.name for f in files] == ["P03.json"]
    raw = files[0].read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw
    text = raw.decode("utf-8")
    assert text == json.dumps(r["instrument"], ensure_ascii=False, indent=1) + "\n"
    assert "Пояснення" in text      # not \u-escaped


def test_large_instrument_is_split_at_block_boundaries_and_every_part_is_valid(tmp_path):
    r = build(rnd="R2", feedback=big_feedback(BANK, 8))
    whole = json.dumps(r["instrument"], ensure_ascii=False, indent=1)
    assert len(whole) > bi.MAX_CHARS
    files = bi.write_instrument(tmp_path, r["instrument"])
    assert len(files) >= 2
    assert [f.name for f in files] == [f"P03.part{k}.json" for k in range(1, len(files) + 1)]
    assert not (tmp_path / "P03.json").exists()
    parts = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    ids = []
    for k, part in enumerate(parts, start=1):
        assert part["part"] == {"index": k, "count": len(parts)}
        assert V.validate_instrument(part) == []
        text = files[k - 1].read_text(encoding="utf-8")
        assert len(text) <= bi.MAX_CHARS and text.count("\n") <= bi.MAX_LINES
        ids += [it["item_id"] for p in part["proposals"] for it in p["items"]]
    assert ids == item_ids(r["instrument"])
    assert [p["proposal_id"] for part in parts for p in part["proposals"]] == [p["proposal_id"] for p in r["instrument"]["proposals"]]
    # the parts are acceptable input for the response validator's coverage check
    resp = {"schema_version": "1.0", "instrument_id": "R2-P03", "round": "R2", "panelist_id": "P03",
            "ratings": [{"item_id": i, "rating": 4} for i in ids],
            "proposals": [{"proposal_id": p["proposal_id"], "main_risk": "Ризик, достатньо довгий текст.",
                           "what_to_change": "Зміна, достатньо довгий текст.", "new_items": []} for p in r["instrument"]["proposals"]]}
    assert V.validate_response(resp, parts).valid


def test_single_block_larger_than_the_limit_cannot_be_split(tmp_path):
    r = build(rnd="R2", feedback=big_feedback(BANK, 120))
    with pytest.raises(ValueError):
        bi.write_instrument(tmp_path, r["instrument"])


def test_write_never_silently_overwrites_a_different_file(tmp_path):
    r = build()
    bi.write_instrument(tmp_path, r["instrument"])
    bi.write_instrument(tmp_path, r["instrument"])                 # identical content: fine
    other = build("P03", bank={**dc(BANK), "master_seed": "OTHER"})
    with pytest.raises(FileExistsError):
        bi.write_instrument(tmp_path, other["instrument"])
    bi.write_instrument(tmp_path, other["instrument"], overwrite=True)


# ------------------------------------------------------------------ whole round and retest

def test_build_round_writes_instruments_and_seed_log(tmp_path):
    out = tmp_path / "R1" / "instruments"
    log = bi.build_round(BANK, "R1", out)
    assert sorted(p.name for p in out.glob("P*.json")) == [f"P{i:02d}.json" for i in range(1, 13)]
    seeds = json.loads((tmp_path / "R1" / "seeds.json").read_text(encoding="utf-8"))
    assert seeds["P03"]["seed"] == bi.seed_for("TESTSEED", "R1", "P03")
    assert seeds["P03"]["files"] == ["P03.json"] and len(seeds["P03"]["sha256"]["P03.json"]) == 64
    assert seeds["P03"]["item_order"] == item_ids(json.loads((out / "P03.json").read_text(encoding="utf-8")))
    assert log["P03"]["seed"] == seeds["P03"]["seed"]
    assert "sentinel" not in (tmp_path / "R1" / "seeds.json").read_text(encoding="utf-8")


def test_retest_instruments_are_byte_copies_with_round_r1(tmp_path):
    src = tmp_path / "R1" / "instruments"
    bi.build_round(BANK, "R1", src, panelists=["P01", "P06", "P11", "P08"])
    dst = tmp_path / "R1-RT" / "instruments"
    bi.copy_retest(src, dst, ["P01", "P06", "P11", "P08"])
    for pid in ("P01", "P06", "P11", "P08"):
        assert (dst / f"{pid}.json").read_bytes() == (src / f"{pid}.json").read_bytes()
        assert json.loads((dst / f"{pid}.json").read_text(encoding="utf-8"))["instrument_id"] == f"R1-{pid}"
    assert not (dst / "P02.json").exists()
