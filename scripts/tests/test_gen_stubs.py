"""Tests for scripts/thesis/gen_stubs.py (section stubs from my_thesis/specs/sections.yaml)."""
import shutil
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import gen_stubs  # noqa: E402

FIXTURE = ROOT / "scripts" / "tests" / "fixtures" / "thesis" / "sections_min.yaml"


@pytest.fixture
def repo(tmp_path):
    """A fake repository root with my_thesis/specs/sections.yaml copied from the fixture."""
    specs = tmp_path / "my_thesis" / "specs"
    specs.mkdir(parents=True)
    shutil.copy(FIXTURE, specs / "sections.yaml")
    return tmp_path


def _spec():
    return yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))


def test_tex_escape_handles_special_characters():
    assert gen_stubs.tex_escape("R&D, 100% і #1_x") == r"R\&D, 100\% і \#1\_x"
    assert gen_stubs.tex_escape("«лапки» – тире") == "«лапки» – тире"


def test_plan_covers_chapters_sections_conclusions_and_appendices_only():
    plan = dict(gen_stubs.plan_stubs(_spec()))
    assert set(plan) == {
        "my_thesis/chapters/ch1/ch1.tex",
        "my_thesis/chapters/ch1/s1-1.tex",
        "my_thesis/chapters/ch1/s1-2.tex",
        "my_thesis/chapters/ch1/conclusions.tex",
        "my_thesis/appendices/app-publications.tex",
    }


def test_section_stub_has_section_label_and_stub():
    text = dict(gen_stubs.plan_stubs(_spec()))["my_thesis/chapters/ch1/s1-1.tex"]
    assert r"\section{Зміст навчання інформатики учнів 7–9 класів}\label{sec:1-1}" in text
    assert r"\stub{" in text
    assert "s1-1" in text  # the stub names the spec id


def test_section_title_is_escaped():
    text = dict(gen_stubs.plan_stubs(_spec()))["my_thesis/chapters/ch1/s1-2.tex"]
    assert r"\section{Моделі учня: R\&D, 100\% і \#1}\label{sec:1-2}" in text


def test_chapter_wrapper_inputs_its_sections_in_order():
    text = dict(gen_stubs.plan_stubs(_spec()))["my_thesis/chapters/ch1/ch1.tex"]
    assert r"\kdpuchapter{Теоретичні засади}\label{sec:ch1}" in text
    i1 = text.index(r"\input{chapters/ch1/s1-1}")
    i2 = text.index(r"\input{chapters/ch1/s1-2}")
    i3 = text.index(r"\input{chapters/ch1/conclusions}")
    assert i1 < i2 < i3


def test_chapter_conclusions_use_class_macro():
    text = dict(gen_stubs.plan_stubs(_spec()))["my_thesis/chapters/ch1/conclusions.tex"]
    assert r"\chapterconclusions\label{sec:ch1-concl}" in text
    assert r"\section" not in text


def test_appendix_stub_uses_appendixsection_and_label():
    text = dict(gen_stubs.plan_stubs(_spec()))["my_thesis/appendices/app-publications.tex"]
    assert r"\appendixsection{Публікації здобувача за темою дослідження}\label{app:publications}" in text


def test_write_creates_missing_files_and_never_overwrites(repo):
    existing = repo / "my_thesis" / "chapters" / "ch1" / "s1-1.tex"
    existing.parent.mkdir(parents=True)
    existing.write_text("% written by hand\n", encoding="utf-8")
    created, skipped = gen_stubs.write_stubs(_spec(), repo)
    assert existing.read_text(encoding="utf-8") == "% written by hand\n"
    assert "my_thesis/chapters/ch1/s1-1.tex" in skipped
    assert "my_thesis/chapters/ch1/s1-2.tex" in created
    assert (repo / "my_thesis" / "appendices" / "app-publications.tex").exists()
    # second run creates nothing
    created2, _ = gen_stubs.write_stubs(_spec(), repo)
    assert created2 == []


def test_rejects_non_latin_or_escaping_paths():
    bad = {"sections": [{"id": "x", "chapter": 1, "title": "T", "file": "my_thesis/chapters/розділ.tex",
                         "labels": ["sec:x"]}]}
    with pytest.raises(ValueError):
        gen_stubs.plan_stubs(bad)
    bad2 = {"sections": [{"id": "x", "chapter": 1, "title": "T", "file": "my_thesis/../evil.tex",
                          "labels": ["sec:x"]}]}
    with pytest.raises(ValueError):
        gen_stubs.plan_stubs(bad2)


def test_cli_reports_created_files(repo, capsys):
    rc = gen_stubs.main(["--root", str(repo)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "created 5" in out


def test_stub_body_has_no_raw_tex_specials():
    """Non-comment lines must compile: no raw '_' (e.g. from the path my_thesis/...)."""
    for _, text in gen_stubs.plan_stubs(_spec()):
        for line in text.splitlines():
            if not line.startswith("%"):
                assert "_" not in line.replace(r"\_", ""), line
