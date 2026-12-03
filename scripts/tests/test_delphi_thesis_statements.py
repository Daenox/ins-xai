"""Тести таблиці тверджень тексту роботи (TT) з рішень щодо пропозицій R2 і R3 (план 2026-12-01, задача 6; A-32).

Таблиця `docs/specs/delphi-thesis-statements.csv` — машинно-читаний перелік зобов’язань авторів тексту: кожен рядок
R2/R3-dispositions зі статусом «прийнято частково» має відповідати твердженню TT, ціль якого — розділ, названий
в обґрунтуванні («Текст роботи: розділ X»). Записи Дельфі тут лише читаються.
"""
import csv
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "docs" / "specs" / "delphi-thesis-statements.csv"
REV = ROOT / "materials" / "delphi" / "revisions"
SECTIONS_YAML = ROOT / "my_thesis" / "specs" / "sections.yaml"

COLUMNS = ["tt_id", "targets", "statement_uk", "evidence", "chg_ids_r2", "chg_ids_r3", "already_in_text"]
EXPECTED_IDS = [f"TT-{n}" for n in (*range(2, 8), *range(9, 26))] + ["F-P2-1"]
PARTIAL = "прийнято частково"
SECTION_IN_RATIONALE = re.compile(r"розділ\w*\s+(\d)\.(\d)")
# додатки, названі в обґрунтуваннях словами (мітки — з sections.yaml); C15 вимагає маркер % TT: у кожній цілі
APPENDIX_IN_RATIONALE = {"додаток з аналізом програм": "app:curriculum", "додаток зі сценаріями уроків": "app:lessons"}
TARGET = re.compile(r"sec:\d-\d|app:[a-z-]+")
ALREADY = {"yes", "partial", "no"}
MAX_STATEMENT = 220


def load_rows():
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == COLUMNS
        return list(reader)


def load_dispositions(rnd):
    with (REV / f"{rnd}-dispositions.csv").open(encoding="utf-8", newline="") as f:
        return {r["chg_id"]: r for r in csv.DictReader(f)}


def split(cell):
    return [x for x in (cell or "").split(";") if x]


def sections_named(rationale):
    """Розділи й додатки, названі в обґрунтуванні, як мітки sec:X-Y / app:… (може бути кілька: «розділ 2.6 – …;
    розділ 3.3 – …», «розділ 2.1 і додаток з аналізом програм – …»)."""
    named = {f"sec:{a}-{b}" for a, b in SECTION_IN_RATIONALE.findall(rationale)}
    return named | {lab for phrase, lab in APPENDIX_IN_RATIONALE.items() if phrase in rationale}


def chg_index(rows):
    """chg_id -> список рядків TT, що його перелічують."""
    index = {}
    for r in rows:
        for col in ("chg_ids_r2", "chg_ids_r3"):
            for cid in split(r[col]):
                index.setdefault(cid, []).append(r)
    return index


def section_labels():
    data = yaml.safe_load(SECTIONS_YAML.read_text(encoding="utf-8"))
    secs = {lab for s in data["sections"] for lab in s.get("labels", []) if lab.startswith("sec:")}
    return secs | {a["label"] for a in data["appendices"]}


def test_ids_unique_and_format():
    rows = load_rows()
    ids = [r["tt_id"] for r in rows]
    assert ids == EXPECTED_IDS                     # TT-1 і TT-8 не існують (пропуск у нумерації), порядок фіксований
    assert len(set(ids)) == len(ids)
    known = section_labels()
    disp = {"R2": load_dispositions("R2"), "R3": load_dispositions("R3")}
    for r in rows:
        targets = split(r["targets"])
        assert targets, r["tt_id"]
        assert len(set(targets)) == len(targets), r["tt_id"]
        assert targets[0].startswith("sec:"), r["tt_id"]                  # спершу розділ, потім додаток
        for t in targets:
            assert TARGET.fullmatch(t), (r["tt_id"], t)
            assert t in known, (r["tt_id"], t)
        assert r["evidence"].strip(), r["tt_id"]
        assert r["already_in_text"] in ALREADY, r["tt_id"]
        for col, rnd in (("chg_ids_r2", "R2"), ("chg_ids_r3", "R3")):
            cids = split(r[col])
            assert len(set(cids)) == len(cids), (r["tt_id"], col)
            for cid in cids:
                assert re.fullmatch(rf"CHG-{rnd}-P[1-7]-\d\d", cid), (r["tt_id"], cid)
                assert cid in disp[rnd], (r["tt_id"], cid)
    by_id = {r["tt_id"]: split(r["targets"]) for r in rows}
    assert by_id["TT-6"] == ["sec:2-1", "app:curriculum"]
    assert by_id["TT-20"] == ["sec:3-1", "app:lessons"]
    f = rows[-1]
    assert f["tt_id"] == "F-P2-1" and split(f["targets"]) == ["sec:2-1", "sec:3-3"]
    for r in rows[:-1]:
        assert split(r["chg_ids_r2"]) or split(r["chg_ids_r3"]), f"{r['tt_id']} без рядків рішень"


def test_every_partial_disposition_maps_to_a_tt():
    rows = load_rows()
    index = chg_index(rows)
    for rnd in ("R2", "R3"):
        for cid, d in load_dispositions(rnd).items():
            if d["disposition"] != PARTIAL:
                assert cid not in index, f"{cid}: «{d['disposition']}» не має TT"
                continue
            assert cid in index, f"{cid} («{PARTIAL}») не відображено на жодне TT"
            named = sections_named(d["rationale"])
            assert any(t.startswith("sec:") for t in named), f"{cid}: в обґрунтуванні немає «Текст роботи: розділ X»"
            covered = {t for r in index[cid] for t in split(r["targets"])}
            assert named <= covered, f"{cid}: розділи {sorted(named - covered)} не є цілями його TT"


def test_tt_targets_match_the_rationale_sections():
    rows = load_rows()
    disp = {**load_dispositions("R2"), **load_dispositions("R3")}
    for r in rows:
        cids = split(r["chg_ids_r2"]) + split(r["chg_ids_r3"])
        targets = set(split(r["targets"]))
        named_any = set()
        for cid in cids:
            named = sections_named(disp[cid]["rationale"])
            assert named & targets, f"{r['tt_id']}: {cid} називає {sorted(named)}, а цілі {sorted(targets)}"
            named_any |= named
        if cids:
            assert targets <= named_any, f"{r['tt_id']}: цілі {sorted(targets - named_any)} не названо в рішеннях"


def _forbidden_entries():
    data = yaml.safe_load(SECTIONS_YAML.read_text(encoding="utf-8"))
    return data["forbidden_phrases"]["global"]


def _normalise(text):
    text = re.sub(r"['ʼ`]", "’", text.lower())
    return re.sub(r"\s+", " ", text)


def test_statement_length_and_no_forbidden_phrases():
    rows = load_rows()
    entries = _forbidden_entries()
    assert entries
    for r in rows:
        s = r["statement_uk"].strip()
        assert s, r["tt_id"]
        assert len(s) <= MAX_STATEMENT, (r["tt_id"], len(s))
        assert re.search(r"[а-щьюяєіїґ]", s.lower()), r["tt_id"]          # українською
        text = _normalise(s)
        for e in entries:                                                # глобальний перелік, обидва рівні
            hit = re.search(e["pattern"], text)
            if e["type"] == "regex":
                assert not hit, (r["tt_id"], e["id"], hit and hit.group(0))
            elif e["type"] == "require_near" and hit:
                assert any(re.search(n, text) for n in e["near"]), (r["tt_id"], e["id"])
        # симульована панель — ніколи не «експерти»; жодних тверджень про навчальні ефекти
        assert not re.search(r"\bексперт", text), r["tt_id"]
        assert not re.search(r"навчальн\w*\s+(ефект|результат)", text), r["tt_id"]


def test_tt5_names_the_prov_topics():
    """m5: K5 лишається PROV і для двох необраних тем лінії T-e, T-f (topic-criteria.md §3 K5, §7.2)."""
    tt5 = next(r for r in load_rows() if r["tt_id"] == "TT-5")
    assert "T-e" in tt5["statement_uk"] and "T-f" in tt5["statement_uk"]
    crit = (ROOT / "docs" / "specs" / "topic-criteria.md").read_text(encoding="utf-8")
    assert "PROV (still open, no evidence stored) for L1–L4, L6–L10, L12, T-e and T-f" in crit


# m6: кожне посилання «шлях:рядок» має існувати й показувати саме те, на що спирається твердження
EVIDENCE_KEYWORDS = {
    "Project/templates/course.html:168": "pyodide",
    "Project/app.py:304": "DEFAULT_PARAMS",
    "Project/app.py:305": "MASTERY_THRESHOLD",
    "Project/app.py:327": "unresolved",
    "Project/app.py:802": "pool_short",
    "Project/app.py:854": "get_chat_history",
    "Project/content.py:393": 't["position"], t["title"], t["statement"]',
    "Project/content/curriculum.json:205": '"id": "output-and-vars-01"',
    "Project/content/curriculum.json:625": '"id": "if-else-01"',
    "Project/explain.py:149": "def check_student_text",
    "Project/explain.py:233": "Найбільше оцінку",
    "Project/explain.py:256": "P(L)",
    "Project/explain.py:191": "може не вистачити",
    "Project/explain.py:866": "припущення системи, а не оцінка вчителя",
    "Project/templates/base.html:52": "припущення, а не оцінка вчителя",
    "Project/templates/student.html:80": "припущення системи",
    "Project/student_model.py:19": "без забування",
    "Project/student_model.py:34": "self.p_g < 0.3",
    "Project/student_model.py:43": "DEFAULT_PARAMS",
    "Project/student_model.py:45": "K_TRIES",
    "Project/student_model.py:162": "def transition",
    "Project/student_model.py:264": "def attempts_to_mastery",
    "Project/guards.py:53": "def redact_pii",
    "Project/guards.py:256": "def solution_guard",
    "Project/guards.py:330": "def allowed_hint_level",
    "Project/selector.py:15": "STUCK_N",
    "Project/ai_tutor.py:69": "SYSTEM_PROMPT",
    "docs/specs/software-spec.md:47": "HTTPS",
    "docs/specs/software-spec.md:108": "INS_COOKIE_SECURE",
    "my_thesis/generated/sim_tables_extra.tex:9": "tab:sim-sensitivity",
}
POINTER = re.compile(r"((?:Project|docs|my_thesis|materials)/[^\s;:()]+):(\d+)")


def test_evidence_lines_exist():
    rows = load_rows()
    seen = set()
    for r in rows:
        for path, n in POINTER.findall(r["evidence"]):
            key = f"{path}:{n}"
            seen.add(key)
            f = ROOT / path
            assert f.is_file(), (r["tt_id"], key)
            lines = f.read_text(encoding="utf-8").splitlines()
            assert 1 <= int(n) <= len(lines), (r["tt_id"], key)
            assert key in EVIDENCE_KEYWORDS, f"{r['tt_id']}: {key} не має ключового слова для перевірки"
            assert EVIDENCE_KEYWORDS[key] in lines[int(n) - 1], (r["tt_id"], key)
    assert "Project/content.py:18" not in seen          # MIN_TASKS_PER_CONCEPT = 4 не показує ні «5», ні «без класу»
    tt7 = next(r for r in rows if r["tt_id"] == "TT-7")["evidence"]
    tt13 = next(r for r in rows if r["tt_id"] == "TT-13")["evidence"]
    assert "Project/content.py:393" in tt7 and "Project/content/curriculum.json:625" in tt13


if __name__ == "__main__":                       # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-q"]))
