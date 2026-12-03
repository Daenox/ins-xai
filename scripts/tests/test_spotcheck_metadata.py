"""Offline tests for the pure helpers of scripts/lit/spotcheck_metadata.py (no network)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lit"))
import spotcheck_metadata as sm  # noqa: E402


def test_norm_drops_punctuation_case_and_tags():
    assert sm.norm("<i>Towards</i> Faithfully-Interpretable NLP: Systems?") == "towards faithfully interpretable nlp systems"


def test_norm_keeps_ukrainian_letters():
    assert sm.norm("Інтелектуальна навчальна система: ґ, є, ї!") == "інтелектуальна навчальна система ґ є ї"


def test_score_is_one_for_equal_titles_after_normalisation():
    assert sm.score("The Mythos of Model Interpretability", "the mythos of model interpretability.") == 1.0


def test_score_is_low_for_unrelated_titles():
    assert sm.score("Deep knowledge tracing", "Cognitive load during problem solving") < 0.5


def test_parse_line_skips_blank_and_comment_lines():
    assert sm.parse_line("") is None
    assert sm.parse_line("   # comment") is None


def test_parse_line_returns_fields_and_pads_missing_year():
    assert sm.parse_line("jacovi2020|t|Towards faithfully interpretable NLP systems|2020") == (
        "jacovi2020", "t", "Towards faithfully interpretable NLP systems", "2020")
    assert sm.parse_line("argyle2023|cd|10.1017/pan.2023.2") == ("argyle2023", "cd", "10.1017/pan.2023.2", "")


def test_parse_line_rejects_unknown_mode():
    with pytest.raises(ValueError):
        sm.parse_line("x2020|zz|value|2020")
