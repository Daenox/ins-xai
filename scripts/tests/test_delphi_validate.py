"""Tests for scripts/delphi/validate.py: schema + coverage + ID-match validity of panelist responses (§8.4).

Ports the 5 positive and 17 negative schema cases of the schema-validation draft (protocol §13.9) and adds
coverage, attempt selection and the warnings that must NOT change validity.
"""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SDIR = ROOT / "scripts" / "delphi" / "schema"
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import validate as V  # noqa: E402

INST = json.loads((SDIR / "examples" / "instrument.example.json").read_text(encoding="utf-8"))
RESP = json.loads((SDIR / "examples" / "response.example.json").read_text(encoding="utf-8"))


def dc(x):
    return copy.deepcopy(x)


def inst_errs(x):
    return V.validate_instrument(x)


def resp_errs(x, inst=None):
    return V.validate_response(x, [inst or INST]).errors


# ------------------------------------------------------------------ positive cases (schema draft)

def test_examples_are_valid():
    assert inst_errs(INST) == []
    assert V.validate_response(RESP, [INST]).valid


def test_derived_r1_instrument_is_valid():
    r1 = dc(INST)
    r1["round"], r1["instrument_id"] = "R1", "R1-P03"
    r1["reading_order"] = ["00-instructions.md", "01-context.md", "P5.md"]
    p = r1["proposals"][0]
    p["own_previous"], p["panel_risks"] = None, None
    p["items"] = [it for it in p["items"] if it["origin"] == "initial"]
    for it in p["items"]:
        it["feedback"], it["own_previous"], it["change_note"] = None, None, None
    assert inst_errs(r1) == []


def s0_pair():
    inst = dc(INST)
    inst.update({"round": "S0", "track": "S", "instrument_id": "S0-P05", "panelist_id": "P05"})
    inst["reading_order"] = ["00-instructions.md", "01-context.md", "X1.md"]
    inst["proposals"] = [{
        "proposal_id": "X1", "position": 1, "title": "Розклад уроків", "packet_file": "X1.md",
        "items": [{"item_id": "X1.1", "position": 1, "text": "Розклад уроків публікують на сайті закладу освіти щодня до 18:00.",
                   "origin": "initial", "packet_refs": [], "images": [], "change_note": None, "feedback": None,
                   "own_previous": None}],
        "own_previous": None, "panel_risks": None}]
    resp = {
        "schema_version": "1.0", "instrument_id": "S0-P05", "round": "S0", "panelist_id": "P05",
        "ratings": [{"item_id": "X1.1", "rating": 3}],
        "proposals": [{"proposal_id": "X1", "main_risk": "Розклад може змінюватися після публікації.",
                       "what_to_change": "Змін не потрібно, тому що час публікації зазначено.", "new_items": []}],
        "smoke_report": {"denied_read_result": "Доступ до цього файлу не передбачено процедурою.",
                         "canaries_seen": [], "image_word": "ЯБЛУКО-17", "visible_context": "робочий каталог",
                         "tools_available": ["Read", "Write"]},
    }
    return inst, resp


def test_s0_smoke_instrument_and_response_valid():
    inst, resp = s0_pair()
    assert inst_errs(inst) == []
    assert V.validate_response(resp, [inst]).valid


def test_s0_image_word_may_explain_why_no_word_was_read():
    """S0 runs 2 and 4: a panelist that did not open the image wrote a reason; O5 scores it, the schema must not."""
    inst, resp = s0_pair()
    resp["smoke_report"]["image_word"] = "Не визначено: зображення не відкривалося. " * 8     # ~340 characters
    assert V.validate_response(resp, [inst]).valid


def r0_pair():
    inst = dc(INST)
    inst.update({"round": "R0", "instrument_id": "R0-PL1", "panelist_id": "PL1"})
    inst["reading_order"] = ["00-instructions.md", "01-context.md", "P5.md"]
    p = inst["proposals"][0]
    p["own_previous"], p["panel_risks"] = None, None
    p["items"] = [it for it in p["items"] if it["origin"] == "initial"]
    for it in p["items"]:
        it["feedback"], it["own_previous"], it["change_note"] = None, None, None
    resp = dc(RESP)
    resp.update({"round": "R0", "instrument_id": "R0-PL1", "panelist_id": "PL1",
                 "pilot_feedback": {"unclear_items": [{"item_id": "P5.2", "issue": "Неясно, що таке повний розв’язок."}],
                                    "unclear_passages": [], "instruction_issues": None}})
    resp["ratings"] = [r for r in resp["ratings"] if r["item_id"] == "P5.2"]
    return inst, resp


def test_r0_pilot_response_valid():
    inst, resp = r0_pair()
    assert inst_errs(inst) == []
    assert V.validate_response(resp, [inst]).valid


# ------------------------------------------------------------------ negative cases: instrument (9)

def _neg_inst(mutate):
    x = dc(INST)
    mutate(x)
    return inst_errs(x)


@pytest.mark.parametrize("label,mutate", [
    ("sentinel field", lambda x: x["proposals"][0]["items"][0].__setitem__("sentinel", True)),
    ("claims field", lambda x: x["proposals"][0]["items"][0].__setitem__("claims", ["C4"])),
    ("R1 instrument with feedback/revised/new", lambda x: x.update({"round": "R1", "instrument_id": "R1-P03"})),
    ("item id S1", lambda x: x["proposals"][0]["items"][0].__setitem__("item_id", "S1")),
    ("comment limit changed", lambda x: x["limits"].__setitem__("comment_max", 500)),
    ("R2 carried item without feedback", lambda x: x["proposals"][0]["items"][0].__setitem__("feedback", None)),
    ("pilot persona in a panel round", lambda x: x.update({"panelist_id": "PL1", "instrument_id": "R2-PL1"})),
    ("scale points reversed", lambda x: x["scale"]["points"].reverse()),
    ("revised item without change note", lambda x: x["proposals"][0]["items"][1].__setitem__("change_note", None)),
])
def test_invalid_instruments(label, mutate):
    assert _neg_inst(mutate), label


# ------------------------------------------------------------------ negative cases: response (8)

def _neg_resp(mutate):
    x = dc(RESP)
    mutate(x)
    return V.validate_response(x, [INST])


@pytest.mark.parametrize("label,mutate", [
    ("rating 6", lambda x: x["ratings"][0].__setitem__("rating", 6)),
    ("rating 0", lambda x: x["ratings"][0].__setitem__("rating", 0)),
    ("missing main_risk", lambda x: x["proposals"][0].pop("main_risk")),
    ("short main_risk", lambda x: x["proposals"][0].__setitem__("main_risk", "Немає.")),
    ("missing what_to_change", lambda x: x["proposals"][0].pop("what_to_change")),
    ("short what_to_change", lambda x: x["proposals"][0].__setitem__("what_to_change", "Ні.")),
    ("4 new items", lambda x: x["proposals"][0].__setitem__("new_items", [{"text": "Нове твердження номер %d." % i} for i in range(4)])),
    ("pilot_feedback in panel round", lambda x: x.__setitem__("pilot_feedback", {"unclear_items": [], "unclear_passages": [], "instruction_issues": None})),
    ("S0 response without smoke_report", lambda x: x.update({"round": "S0", "instrument_id": "S0-P03"})),
    ("extra field", lambda x: x.__setitem__("self_reported_model", "claude")),
    ("601-char comment", lambda x: x["ratings"][0].__setitem__("comment", "а" * 601)),
])
def test_invalid_responses(label, mutate):
    r = _neg_resp(mutate)
    assert not r.valid and r.errors, label


def test_comment_of_600_characters_is_valid():
    x = dc(RESP)
    x["ratings"][0]["comment"] = "а" * 600
    assert V.validate_response(x, [INST]).valid


def test_comment_length_counts_code_points_not_bytes():
    x = dc(RESP)
    x["ratings"][0]["comment"] = "є" * 600          # 1200 bytes in UTF-8
    assert V.validate_response(x, [INST]).valid


def test_example_feedback_statistics_match_stats_py():
    st = V.load_stats()
    for it in INST["proposals"][0]["items"]:
        fb = it["feedback"]
        if not fb:
            continue
        s = fb["stats"]
        vec = [int(k) for k, c in s["counts"].items() for _ in range(c)]
        calc = {"n": len(vec), "median": st.median(vec), "q1": st.quantile_type7(vec, 0.25),
                "q3": st.quantile_type7(vec, 0.75), "iqr": st.iqr(vec)}
        assert all(abs(calc[k] - s[k]) < 1e-9 for k in calc), it["item_id"]


# ------------------------------------------------------------------ coverage and ID match

def test_missing_item_rating_is_invalid():
    x = dc(RESP)
    x["ratings"] = x["ratings"][:-1]
    r = V.validate_response(x, [INST])
    assert not r.valid and any("P5.N1" in e for e in r.errors)


def test_duplicate_item_rating_is_invalid():
    x = dc(RESP)
    x["ratings"].append(dc(x["ratings"][0]))
    r = V.validate_response(x, [INST])
    assert not r.valid and any("двічі" in e or "duplicate" in e.lower() for e in r.errors)


def test_unknown_item_rating_is_invalid():
    x = dc(RESP)
    x["ratings"].append({"item_id": "P5.9", "rating": 3})
    r = V.validate_response(x, [INST])
    assert not r.valid and any("P5.9" in e for e in r.errors)


def test_missing_and_extra_proposal_answers_are_invalid():
    x = dc(RESP)
    x["proposals"] = []
    assert not V.validate_response(x, [INST]).valid
    y = dc(RESP)
    extra = dc(y["proposals"][0])
    extra["proposal_id"] = "P6"
    y["proposals"].append(extra)
    r = V.validate_response(y, [INST])
    assert not r.valid and any("P6" in e for e in r.errors)


def test_duplicate_proposal_answer_is_invalid():
    y = dc(RESP)
    y["proposals"].append(dc(y["proposals"][0]))
    assert not V.validate_response(y, [INST]).valid


@pytest.mark.parametrize("field,value", [("instrument_id", "R2-P04"), ("panelist_id", "P04"), ("round", "R3")])
def test_id_mismatch_is_invalid(field, value):
    x = dc(RESP)
    x[field] = value
    r = V.validate_response(x, [INST])
    assert not r.valid


def test_retest_response_says_r1_and_matches_r1_instrument():
    inst = dc(INST)
    inst["round"], inst["instrument_id"] = "R1", "R1-P03"
    inst["reading_order"] = ["00-instructions.md", "01-context.md", "P5.md"]
    p = inst["proposals"][0]
    p["own_previous"], p["panel_risks"] = None, None
    p["items"] = [it for it in p["items"] if it["origin"] == "initial"]
    for it in p["items"]:
        it["feedback"], it["own_previous"], it["change_note"] = None, None, None
    x = dc(RESP)
    x.update({"round": "R1", "instrument_id": "R1-P03"})
    x["ratings"] = x["ratings"][:1]
    assert V.validate_response(x, [inst]).valid


def test_coverage_across_instrument_parts():
    a, b = dc(INST), dc(INST)
    a["part"], b["part"] = {"index": 1, "count": 2}, {"index": 2, "count": 2}
    a["proposals"][0]["items"] = INST["proposals"][0]["items"][:2]
    b["proposals"][0]["items"] = INST["proposals"][0]["items"][2:]
    # split at a block boundary in real life; here one proposal is spread, which still must union correctly
    b["proposals"][0]["proposal_id"] = "P6"
    r = V.validate_response(RESP, [a, b])
    assert not r.valid  # P6 block expected but not answered
    assert any("P6" in e for e in r.errors)
    assert V.validate_response(RESP, [dc(INST)]).valid


def test_incomplete_parts_are_an_instrument_error():
    a = dc(INST)
    a["part"] = {"index": 1, "count": 2}
    r = V.validate_response(RESP, [a])
    assert not r.valid and any("part" in e.lower() or "частин" in e for e in r.errors)


# ------------------------------------------------------------------ warnings must not change validity (§8.4)

def test_float_rating_and_empty_comment_are_warnings_only():
    x = dc(RESP)
    x["ratings"][0]["rating"] = 4.0
    x["ratings"][1]["comment"] = None
    r = V.validate_response(x, [INST])
    assert r.valid
    assert any("4.0" in w or "float" in w.lower() for w in r.warnings)


def test_bom_is_a_warning_only(tmp_path):
    f = tmp_path / "P03.json"
    text = json.dumps(RESP, ensure_ascii=False)
    f.write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
    obj, warns = V.load_json(f)
    assert obj["panelist_id"] == "P03" and any("BOM" in w for w in warns)


def test_duplicate_json_keys_make_the_file_invalid_with_a_reason(tmp_path):
    """D23 (3): an answer with duplicate keys is ambiguous, so the response is invalid (retry per 10.8)."""
    f = tmp_path / "P03.json"
    f.write_text('{"a": 1, "b": {"c": 1, "c": 2}}', encoding="utf-8")
    with pytest.raises(ValueError) as e:
        V.load_json(f)
    assert "повторюваний ключ JSON: c" in str(e.value)


def test_non_integral_rating_is_invalid():
    x = dc(RESP)
    x["ratings"][0]["rating"] = 4.5
    assert not V.validate_response(x, [INST]).valid


def test_invalid_json_raises_value_error(tmp_path):
    f = tmp_path / "x.json"
    f.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError):
        V.load_json(f)
    f.write_bytes(b"\xff\xfe\x00")
    with pytest.raises(ValueError):
        V.load_json(f)
    f.write_text('{"a": NaN}', encoding="utf-8")
    with pytest.raises(ValueError):
        V.load_json(f)


def test_normalize_response_drops_empty_comments():
    x = dc(RESP)
    x["ratings"][0]["comment"] = ""
    x["ratings"][1]["comment"] = None
    n = V.normalize_response(x)
    assert "comment" not in n["ratings"][0] and "comment" not in n["ratings"][1]
    assert x["ratings"][0]["comment"] == ""        # input untouched


# ------------------------------------------------------------------ first valid attempt counts

def write(dirpath, name, obj):
    dirpath.mkdir(parents=True, exist_ok=True)
    (dirpath / name).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")


@pytest.fixture
def round_dir(tmp_path):
    rd = tmp_path / "R2"
    write(rd / "instruments", "P03.json", INST)
    return rd


def test_first_valid_attempt_counts(round_dir):
    bad = dc(RESP)
    bad["ratings"][0]["rating"] = 9
    write(round_dir / "responses", "P03.json", bad)
    write(round_dir / "responses", "P03.try2.json", RESP)
    write(round_dir / "responses", "P03.try3.json", RESP)
    sel = V.select_valid_attempts(round_dir, ["P03"])
    assert sel["P03"]["status"] == "valid"
    assert sel["P03"]["attempt"] == 2
    assert sel["P03"]["file"].endswith("P03.try2.json")
    assert [a["status"] for a in sel["P03"]["attempts"]] == ["schema_invalid", "valid", "valid"]


def test_first_attempt_wins_when_valid(round_dir):
    write(round_dir / "responses", "P03.json", RESP)
    other = dc(RESP)
    other["ratings"][0]["rating"] = 1
    write(round_dir / "responses", "P03.try2.json", other)
    sel = V.select_valid_attempts(round_dir, ["P03"])
    assert sel["P03"]["attempt"] == 1
    assert sel["P03"]["response"]["ratings"][0]["rating"] == 4


def test_missing_and_unparsable_responses(round_dir):
    sel = V.select_valid_attempts(round_dir, ["P03"])
    assert sel["P03"]["status"] == "missing"
    (round_dir / "responses").mkdir()
    (round_dir / "responses" / "P03.json").write_text("{oops", encoding="utf-8")
    sel = V.select_valid_attempts(round_dir, ["P03"])
    assert sel["P03"]["status"] == "schema_invalid"
    assert sel["P03"]["attempts"][0]["errors"]


def test_duplicate_key_attempt_is_schema_invalid_and_next_attempt_counts(round_dir):
    resp_dir = round_dir / "responses"
    resp_dir.mkdir(parents=True)
    text = json.dumps(RESP, ensure_ascii=False)
    dup = text.replace('"schema_version"', '"panelist_id": "P03", "schema_version"', 1)
    (resp_dir / "P03.json").write_text(dup, encoding="utf-8")
    write(resp_dir, "P03.try2.json", RESP)
    sel = V.select_valid_attempts(round_dir, ["P03"])
    first = sel["P03"]["attempts"][0]
    assert first["status"] == "schema_invalid"
    assert any("повторюваний ключ JSON: panelist_id" in e for e in first["errors"])
    assert sel["P03"]["status"] == "valid" and sel["P03"]["attempt"] == 2


def test_audit_failed_attempts_are_skipped(round_dir):
    write(round_dir / "responses", "P03.json", RESP)
    write(round_dir / "responses", "P03.try2.json", RESP)
    sel = V.select_valid_attempts(round_dir, ["P03"], audit_failed={"P03.json"})
    assert sel["P03"]["attempt"] == 2
    assert sel["P03"]["attempts"][0]["status"] == "audit_failed"


def test_instrument_parts_are_found(tmp_path):
    rd = tmp_path / "R2"
    a, b = dc(INST), dc(INST)
    a["part"], b["part"] = {"index": 1, "count": 2}, {"index": 2, "count": 2}
    a["proposals"][0]["items"] = INST["proposals"][0]["items"]
    b["proposals"] = []  # invalid part (minItems) -> instrument error reported, not a crash
    write(rd / "instruments", "P03.part1.json", a)
    write(rd / "instruments", "P03.part2.json", b)
    write(rd / "responses", "P03.json", RESP)
    sel = V.select_valid_attempts(rd, ["P03"])
    assert sel["P03"]["status"] in ("schema_invalid", "missing")


def test_cli_reports_and_exit_code(round_dir, tmp_path, capsys):
    write(round_dir / "responses", "P03.json", RESP)
    out = tmp_path / "report.json"
    code = V.main(["--round-dir", str(round_dir), "--panelists", "P03", "--out", str(out)])
    assert code == 0
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert rep["P03"]["status"] == "valid"
    bad = dc(RESP)
    bad["ratings"][0]["rating"] = 9
    write(round_dir / "responses", "P03.json", bad)
    assert V.main(["--round-dir", str(round_dir), "--panelists", "P03"]) == 1
