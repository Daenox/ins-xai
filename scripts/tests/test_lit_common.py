"""Tests for scripts/lit/common.py — transliteration, citekeys, text cleaning, hashing."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "lit"))

import common  # noqa: E402


@pytest.mark.parametrize("src,expected", [
    ("Харченко", "kharchenko"),
    ("Семеріков", "semerikov"),
    ("Єременко", "yeremenko"),       # initial Є -> Ye
    ("Приємний", "pryiemnyi"),      # medial є -> ie, й -> i after vowel? final й -> y/i per table
    ("Їжак", "yizhak"),              # initial Ї -> Yi
    ("Київ", "kyiv"),                # medial ї -> i
    ("Юрченко", "yurchenko"),        # initial Ю -> Yu
    ("Корюн", "koriun"),             # medial ю -> iu
    ("Яценко", "yatsenko"),          # initial Я -> Ya
    ("Мар'яна", "mariana"),          # apostrophe dropped, я medial -> ia
    ("Згурський", "zghurskyi"),      # зг -> zgh
    ("Зелений", "zelenyi"),          # з + е: no gh; final й -> i? (see table)
    ("Гальчин", "halchyn"),          # ь dropped
    ("Щербак", "shcherbak"),
    ("Йосип", "yosyp"),              # initial Й -> Y
    ("Ґудзь", "gudz"),
])
def test_translit_ukrainian_2010_table(src, expected):
    assert common.translit_uk(src) == expected


def test_ascii_family_strips_diacritics_and_spaces():
    assert common.ascii_family("Müller") == "muller"
    assert common.ascii_family("van der Berg") == "vanderberg"
    assert common.ascii_family("Doshi-Velez") == "doshi-velez"
    assert common.ascii_family("O'Brien") == "obrien"
    assert common.ascii_family("Харченко") == "kharchenko"


def test_make_key_and_validation():
    assert common.make_key("Харченко", 2026) == "kharchenko2026"
    assert common.make_key("Khosravi", 2022, "a") == "khosravi2022a"
    common.validate_key("kharchenko2026")
    common.validate_key("doshi-velez2017b")
    for bad in ["Kharchenko2026", "2026kharchenko", "kharchenko26", "kharchenko2026ab", "khar chenko2026", ""]:
        with pytest.raises(ValueError):
            common.validate_key(bad)


def test_suggest_key_adds_suffix_when_taken(tmp_path):
    assert common.suggest_key("Miller", 2019, tmp_path) == "miller2019"
    (tmp_path / "miller2019").mkdir()
    assert common.suggest_key("Miller", 2019, tmp_path) == "miller2019a"
    (tmp_path / "miller2019a").mkdir()
    assert common.suggest_key("Miller", 2019, tmp_path) == "miller2019b"


def test_clean_text_unescapes_html_and_strips_tags():
    assert common.clean_text("Information &amp; Management") == "Information & Management"
    assert common.clean_text("<i>Hello</i>  <b>world</b>\n") == "Hello world"
    assert common.clean_text(None) == ""


def test_sha256_file(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abc")
    assert common.sha256_file(p) == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_http_get_sends_generic_user_agent_without_email(monkeypatch):
    seen = {}

    class R:
        status_code = 200

    def fake_get(url, params=None, timeout=None, stream=None, headers=None, allow_redirects=None):
        seen.update(headers=headers, params=params)
        return R()

    monkeypatch.setattr(common.requests, "get", fake_get)
    common.http_get("https://example.org", params={"a": 1})
    assert seen["headers"]["User-Agent"] == "kharchenko-thesis-tools/0.1"
    assert "@" not in str(seen["headers"]) and "mailto" not in str(seen["params"])
