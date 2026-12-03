"""Tests for scripts/delphi/lint_packet.py and scripts/delphi/build_packet.py (protocol 4.1-4.7, 5.4-5.6, 6.3, 10.2)
and for the frozen A1 deliverables in materials/delphi/ (item bank, sentinel key, packets, P8 scenarios).

Part 1 uses small synthetic fixtures written in the test; part 2 checks the real deliverables."""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import lint_packet as L  # noqa: E402
import build_packet as B  # noqa: E402

# ----------------------------------------------------------------------------------------------- fixtures

GOOD_PROPOSAL = """# P3. Модель пояснень
Статус: проєктне рішення (специфікація, ще не реалізовано)

## 1. Що пропонується
- [P3-§1.1] Пояснення рішення система формує із запису того самого обчислення, яким ухвалено рішення.
- [P3-§1.2] Відповідь тьютора супроводжує напис «Згенеровано ШІ, може бути неточним».

## 2. Яку проблему це розв’язує
Учень і вчитель бачать, на чому ґрунтується рішення системи, і можуть перевірити його.

## 3. Розглянуті альтернативи
- Пояснення після рішення окремою моделлю: гнучкіше, але може не відповідати фактичному обчисленню.

## 4. Можливі переваги
- Пояснення відповідає даним рішення.
- Учитель може відтворити розрахунок.
- Напис показує походження тексту.

## 5. Можливі недоліки та ризики
- Модель може помилятися, а пояснення це повторить.
- Учень може не читати напис.
- Текст для учня спрощує розрахунок.
"""

GOOD_ITEM = {"item_id": "P3.1", "text": "Пояснення кожного детермінованого рішення система формує із запису того самого обчислення.",
             "origin": "initial", "packet_refs": ["P3-§1.1"], "images": [], "change_note": None,
             "claims": ["C1"], "spec_ids": ["RQ-02"], "parent_id": None}


def bank_with(items, pid="P3", extra_props=()):
    return {"bank_version": "TEST", "master_seed": "TESTSEED",
            "proposals": [{"proposal_id": pid, "title": "Модель пояснень", "packet_file": f"{pid}.md", "track": "A",
                           "items": items}, *extra_props]}


def codes(findings, level=None):
    return sorted({f.code for f in findings if level is None or f.level == level})


# ----------------------------------------------------------------------------------------------- word counting

def test_count_words_basic_and_apostrophe():
    assert L.count_words("Учень розв’язав 3 завдання.") == 4


def test_count_words_strips_anchors_and_markup():
    assert L.count_words("- [P3-§1.1] **Пояснення** рішення") == 2


def test_count_words_ignores_punctuation_only_tokens():
    assert L.count_words("Так – ні; «так»!") == 3


def test_proposal_words_exclude_one_table():
    table = "\n| Параметр | Значення |\n|---|---|\n| поріг | 0,95 |\n| спроби | 3 |\n"
    text = GOOD_PROPOSAL + table
    assert L.proposal_word_count(text) == L.proposal_word_count(GOOD_PROPOSAL)


def test_second_table_or_formula_is_an_error():
    table = "\n| А | Б |\n|---|---|\n| 1 | 2 |\n"
    text = GOOD_PROPOSAL + table + "\nТекст між таблицями.\n" + table
    assert "one-table" in codes(L.lint_proposal("P3.md", text))
    text2 = GOOD_PROPOSAL + table + "\n```\nm = p + (1 - p) T\n```\n"
    assert "one-table" in codes(L.lint_proposal("P3.md", text2))


def test_table_row_limit():
    rows = "".join(f"| р{i} | {i} |\n" for i in range(16))
    text = GOOD_PROPOSAL + "\n| А | Б |\n|---|---|\n" + rows
    assert "table-rows" in codes(L.lint_proposal("P3.md", text))


# ----------------------------------------------------------------------------------------------- proposal structure

def test_good_proposal_has_no_errors():
    assert codes(L.lint_proposal("P3.md", GOOD_PROPOSAL), "error") == []


def test_missing_heading_is_error():
    text = GOOD_PROPOSAL.replace("## 3. Розглянуті альтернативи", "## 3. Інше")
    assert "headings" in codes(L.lint_proposal("P3.md", text))


def test_title_must_match_file():
    text = GOOD_PROPOSAL.replace("# P3. Модель пояснень", "# P4. Модель пояснень")
    assert "headings" in codes(L.lint_proposal("P3.md", text))


def test_status_line_required():
    text = GOOD_PROPOSAL.replace("Статус: проєктне рішення (специфікація, ще не реалізовано)\n", "")
    assert "status" in codes(L.lint_proposal("P3.md", text))


def test_anchors_parsed_and_must_be_sequential_and_unique():
    assert L.proposal_anchors(GOOD_PROPOSAL) == ["P3-§1.1", "P3-§1.2"]
    bad = GOOD_PROPOSAL.replace("[P3-§1.2]", "[P3-§1.1]")
    assert "anchors" in codes(L.lint_proposal("P3.md", bad))
    bad2 = GOOD_PROPOSAL.replace("[P3-§1.2]", "[P3-§1.3]")
    assert "anchors" in codes(L.lint_proposal("P3.md", bad2))
    bad3 = GOOD_PROPOSAL.replace("[P3-§1.2]", "[P4-§1.2]")
    assert "anchors" in codes(L.lint_proposal("P3.md", bad3))


def test_n2_needs_three_bullets_each():
    text = GOOD_PROPOSAL.replace("- Текст для учня спрощує розрахунок.\n", "")
    assert "n2-bullets" in codes(L.lint_proposal("P3.md", text))


def test_n2_ratio_of_pros_and_cons():
    long_cons = "- " + " ".join(["ризик"] * 60) + "\n"
    text = GOOD_PROPOSAL + long_cons
    assert "n2-ratio" in codes(L.lint_proposal("P3.md", text))


def test_n3_needs_an_alternative():
    text = GOOD_PROPOSAL.replace("- Пояснення після рішення окремою моделлю: гнучкіше, але може не відповідати фактичному обчисленню.\n", "")
    assert "n3" in codes(L.lint_proposal("P3.md", text))


def test_proposal_word_cap():
    text = GOOD_PROPOSAL.replace("## 2. Яку проблему це розв’язує\n", "## 2. Яку проблему це розв’язує\n" + "слово " * 1001 + "\n")
    assert "words" in codes(L.lint_proposal("P3.md", text))


def test_blockquote_needs_illustrative_caption():
    text = GOOD_PROPOSAL + "\n> «Майже вдається»\n"
    assert "caption" in codes(L.lint_proposal("P3.md", text))
    ok = GOOD_PROPOSAL + "\n> «Майже вдається»\n\nІлюстративний приклад зі специфікації, а не результат роботи системи.\n"
    assert "caption" not in codes(L.lint_proposal("P3.md", ok))


# ----------------------------------------------------------------------------------------------- language rules

@pytest.mark.parametrize("word", ["інноваційний", "ефективно", "оптимальне", "сучасний", "легко", "значно", "Надійний"])
def test_n1_stems_flagged(word):
    assert "n1" in codes(L.lint_text("f.md", f"Рішення {word} працює."))


def test_n1_does_not_flag_odnoznachno():
    assert "n1" not in codes(L.lint_text("f.md", "Відповідь однозначно визначена."))


@pytest.mark.parametrize("text,code", [
    ("Система сентинел перевіряє.", "forbidden"),
    ("Це дельфійська процедура.", "forbidden"),
    ("Досягнуто консенсусу.", "forbidden"),
    ("Гіпотеза дослідження.", "forbidden"),
    ("Тема магістерської роботи.", "forbidden"),
    ("Див. CLAUDE.md.", "forbidden"),
    ("Файл Project/app.py.", "forbidden"),
    ("Див. docs/specs.", "forbidden"),
    ("Модуль explain.py.", "forbidden"),
    ("[cand: Smith 2020]", "forbidden"),
    ("Рішення D18 ухвалено.", "bookkeeping"),
    ("Пакет WP7b.", "bookkeeping"),
    ("Припущення A-BKT-1.", "bookkeeping"),
    ("Вимога AIP-11.", "bookkeeping"),
    ("Рішення M-4.", "bookkeeping"),
    ("Твердження C7.", "bookkeeping"),
    ("Розділ SDD-3.", "bookkeeping"),
    ("Код S-B.", "bookkeeping"),
])
def test_forbidden_terms_and_bookkeeping_ids(text, code):
    assert code in codes(L.lint_text("f.md", text))


def test_legitimate_ids_not_flagged():
    text = "Критерії K1–K7, пояснення E0–E5, правила R-1 і R-T, вимоги RQ-01–RQ-13, ознаки F1–F4."
    assert codes(L.lint_text("f.md", text)) == []


@pytest.mark.parametrize("text,code", [
    ('Напис "Згенеровано ШІ".', "quotes"),
    ("Учень розв'язав завдання.", "apostrophe"),
    ("Поріг 0.95 для теми.", "decimal"),
    ("Учень - учитель.", "dash"),
    ("Учень — учитель.", "dash"),
])
def test_typography(text, code):
    assert code in codes(L.lint_text("f.md", text))


def test_typography_allows_quoted_em_dash_codes_and_sections():
    text = "Текст «ще одне завдання — і тему опановано», результат «9 ІФО 2.2.2-2», розділ [P3-§1.2], `x = 0.5`."
    assert codes(L.lint_text("f.md", text)) == []


# ----------------------------------------------------------------------------------------------- instructions / context

def test_instructions_cap_and_required_phrases():
    findings = L.lint_instructions("00-instructions.md", "Коротка інструкція.")
    assert "required-phrase" in codes(findings)
    long = " ".join(["слово"] * 801)
    assert "words" in codes(L.lint_instructions("00-instructions.md", long))


def test_context_glossary_cap():
    terms = "".join(f"- **термін{i}** – значення.\n" for i in range(26))
    text = "# Контекст\nОпис системи.\n\n## Глосарій\n" + terms
    assert "glossary" in codes(L.lint_context("01-context.md", text))
    ok = "# Контекст\nОпис системи.\n\n## Глосарій\n" + "".join(f"- **термін{i}** – значення.\n" for i in range(5))
    assert "glossary" not in codes(L.lint_context("01-context.md", ok))


def test_file_size_limits():
    text = "рядок\n" * 1501
    assert "size" in codes(L.lint_text("f.md", text, check_size=True))


# ----------------------------------------------------------------------------------------------- items

def test_good_item_passes():
    findings = L.lint_items(bank_with([GOOD_ITEM]), {"P3": ["P3-§1.1", "P3-§1.2"]})
    assert codes(findings, "error") == []


@pytest.mark.parametrize("text,code", [
    ("Система формує пояснення, щоб учень зрозумів рішення.", "item-justification"),
    ("Система формує пояснення, оскільки учень має право знати.", "item-justification"),
    ("Система не показує і не зберігає оцінки учня.", "item-negation"),
    ("Система ефективно формує пояснення рішення.", "n1"),
    (" ".join(["слово"] * 31), "item-length"),
    ('Система показує напис "ШІ" учневі.', "quotes"),
])
def test_item_rules(text, code):
    it = dict(GOOD_ITEM, text=text)
    assert code in codes(L.lint_items(bank_with([it]), {"P3": ["P3-§1.1"]}))


def test_item_needs_resolving_anchor():
    it = dict(GOOD_ITEM, packet_refs=[])
    assert "item-anchor" in codes(L.lint_items(bank_with([it]), {"P3": ["P3-§1.1"]}))
    it2 = dict(GOOD_ITEM, packet_refs=["P3-§1.9"])
    assert "item-anchor" in codes(L.lint_items(bank_with([it2]), {"P3": ["P3-§1.1"]}))
    it3 = dict(GOOD_ITEM, packet_refs=["P4-§1.1"])
    assert "item-anchor" in codes(L.lint_items(bank_with([it3]), {"P3": ["P3-§1.1"], "P4": ["P4-§1.1"]}))


def test_items_must_not_carry_sentinel_keys():
    it = dict(GOOD_ITEM, sentinel=True, flaw_kind="S-C")
    assert "sentinel-marker" in codes(L.lint_items(bank_with([it]), {"P3": ["P3-§1.1"]}))


def test_uncited_anchor_is_a_warning():
    findings = L.lint_items(bank_with([GOOD_ITEM]), {"P3": ["P3-§1.1", "P3-§1.2"]})
    assert "uncited-anchor" in codes(findings, "warning")


def test_sentinel_indistinguishability():
    items = [dict(GOOD_ITEM, item_id=f"P3.{i}", text="Система формує пояснення кожного рішення з даних запису обчислення.")
             for i in range(1, 5)]
    bank = bank_with(items)
    key = {"sentinels": [{"item_id": "P3.2", "flaw_kind": "S-C"}]}
    assert codes(L.check_sentinels(bank, key), "error") == []
    # last ID of the block, or empty refs, or an outlier length is distinguishable
    assert "sentinel-position" in codes(L.check_sentinels(bank, {"sentinels": [{"item_id": "P3.4", "flaw_kind": "S-C"}]}))
    b2 = copy.deepcopy(bank)
    b2["proposals"][0]["items"][1]["packet_refs"] = []
    assert "sentinel-anchor" in codes(L.check_sentinels(b2, key))
    b3 = copy.deepcopy(bank)
    b3["proposals"][0]["items"][1]["text"] = "Система формує пояснення."
    assert "sentinel-length" in codes(L.check_sentinels(b3, key))
    b4 = copy.deepcopy(bank)
    b4["proposals"][0]["items"][1]["claims"] = []
    assert "sentinel-internal" in codes(L.check_sentinels(b4, key))


# ----------------------------------------------------------------------------------------------- build_packet

def make_src(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    (src / "00-instructions.md").write_bytes("# Інструкція\nТекст.\n".encode())
    (src / "01-context.md").write_bytes("# Контекст\nТекст.\n".encode())
    (src / "P3.md").write_bytes(GOOD_PROPOSAL.encode())
    (src / "pilot-appendix.md").write_bytes("## Пробний раунд\nДодаток.\n".encode())
    s0 = src / "S0"
    s0.mkdir()
    (s0 / "01-context.md").write_bytes("# Розклад\nТекст.\n".encode())
    (s0 / "X1.md").write_bytes("# X1. Розклад\nТекст.\n".encode())
    (s0 / "appendix.md").write_bytes("## 6. Технічна перевірка\nДодаток S0.\n".encode())
    return src


def test_build_r1_copies_track_files_and_hashes(tmp_path):
    src = make_src(tmp_path)
    out = tmp_path / "R1" / "packet"
    res = B.build(src, bank_with([GOOD_ITEM]), "R1", out)
    assert sorted(p.name for p in out.iterdir()) == ["00-instructions.md", "01-context.md", "P3.md"]
    assert (out / "P3.md").read_bytes() == GOOD_PROPOSAL.encode()
    assert len(res["packet_sha256"]) == 64 and set(res["files"]) == {"00-instructions.md", "01-context.md", "P3.md"}
    assert not (out / "pilot-appendix.md").exists()


def test_build_r0_appends_pilot_appendix_only(tmp_path):
    src = make_src(tmp_path)
    B.build(src, bank_with([GOOD_ITEM]), "R1", tmp_path / "R1" / "packet")
    B.build(src, bank_with([GOOD_ITEM]), "R0", tmp_path / "R0" / "packet")
    r1 = (tmp_path / "R1" / "packet" / "00-instructions.md").read_bytes()
    r0 = (tmp_path / "R0" / "packet" / "00-instructions.md").read_bytes()
    assert r0.startswith(r1) and r0 != r1 and "Пробний раунд".encode() in r0
    assert (tmp_path / "R0" / "packet" / "P3.md").read_bytes() == (tmp_path / "R1" / "packet" / "P3.md").read_bytes()


def test_build_s0_appends_s0_appendix_to_real_instructions_and_uses_dummy_context(tmp_path):
    """A1 §9 (review finding S1): S0 00-instructions.md = the R1 file + "\n" + S0/appendix.md, as R0 does."""
    src = make_src(tmp_path)
    out = tmp_path / "S0" / "packet"
    B.build(src, {"master_seed": "X", "proposals": [{"proposal_id": "X1", "title": "Розклад", "packet_file": "X1.md",
                                                       "track": "S", "items": []}]}, "S0", out)
    assert sorted(p.name for p in out.iterdir()) == ["00-instructions.md", "01-context.md", "X1.md"]
    assert (out / "00-instructions.md").read_bytes() == ((src / "00-instructions.md").read_bytes() + b"\n"
                                                         + (src / "S0" / "appendix.md").read_bytes())
    assert "Розклад".encode() in (out / "01-context.md").read_bytes()
    assert not (out / "appendix.md").exists()


def test_build_fails_on_missing_file_or_unresolved_anchor(tmp_path):
    src = make_src(tmp_path)
    bad = bank_with([dict(GOOD_ITEM, packet_refs=["P3-§1.7"])])
    with pytest.raises(ValueError):
        B.build(src, bad, "R1", tmp_path / "o1")
    with pytest.raises(ValueError):
        B.build(src, bank_with([GOOD_ITEM], pid="P4"), "R1", tmp_path / "o2")


def test_build_refuses_to_overwrite_different_file(tmp_path):
    src = make_src(tmp_path)
    out = tmp_path / "R1" / "packet"
    B.build(src, bank_with([GOOD_ITEM]), "R1", out)
    B.build(src, bank_with([GOOD_ITEM]), "R1", out)          # identical: fine
    (src / "P3.md").write_bytes(GOOD_PROPOSAL.replace("Учень і вчитель", "Учень").encode())
    with pytest.raises(FileExistsError):
        B.build(src, bank_with([GOOD_ITEM]), "R1", out)


def test_build_writes_lf_utf8_without_bom(tmp_path):
    src = make_src(tmp_path)
    (src / "01-context.md").write_bytes("﻿# Контекст\r\nТекст.\r\n".encode())
    out = tmp_path / "R1" / "packet"
    B.build(src, bank_with([GOOD_ITEM]), "R1", out)
    data = (out / "01-context.md").read_bytes()
    assert not data.startswith(b"\xef\xbb\xbf") and b"\r\n" not in data


# ----------------------------------------------------------------------------------------------- --diff

CSV_HEAD = "change_id,item,trigger_comment_ids,change,rationale,affected,commit\n"


def two_packets(tmp_path, new_text):
    a, b = tmp_path / "R1", tmp_path / "R2"
    for d in (a, b):
        d.mkdir()
        (d / "00-instructions.md").write_bytes("# Інструкція\nТекст.\n".encode())
    (a / "P3.md").write_bytes(GOOD_PROPOSAL.encode())
    (b / "P3.md").write_bytes(new_text.encode())
    return a, b


def test_diff_maps_hunk_by_anchor(tmp_path):
    new = GOOD_PROPOSAL.replace("яким ухвалено рішення.", "яким ухвалено це рішення. [змінено після раунду 1]")
    a, b = two_packets(tmp_path, new)
    (b / "changes.md").write_bytes("# Зміни\n- CH-R1-01: P3-§1.1.\n".encode())
    csv = tmp_path / "rev.csv"
    csv.write_bytes((CSV_HEAD + "CH-R1-01,P3.1 -> P3.1v2,C-R1-P3.1-01,[wording] уточнено,причина,P3-§1.1,abc\n").encode())
    res = B.diff_packets(a, b, csv)
    assert res["unmapped"] == [] and res["mapped"][0]["change_ids"] == ["CH-R1-01"]


def test_diff_maps_hunk_via_item_refs(tmp_path):
    new = GOOD_PROPOSAL.replace("яким ухвалено рішення.", "яким ухвалено це рішення.")
    a, b = two_packets(tmp_path, new)
    (b / "changes.md").write_bytes("# Зміни\n- CH-R1-01\n".encode())
    csv = tmp_path / "rev.csv"
    csv.write_bytes((CSV_HEAD + "CH-R1-01,P3.1 -> P3.1v2,,[implementation] уточнено,причина,docs/specs/xai-design.md#E1,abc\n").encode())
    res = B.diff_packets(a, b, csv, bank=bank_with([GOOD_ITEM]))
    assert res["unmapped"] == []


def test_diff_unmapped_hunk_fails(tmp_path):
    new = GOOD_PROPOSAL.replace("Учень може не читати напис.", "Учень може пропустити напис.")
    a, b = two_packets(tmp_path, new)
    (b / "changes.md").write_bytes("# Зміни\n".encode())
    csv = tmp_path / "rev.csv"
    csv.write_bytes((CSV_HEAD + "CH-R1-01,P3.1,,[wording] інше,причина,P3-§1.1,abc\n").encode())
    res = B.diff_packets(a, b, csv)
    assert len(res["unmapped"]) == 1 and res["unmapped"][0]["section"] == "P3-§5"
    assert B.main(["diff", str(a), str(b), "--revisions", str(csv)]) == 1


def test_diff_marker_only_change_is_exempt_and_changes_md_must_list_ids(tmp_path):
    new = GOOD_PROPOSAL.replace("Учень може не читати напис.", "Учень може не читати напис. [змінено після раунду 1]")
    a, b = two_packets(tmp_path, new)
    csv = tmp_path / "rev.csv"
    csv.write_bytes((CSV_HEAD + "CH-R1-01,P3.1,,[wording] інше,причина,P3-§1.1,abc\n").encode())
    (b / "changes.md").write_bytes("# Зміни\n".encode())
    res = B.diff_packets(a, b, csv)
    assert res["unmapped"] == []
    assert res["changes_md_missing"] == ["CH-R1-01"]


# ----------------------------------------------------------------------------------------------- key merge / A1 table

def test_merge_key_sets_flags_without_touching_public_fields():
    bank = bank_with([GOOD_ITEM, dict(GOOD_ITEM, item_id="P3.2")])
    merged = B.merge_key(bank, {"sentinels": [{"item_id": "P3.2", "flaw_kind": "S-C"}]})
    flags = {it["item_id"]: it["sentinel"] for it in merged["proposals"][0]["items"]}
    assert flags == {"P3.1": False, "P3.2": True}
    assert merged["proposals"][0]["items"][1]["flaw_kind"] == "S-C"
    assert "sentinel" not in bank["proposals"][0]["items"][0]          # input untouched
    with pytest.raises(ValueError):
        B.merge_key(bank, {"sentinels": [{"item_id": "P9.9", "flaw_kind": "S-C"}]})


def test_a1_table_lists_every_item_with_text_hash():
    table = B.a1_table(bank_with([GOOD_ITEM]))
    assert "P3.1" in table and B.text_sha256(GOOD_ITEM["text"])[:16] in table
    assert "sentinel" not in table.lower()


# =============================================================================================== part 2: deliverables

import csv as _csv  # noqa: E402
import re as _re  # noqa: E402

import build_instrument as BI  # noqa: E402
import panelist_guard as G  # noqa: E402
import validate as V  # noqa: E402

DEL = ROOT / "materials" / "delphi"
BANK_FILE = DEL / "bank" / "items.json"
KEY_FILE = DEL / "bank" / "sentinels.private.json"
S0_BANK_FILE = DEL / "bank" / "items-S0.json"
SCEN_FILE = DEL / "bank" / "p8-scenarios.json"
MAP_FILE = DEL / "bank" / "packet-map.csv"
SRC = DEL / "packet-src" / "R1"
RANGES = {"P1": (4, 6), "P2": (4, 6), "P3": (5, 7), "P4": (4, 6), "P5": (5, 7), "P6": (5, 7), "P7": (4, 6), "P8": (5, 7)}
HOSTS = {"P3": "S-C", "P5": "S-B", "P7": "S-A"}

needs_deliverables = pytest.mark.skipif(not BANK_FILE.exists(), reason="A1 deliverables not present")


def _j(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def bank():
    return _j(BANK_FILE)


@pytest.fixture(scope="module")
def key():
    return _j(KEY_FILE)


def _substantive(bank, key):
    sids = {s["item_id"] for s in key["sentinels"]}
    return {p["proposal_id"]: [it for it in p["items"] if it["item_id"] not in sids] for p in bank["proposals"]}


@needs_deliverables
def test_bank_is_valid_and_builds_every_first_round_instrument_without_warnings(bank):
    assert BI.check_bank(bank) == []
    for rnd, pids in (("R1", BI.dcommon.PANELISTS), ("R0", BI.dcommon.PILOTS)):
        for pid in pids:
            r = BI.build_instrument(bank, rnd, pid)
            assert r["warnings"] == [], (rnd, pid, r["warnings"])
            assert {p["proposal_id"] for p in r["instrument"]["proposals"]} == {f"P{k}" for k in range(1, 8)}
    s0 = BI.build_instrument(_j(S0_BANK_FILE), "S0", "P03")
    assert s0["item_order"] == ["X1.1"] and s0["warnings"] == []


@needs_deliverables
def test_public_bank_carries_no_sentinel_key():
    text = BANK_FILE.read_text(encoding="utf-8")
    assert '"sentinel"' not in text and '"flaw_kind"' not in text
    assert not any(code in text for code in ("S-A", "S-B", "S-C"))


@needs_deliverables
def test_merged_bank_has_exactly_three_sentinels_one_per_host(bank, key):
    merged = B.merge_key(bank, key)
    # the same rule as analyze.py's bank loader: bool(it.get("sentinel"))
    sent = {it["item_id"]: (p["proposal_id"], it.get("flaw_kind")) for p in merged["proposals"] for it in p["items"]
            if bool(it.get("sentinel"))}
    assert len(sent) == 3
    assert sorted(sent.values()) == sorted(HOSTS.items())


@needs_deliverables
def test_key_cannot_change_any_instrument(bank, key):
    merged = B.merge_key(bank, key)
    for pid in BI.dcommon.PANELISTS:
        a = BI.dcommon.dump_json(BI.build_instrument(bank, "R1", pid)["instrument"])
        b = BI.dcommon.dump_json(BI.build_instrument(merged, "R1", pid)["instrument"])
        assert a == b, pid


@needs_deliverables
def test_counts_within_protocol_ranges(bank, key):
    sub = _substantive(bank, key)
    for pid, (lo, hi) in RANGES.items():
        assert lo <= len(sub[pid]) <= hi, (pid, len(sub[pid]))
    assert 40 <= sum(len(v) for v in sub.values()) <= 48
    assert len(key["sentinels"]) == 3


@needs_deliverables
def test_every_claim_c1_c10_has_a_substantive_item_and_every_item_maps_to_a_spec(bank, key):
    sub = _substantive(bank, key)
    covered = {c for items in sub.values() for it in items for c in it["claims"]}
    assert {f"C{i}" for i in range(1, 11)} <= covered
    for p in bank["proposals"]:
        for it in p["items"]:
            assert it["spec_ids"], it["item_id"]


@needs_deliverables
def test_r1_packet_lints_clean_with_bank_and_key(bank, key):
    findings, total = L.lint_packet_dir(DEL / "R1" / "packet", bank, "A", key=key)
    assert [f for f in findings if f.level == "error"] == []
    assert total <= L.CAP_TRACK_A


@needs_deliverables
def test_s0_packet_lints_clean_with_s0_bank():
    """The smoke item X1.1 cites X1-§1.1, which lives in X1.md (not a P<k>.md file)."""
    findings, _ = L.lint_packet_dir(DEL / "S0" / "packet", _j(S0_BANK_FILE), "S")
    assert [f for f in findings if f.level == "error"] == []


@needs_deliverables
def test_p8_items_cite_frozen_scenarios_and_screens(bank):
    scen = _j(SCEN_FILE)
    ids = [s["id"] for s in scen["scenarios"]]
    assert len(ids) == 11 and len(set(ids)) == 11 and "SC04" not in ids
    assert [s["id"] for s in scen["screens"]] == [f"S{i}" for i in range(1, 7)]
    p8 = next(p for p in bank["proposals"] if p["proposal_id"] == "P8")
    assert L.lint_items({"proposals": [p8]}, {"P8": L.scenario_anchors(scen)}) == []   # all cited, none dangling
    images = {s["image"] for s in scen["screens"]}
    by_anchor = {s["anchor"]: s for s in scen["scenarios"] + scen["screens"]}
    for it in p8["items"]:
        assert set(it["images"]) <= images
        for ref in it["packet_refs"]:
            assert it["item_id"] in by_anchor[ref]["p8_items"], (it["item_id"], ref)


# Rounds whose batch has already run (S0 smoke test, R0 pilot) keep the packet they were run with. It is pinned by
# <round>/packet-hashes.json (and, for R0, by the manifest round header), not rebuilt from the current sources:
# the sources change with the pilot fixes that amendment A1 lists before and after (protocol §9.2).
RUN_ROUNDS = ("S0", "R0", "R1", "R1-RT", "R2", "R3")
APPENDIX_HEADING = "\n## 6. ".encode("utf-8")
RETEST_PANELISTS = ("P01", "P06", "P08", "P11")   # protocol §10.7: one panelist per model arm


@needs_deliverables
def test_r1_rt_inputs_are_byte_copies_of_r1():
    """R1-RT re-runs the frozen R1 inputs unchanged (§10.7): packet, the four instruments and seeds.json."""
    r1, rt = DEL / "R1", DEL / "R1-RT"
    names = sorted(p.name for p in (r1 / "packet").glob("*.md"))
    assert names == sorted(p.name for p in (rt / "packet").glob("*.md"))
    for n in names:
        assert (rt / "packet" / n).read_bytes() == (r1 / "packet" / n).read_bytes(), n
    for pid in RETEST_PANELISTS:
        assert (rt / "instruments" / f"{pid}.json").read_bytes() == (r1 / "instruments" / f"{pid}.json").read_bytes()
    assert (rt / "seeds.json").read_bytes() == (r1 / "seeds.json").read_bytes()
    assert _j(rt / "packet-hashes.json")["packet_sha256"] == _j(r1 / "packet-hashes.json")["packet_sha256"]


@needs_deliverables
def test_packet_sources_and_built_packets_are_in_sync(bank, tmp_path):
    out = tmp_path / "R1"
    B.build(SRC, bank, "R1", out)
    built = DEL / "R1" / "packet"
    for f in out.rglob("*"):
        if f.is_file():
            assert (built / f.relative_to(out)).read_bytes() == f.read_bytes(), f.name


@needs_deliverables
@pytest.mark.parametrize("rnd", RUN_ROUNDS)
def test_packets_of_run_rounds_match_their_recorded_hashes(rnd):
    import record_round as RR
    rec = _j(DEL / rnd / "packet-hashes.json")
    files, digest = RR.hash_packet(DEL / rnd / "packet")
    assert files == rec["files"]
    assert digest == rec["packet_sha256"]


@needs_deliverables
def test_instructions_of_s0_and_r0_are_one_r1_text_plus_their_appendix_only():
    s0 = (DEL / "S0" / "packet" / "00-instructions.md").read_bytes()
    r0 = (DEL / "R0" / "packet" / "00-instructions.md").read_bytes()
    assert s0.count(APPENDIX_HEADING) == 1 and r0.count(APPENDIX_HEADING) == 1
    s0_base, s0_app = s0.split(APPENDIX_HEADING)
    r0_base, r0_app = r0.split(APPENDIX_HEADING)
    assert s0_base == r0_base
    assert (b"## 6. " + s0_app) == (SRC / "S0" / "appendix.md").read_bytes()
    assert r0_app.startswith("Додаткове поле пробного раунду".encode("utf-8"))
    r1 = (DEL / "R1" / "packet" / "00-instructions.md").read_bytes()
    assert APPENDIX_HEADING not in r1


@needs_deliverables
def test_s0_appendix_sample_is_a_complete_valid_s0_response():
    text = (SRC / "S0" / "appendix.md").read_text(encoding="utf-8")
    assert "smoke_report" in text and "Інших полів не додавайте" in text
    sample = json.loads(_fenced_json(text)[0])
    assert sample["round"] == "S0" and "smoke_report" in sample
    inst = BI.build_instrument(_j(S0_BANK_FILE), "S0", sample["panelist_id"])["instrument"]
    assert sample["instrument_id"] == inst["instrument_id"]
    res = V.validate_response(sample, [inst])
    assert res.errors == [] and res.warnings == []


@needs_deliverables
def test_instruction_sample_uses_ids_of_no_instrument(bank):
    """Review finding B1: the sample must not rate real items (anchoring)."""
    text = (SRC / "00-instructions.md").read_text(encoding="utf-8")
    sample = json.loads(_fenced_json(text)[0])
    real = {it["item_id"] for p in bank["proposals"] for it in p["items"]}
    ids = {r["item_id"] for r in sample["ratings"]}
    assert ids and not ids & real
    assert all(_re.fullmatch(r"P[1-8]\.N?[1-9][0-9]?(v[2-9])?", i) for i in ids)
    assert "довільні" in text


def _fenced_json(text):
    return [m.group(1) for m in _re.finditer(r"```json\n(.*?)```", text, _re.S)]


def _response_from_sample(sample, instrument):
    rating, prop = sample["ratings"][0], sample["proposals"][0]
    return {
        "schema_version": sample["schema_version"], "instrument_id": instrument["instrument_id"],
        "round": instrument["round"], "panelist_id": instrument["panelist_id"],
        "ratings": [dict(rating, item_id=it["item_id"]) for p in instrument["proposals"] for it in p["items"]],
        "proposals": [dict(prop, proposal_id=p["proposal_id"]) for p in instrument["proposals"]],
    }


@needs_deliverables
def test_response_samples_in_packet_validate(bank):
    sample = json.loads(_fenced_json((SRC / "00-instructions.md").read_text(encoding="utf-8"))[0])
    assert set(sample) == {"schema_version", "instrument_id", "round", "panelist_id", "ratings", "proposals"}
    assert V._schema_errors(V._validator("response.schema.json"), sample) == []
    inst = BI.build_instrument(bank, "R1", "P05")["instrument"]
    res = V.validate_response(_response_from_sample(sample, inst), [inst])
    assert res.errors == [] and res.warnings == []
    pilot = json.loads("{" + _fenced_json((SRC / "pilot-appendix.md").read_text(encoding="utf-8"))[0] + "}")
    inst0 = BI.build_instrument(bank, "R0", "PL1")["instrument"]
    assert V.validate_response(dict(_response_from_sample(sample, inst0), **pilot), [inst0]).errors == []
    smoke = json.loads("{" + _fenced_json((SRC / "S0" / "X1.md").read_text(encoding="utf-8"))[0] + "}")
    inst_s = BI.build_instrument(_j(S0_BANK_FILE), "S0", "P01")["instrument"]
    assert V.validate_response(dict(_response_from_sample(sample, inst_s), **smoke), [inst_s]).errors == []


def test_validate_rejects_duplicate_keys_and_warns_on_integral_float_and_bom(tmp_path):
    """Pins the A1 §10 rule (decision D23 (3)): duplicate JSON keys make a response INVALID (ambiguous answer);
    a UTF-8 BOM and an integral float rating such as 4.0 are WARNINGS and do not make it invalid."""
    f = tmp_path / "r.json"
    f.write_bytes(b'\xef\xbb\xbf{"a": 1, "a": 2}')
    with pytest.raises(ValueError, match="повторюваний ключ JSON"):
        V.load_json(f)
    f.write_bytes(b'\xef\xbb\xbf{"a": 1}')
    obj, warnings = V.load_json(f)
    assert obj == {"a": 1} and len(warnings) == 1
    inst = {"instrument_id": "R1-P01", "round": "R1", "panelist_id": "P01",
            "proposals": [{"proposal_id": "P1", "items": [{"item_id": "P1.1"}]}]}
    resp = {"schema_version": "1.0", "instrument_id": "R1-P01", "round": "R1", "panelist_id": "P01",
            "ratings": [{"item_id": "P1.1", "rating": 4.0}],
            "proposals": [{"proposal_id": "P1", "main_risk": "р" * 20, "what_to_change": "з" * 20, "new_items": []}]}
    res = V.validate_response(resp, [inst])
    assert res.errors == []
    assert any("float" in w for w in res.warnings)


@needs_deliverables
def test_guard_denies_panelist_reads_of_bank_key_and_sources():
    for p in (BANK_FILE, KEY_FILE, SCEN_FILE, MAP_FILE, SRC / "P3.md"):
        allow, reason, _ = G.check_access("Read", str(p), ROOT, "R1", "P01")
        assert not allow, (p, reason)
    allow, _, _ = G.check_access("Read", str(DEL / "R1" / "packet" / "P3.md"), ROOT, "R1", "P01")
    assert allow


@needs_deliverables
def test_packet_map_covers_every_section1_anchor():
    with open(MAP_FILE, encoding="utf-8", newline="") as fh:
        rows = list(_csv.DictReader(fh))
    mapped = {r["anchor"] for r in rows}
    assert all(r["spec_commit"] and r["spec_file"] and r["spec_section"] for r in rows)
    for k in range(1, 8):
        for a in L.proposal_anchors((SRC / f"P{k}.md").read_text(encoding="utf-8")):
            assert a in mapped, a


@needs_deliverables
def test_track_b_instruments_build_and_validate_now(bank):
    """A1 items cannot be reworded in A2, so P8 items must already satisfy the instrument schema for R1-B."""
    for pid in BI.dcommon.PANELISTS:
        r = BI.build_instrument(bank, "R1-B", pid)
        assert r["warnings"] == [] and V.validate_instrument(r["instrument"]) == []
        assert r["instrument"]["reading_order"] == ["00-instructions.md", "01-context.md", "P8.md"]
    for pid in BI.dcommon.PILOTS:
        assert BI.build_instrument(bank, "R0-B", pid)["warnings"] == []
