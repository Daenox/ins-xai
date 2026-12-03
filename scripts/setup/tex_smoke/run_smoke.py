"""TeX engine smoke test for the thesis (ADR-001): pdfLaTeX vs LuaLaTeX.

Usage:  python scripts/setup/tex_smoke/run_smoke.py [--engines pdflatex lualatex] [--verapdf PATH]
For each engine: compiles smoke.tex with latexmk + biber in a temp build dir, then checks
  1) no errors / lost characters / undefined citations in the log,
  2) the text-layer round-trip of the reference sentence (PyMuPDF),
  3) veraPDF PDF/A-2b validation (if veraPDF is available).
Writes a JSON report to docs/logs/tex-smoke.json and prints a summary.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEX_BIN = r"D:\texlive\2026\bin\windows"
REFERENCE = "Пояснюваний штучний інтелект (XAI) — і ї є ґ ’ «лапки» 0,95"

_PATTERNS = [
    ("error", re.compile(r"^! ", re.M)),
    ("lost character", re.compile(r"Missing character: There is no", re.M)),
    ("undefined citation", re.compile(r"Citation [`'][^']*' on page .* undefined", re.M)),
    ("undefined references", re.compile(r"There were undefined references", re.M)),
]


def log_problems(log_text):
    problems = []
    for kind, rx in _PATTERNS:
        for m in rx.finditer(log_text):
            line = log_text[m.start():log_text.find("\n", m.start())].strip()
            problems.append(f"{kind}: {line}")
    return problems


def _norm(s):
    return re.sub(r"\s+", " ", s.replace("\x0c", " ")).strip()


def text_roundtrip_ok(extracted, expected):
    return _norm(expected) in _norm(extracted)


def _env():
    env = dict(os.environ)
    env["PATH"] = TEX_BIN + os.pathsep + env.get("PATH", "")
    return env


def tex_exe(name, tex_bin=TEX_BIN, search_path=None):
    """Full path of a TeX tool: TeX Live's bin dir first, then PATH.

    Needed on Windows, where CreateProcess resolves the program from the parent's PATH,
    not from the env passed to subprocess.
    """
    path = tex_bin + os.pathsep + (os.environ.get("PATH", "") if search_path is None else search_path)
    exe = shutil.which(name, path=path)
    if exe is None:
        raise FileNotFoundError(f"{name} not found in {tex_bin} or PATH")
    return exe


def pdf_text(pdf):
    import pymupdf
    with pymupdf.open(pdf) as doc:
        return "".join(page.get_text() for page in doc)


def run_engine(engine, verapdf=None):
    build = ROOT / "materials" / "data" / "tests" / f"tex-smoke-{engine}"
    if build.exists():
        shutil.rmtree(build)
    build.mkdir(parents=True)
    for name in ("smoke.tex", "smoke.bib", "lst-cyrillic.tex"):
        shutil.copy(HERE / name, build / name)
    flag = {"pdflatex": "-pdf", "lualatex": "-lualatex"}[engine]
    proc = subprocess.run([tex_exe("latexmk"), flag, "-interaction=nonstopmode", "-halt-on-error", "smoke.tex"],
                          cwd=build, env=_env(), capture_output=True, text=True, encoding="utf-8", errors="replace")
    result = {"engine": engine, "latexmk_exit": proc.returncode, "problems": [], "roundtrip": False, "pdfa": None}
    log = build / "smoke.log"
    if log.exists():
        result["problems"] = log_problems(log.read_text(encoding="utf-8", errors="replace"))
    pdf = build / "smoke.pdf"
    if pdf.exists():
        result["roundtrip"] = text_roundtrip_ok(pdf_text(pdf), REFERENCE)
        if verapdf:
            v = subprocess.run([verapdf, "--flavour", "2b", "--format", "text", str(pdf)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            result["pdfa"] = "PASS" in v.stdout and "FAIL" not in v.stdout
            result["verapdf_out"] = v.stdout[-2000:]
    result["ok"] = (result["latexmk_exit"] == 0 and not result["problems"] and result["roundtrip"]
                    and result["pdfa"] in (True, None))
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--engines", nargs="+", default=["pdflatex", "lualatex"])
    ap.add_argument("--verapdf")
    a = ap.parse_args(argv)
    results = [run_engine(e, a.verapdf) for e in a.engines]
    out = ROOT / "docs" / "logs" / "tex-smoke.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for r in results:
        print(f"{r['engine']:9} ok={r['ok']} exit={r['latexmk_exit']} roundtrip={r['roundtrip']} "
              f"pdfa={r['pdfa']} problems={len(r['problems'])}")
        for p in r["problems"][:5]:
            print("   ", p)
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
