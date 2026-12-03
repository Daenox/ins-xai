"""Unit tests for the pure helpers of scripts/setup/tex_smoke/run_smoke.py."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "setup" / "tex_smoke"))

import run_smoke  # noqa: E402


def test_log_problems_detects_errors_lost_chars_and_undefined_refs():
    log = "\n".join([
        "! Undefined control sequence.",
        "Missing character: There is no ґ in font ptmr8t!",
        "LaTeX Warning: Citation `x' on page 1 undefined on input line 5.",
        "LaTeX Warning: There were undefined references.",
        "Overfull \\hbox (0.5pt too wide) in paragraph",
    ])
    kinds = {p.split(":")[0] for p in run_smoke.log_problems(log)}
    assert kinds == {"error", "lost character", "undefined citation", "undefined references"}


def test_clean_log_has_no_problems():
    assert run_smoke.log_problems("This is pdfTeX\nOutput written on smoke.pdf (1 page).\n") == []


def test_text_roundtrip_ignores_whitespace_and_line_breaks():
    expected = "Пояснюваний штучний інтелект — і ї є ґ ’ «лапки»."
    extracted = "Пояснюваний штучний\nінтелект —  і ї є ґ ’ «лапки».\n\x0c"
    assert run_smoke.text_roundtrip_ok(extracted, expected)


def test_text_roundtrip_fails_on_lost_letter():
    expected = "і ї є ґ ’ «лапки»"
    assert not run_smoke.text_roundtrip_ok("і ї є ’ «лапки»", expected)


def test_tex_exe_resolves_full_path_from_tex_bin(tmp_path):
    # Windows CreateProcess searches the parent's PATH, not env["PATH"], so the runner
    # must pass a full path. A fake TeX bin dir with latexmk.exe must win.
    fake = tmp_path / "latexmk.exe"
    fake.write_bytes(b"")
    assert Path(run_smoke.tex_exe("latexmk", tex_bin=str(tmp_path))) == fake


def test_tex_exe_raises_when_missing(tmp_path):
    import pytest
    with pytest.raises(FileNotFoundError):
        run_smoke.tex_exe("no-such-tool-xyz", tex_bin=str(tmp_path), search_path="")
