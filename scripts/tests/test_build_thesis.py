"""Tests for scripts/thesis/build_thesis.py (log parsing, report, tool lookup; no TeX run)."""
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import build_thesis  # noqa: E402

LOG = "\n".join([
    "This is LuaHBTeX, Version 1.22.0",
    "./chapters/ch1/s1-1.tex:12: Undefined control sequence.",
    "! Emergency stop.",
    "LaTeX Warning: Reference `fig:missing' on page 9 undefined on input line 30.",
    "LaTeX Warning: Citation `nokey2020' on page 9 undefined on input line 31.",
    "LaTeX Warning: There were undefined references.",
    "Missing character: There is no ґ (U+0491) in font cmr10!",
    "Overfull \\hbox (0.5pt too wide) in paragraph at lines 3--4",
    "Overfull \\hbox (2.3pt too wide) in paragraph at lines 7--9",
    "Overfull \\hbox (1.00001pt too wide) detected at line 12",
    "Underfull \\hbox (badness 10000) in paragraph at lines 1--2",
    "LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.",
])

BLG = "\n".join([
    "[0] Config.pm:308> INFO - This is Biber 2.21",
    "[100] Biber.pm:131> WARN - Duplicate entry key 'x' in file 'seed.bib'",
    "[101] Utils.pm:410> ERROR - BibTeX subsystem: seed.bib, line 3, syntax error",
    "[102] Biber.pm:140> INFO - WARN count: 1",
])


def test_parse_log_collects_every_problem_kind():
    r = build_thesis.parse_log(LOG)
    assert len(r["errors"]) == 2
    assert r["undefined_references"] == ["fig:missing"]
    assert r["undefined_citations"] == ["nokey2020"]
    assert r["undefined_references_warning"] is True
    assert len(r["lost_characters"]) == 1
    assert r["overfull_over_1pt"] == [2.3, 1.00001]
    assert r["overfull_total"] == 3
    assert r["rerun_needed"] is True


def test_parse_log_clean():
    r = build_thesis.parse_log("This is LuaHBTeX\nOutput written on main.pdf (30 pages, 1 bytes).\n")
    assert r["errors"] == [] and r["undefined_references"] == [] and r["undefined_citations"] == []
    assert r["lost_characters"] == [] and r["overfull_over_1pt"] == [] and r["rerun_needed"] is False
    assert r["pages"] == 30


def test_parse_blg_collects_warn_and_error_lines_only():
    b = build_thesis.parse_blg(BLG)
    assert b["warnings"] == ["Duplicate entry key 'x' in file 'seed.bib'"]
    assert b["errors"] == ["BibTeX subsystem: seed.bib, line 3, syntax error"]


def test_problems_draft_vs_final():
    clean = build_thesis.parse_log("Output written on main.pdf (3 pages, 1 bytes).")
    clean["overfull_over_1pt"] = [2.0]
    report = {"latexmk_exit": 0, "log": clean, "biber": {"warnings": [], "errors": []}}
    assert build_thesis.problems(report, final=False) == []
    assert any("overfull" in p for p in build_thesis.problems(report, final=True))
    report["biber"]["warnings"] = ["w"]
    assert any("biber" in p for p in build_thesis.problems(report, final=False))
    report["latexmk_exit"] = 12
    assert any("latexmk" in p for p in build_thesis.problems(report, final=False))


def test_problems_from_dirty_log():
    report = {"latexmk_exit": 0, "log": build_thesis.parse_log(LOG), "biber": build_thesis.parse_blg(BLG)}
    kinds = " ".join(build_thesis.problems(report))
    for word in ("error", "undefined reference", "undefined citation", "lost character", "biber"):
        assert word in kinds


def test_write_report_json_roundtrip(tmp_path):
    path = build_thesis.write_report({"a": "і ї є ґ", "n": 1}, tmp_path / "build" / "report.json")
    assert json.loads(path.read_text(encoding="utf-8")) == {"a": "і ї є ґ", "n": 1}


def test_tex_exe_prefers_texlive_bin(tmp_path):
    texbin = tmp_path / "texbin"
    other = tmp_path / "other"
    texbin.mkdir(); other.mkdir()
    ext = ".exe" if os.name == "nt" else ""
    for d in (texbin, other):
        f = d / f"latexmk{ext}"
        f.write_text("")
        f.chmod(0o755)
    found = build_thesis.tex_exe("latexmk", tex_bin=str(texbin), search_path=str(other))
    assert Path(found).parent == texbin


def test_tex_exe_missing_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_thesis.tex_exe("no-such-tool-xyz", tex_bin=str(tmp_path), search_path=str(tmp_path))


def test_verapdf_text_output_parsing():
    assert build_thesis.verapdf_passed("PASS C:\\x\\main.pdf\n") is True
    assert build_thesis.verapdf_passed("FAIL C:\\x\\main.pdf\n  6.2.3-1 ...\n") is False
    assert build_thesis.verapdf_passed("") is False


def test_text_roundtrip_normalises_whitespace_and_soft_hyphenation():
    extracted = "Я, автор,\nрозумію і підтримую полі-\nтику  університету з академічної\nдоброчесності.\x0c"
    assert build_thesis.text_roundtrip_ok(
        extracted, "розумію і підтримую політику університету з академічної доброчесності")
    assert not build_thesis.text_roundtrip_ok(extracted, "і ї є ґ ’ «лапки»")


def test_final_pdf_name_is_the_regulation_name():
    assert build_thesis.FINAL_PDF_NAME == "Харченко_Ім-25_КР_2026.pdf"


def test_latexmk_command_has_required_flags():
    cmd = build_thesis.latexmk_command("latexmk", final=False)
    for flag in ("-g", "-lualatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", "main.tex"):
        assert flag in cmd
    final_cmd = build_thesis.latexmk_command("latexmk", final=True)
    assert any("thesisfinal" in part for part in final_cmd)
