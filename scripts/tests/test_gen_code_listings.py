"""Tests for scripts/thesis/gen_code_listings.py: named top-level functions, classes and assignments of the
Project/ modules -> my_thesis/generated/code/<module>__<name>.py (exact source lines, for piton file input).

Small fixture modules are written to tmp_path; the last test checks that the committed listings match the
real Project/ code, so a changed or deleted function breaks the suite instead of silently going stale.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thesis"))

import gen_code_listings as gcl  # noqa: E402

MODULE = '''"""Модуль-приклад."""
import math

LIMIT = 3  # межа


def helper(x):
    """Подвоює x."""
    # коментар українською
    return 2 * x  # кінець


@decorate(frozen=True)
class Point:
    """Точка."""
    x: int

    def norm(self):
        return math.hypot(self.x, 0)


PROMPT = """Рядок 1
Рядок 2 {boundary}
"""


def tail():
    pass
'''


def test_extract_function_exact_lines():
    got = gcl.extract(MODULE, "helper")
    assert got == ('def helper(x):\n'
                   '    """Подвоює x."""\n'
                   '    # коментар українською\n'
                   '    return 2 * x  # кінець\n')


def test_extract_class_includes_decorators():
    got = gcl.extract(MODULE, "Point")
    assert got.startswith("@decorate(frozen=True)\nclass Point:\n")
    assert got.endswith("        return math.hypot(self.x, 0)\n")


def test_extract_module_assignment():
    assert gcl.extract(MODULE, "LIMIT") == "LIMIT = 3  # межа\n"
    assert gcl.extract(MODULE, "PROMPT") == 'PROMPT = """Рядок 1\nРядок 2 {boundary}\n"""\n'


def test_extract_ignores_nested_names():
    with pytest.raises(gcl.ListingError, match="norm"):
        gcl.extract(MODULE, "norm", module="demo")


def test_extract_missing_name_fails_loudly():
    with pytest.raises(gcl.ListingError, match=r"demo.*no_such_function"):
        gcl.extract(MODULE, "no_such_function", module="demo")


def test_extract_duplicate_name_fails():
    src = "def f():\n    return 1\n\n\ndef f():\n    return 2\n"
    with pytest.raises(gcl.ListingError, match="f"):
        gcl.extract(src, "f", module="dup")


def test_output_name():
    assert gcl.output_name("student_model", "trace") == "student_model__trace.py"


def _project(tmp_path):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "demo.py").write_text(MODULE, encoding="utf-8")
    return proj


def test_generate_writes_one_file_per_name(tmp_path):
    proj, out = _project(tmp_path), tmp_path / "out"
    written = gcl.generate(proj, out, {"demo": ("helper", "PROMPT")})
    assert sorted(p.name for p in written) == ["demo__PROMPT.py", "demo__helper.py"]
    assert (out / "demo__helper.py").read_text(encoding="utf-8") == gcl.extract(MODULE, "helper")
    assert b"\r\n" not in (out / "demo__helper.py").read_bytes()


def test_generate_missing_name_writes_nothing(tmp_path):
    proj, out = _project(tmp_path), tmp_path / "out"
    with pytest.raises(gcl.ListingError, match="gone"):
        gcl.generate(proj, out, {"demo": ("helper", "gone")})
    assert not out.exists() or not any(out.iterdir())


def test_generate_removes_stale_listings(tmp_path):
    proj, out = _project(tmp_path), tmp_path / "out"
    out.mkdir()
    (out / "demo__old.py").write_text("x = 1\n", encoding="utf-8")
    gcl.generate(proj, out, {"demo": ("helper",)})
    assert sorted(p.name for p in out.iterdir()) == ["demo__helper.py"]


def test_check_reports_stale_and_missing(tmp_path):
    proj, out = _project(tmp_path), tmp_path / "out"
    listings = {"demo": ("helper", "tail")}
    gcl.generate(proj, out, listings)
    assert gcl.check(proj, out, listings) == []
    (out / "demo__helper.py").write_text("def helper(x):\n    return x\n", encoding="utf-8")
    (out / "demo__tail.py").unlink()
    problems = gcl.check(proj, out, listings)
    assert any("demo__helper.py" in p for p in problems)
    assert any("demo__tail.py" in p for p in problems)


def test_main_exit_codes(tmp_path, capsys):
    proj, out = _project(tmp_path), tmp_path / "out"
    assert gcl.main(["--project", str(proj), "--out-dir", str(out), "--only", "demo:helper"]) == 0
    assert gcl.main(["--project", str(proj), "--out-dir", str(out), "--only", "demo:helper", "--check"]) == 0
    assert gcl.main(["--project", str(proj), "--out-dir", str(out), "--only", "demo:gone"]) == 1
    assert "gone" in capsys.readouterr().err


def test_committed_listings_match_project_code():
    """my_thesis/generated/code is in sync with Project/ (regenerate: python scripts/thesis/gen_code_listings.py)."""
    assert gcl.check(gcl.PROJECT, gcl.OUT_DIR, gcl.LISTINGS) == []
