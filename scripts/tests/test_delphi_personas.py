"""Tests for scripts/delphi/extract_personas.py: persona cards copied byte-identically from delphi-protocol.md §7.5–7.6."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "delphi"))

import extract_personas as ep  # noqa: E402

PROTOCOL = ROOT / "docs" / "specs" / "delphi-protocol.md"
IDS = [f"P{i:02d}" for i in range(1, 13)] + ["PL1", "PL2", "S0"]

FIXTURE = (
    "### 7.5 Persona cards\n"
    "\n"
    "**P01 — учитель (Practice; haiku; medium)**\n"
    "> Ви — учитель інформатики.\n"
    "\n"
    "**S0 — технічна перевірка (smoke test only)**\n"
    "> Ви — учасник технічної перевірки.\n"
    "\n"
    "## 8. Isolation\n"
    "> Цитата поза картками не є карткою.\n"
)


def test_extracts_each_card_text_without_the_quote_marker():
    cards = ep.extract_cards(FIXTURE)
    assert cards == {"P01": "Ви — учитель інформатики.", "S0": "Ви — учасник технічної перевірки."}


def test_real_protocol_has_all_fifteen_cards_in_order():
    cards = ep.extract_cards(PROTOCOL.read_text(encoding="utf-8"))
    assert list(cards) == IDS
    assert all(c.startswith("Ви — ") for c in cards.values())


@pytest.mark.parametrize("pid", IDS[:-1])
def test_panel_and_pilot_cards_are_80_to_120_words(pid):
    cards = ep.extract_cards(PROTOCOL.read_text(encoding="utf-8"))
    assert 80 <= len(cards[pid].split()) <= 120          # protocol §7.4 «Shape»


def test_duplicate_card_is_an_error():
    with pytest.raises(ValueError):
        ep.extract_cards(FIXTURE + "\n**P01 — ще раз**\n> Ви — інший.\n")


def test_write_then_check_round_trip(tmp_path):
    out = tmp_path / "personas"
    written = ep.write_personas(FIXTURE, out)
    assert sorted(written) == ["P01", "S0"]
    assert (out / "P01.md").read_bytes() == "Ви — учитель інформатики.\n".encode("utf-8")
    assert ep.check_personas(FIXTURE, out) == []
    (out / "S0.md").write_bytes("Ви — інший.\n".encode("utf-8"))
    (out / "P99.md").write_bytes(b"x\n")
    problems = ep.check_personas(FIXTURE, out)
    assert any("S0" in p for p in problems) and any("P99" in p for p in problems)


def test_committed_persona_files_match_the_protocol():
    assert ep.check_personas(PROTOCOL.read_text(encoding="utf-8"), ROOT / "materials" / "delphi" / "personas") == []
