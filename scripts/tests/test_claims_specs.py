"""Узгодженість traceability.csv, claims-ledger.md, sections.yaml і software-spec.md (scripts/spec/check_claims.py)."""
import csv
import importlib.util
from pathlib import Path

SPEC_DIR = Path(__file__).resolve().parents[1] / "spec"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SPEC_DIR / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_traceability_and_ledger_are_consistent():
    assert _load("check_claims").check() == []


def _copy_specs(tmp_path):
    root = SPEC_DIR.parents[1]
    for rel in ("docs/specs/traceability.csv", "docs/specs/claims-ledger.md", "my_thesis/specs/sections.yaml",
                "docs/specs/software-spec.md"):
        dst = tmp_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes((root / rel).read_bytes())
    return tmp_path


def _set_c1_status(root, status):
    """Замінює статус рядка C1 лише в CSV (реєстр лишається як був)."""
    p = root / "docs/specs/traceability.csv"
    with open(p, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[1][0] == "C1" and rows[1][-1] != status
    rows[1][-1] = status
    with open(p, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def test_unknown_status_is_reported(tmp_path):
    root = _copy_specs(tmp_path)
    _set_c1_status(root, "done")
    problems = _load("check_claims").check(root)
    assert any(x.startswith("C1: unknown status") for x in problems), problems


def test_csv_and_ledger_status_must_agree(tmp_path):
    """Статус визначає час дієслова в тексті (реєстр, п. 5), тож CSV і реєстр не можуть розходитися."""
    root = _copy_specs(tmp_path)
    with open(root / "docs/specs/traceability.csv", encoding="utf-8", newline="") as f:
        current = list(csv.reader(f))[1][-1]
    _set_c1_status(root, next(s for s in ("planned", "implemented", "verified") if s != current))
    problems = _load("check_claims").check(root)
    assert any(x.startswith("C1: status") and "ledger" in x for x in problems), problems


def test_generator_writes_each_claims_own_status():
    gen = _load("make_claims")
    with open(gen.CSV_PATH, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    ledger = gen.LEDGER_PATH.read_text(encoding="utf-8")
    for claim, row in zip(gen.CLAIMS, rows):
        status = claim.get("status", "planned")
        assert row["status"] == status, claim["id"]
        block = ledger.split(f"### {claim['id']} — ", 1)[1].split("\n### ", 1)[0]
        assert f"- **Status:** {status} (priority {claim['priority']})" in block, claim["id"]


def test_generator_table_matches_committed_files():
    """Таблиця генератора й закомічені файли не розійшлися (формулювання та ідентифікатори)."""
    gen = _load("make_claims")
    ledger = (gen.LEDGER_PATH).read_text(encoding="utf-8")
    csv_text = (gen.CSV_PATH).read_text(encoding="utf-8")
    for claim in gen.CLAIMS:
        assert f"### {claim['id']} — {claim['title']}" in ledger
        assert claim["claim_ua"] in csv_text
