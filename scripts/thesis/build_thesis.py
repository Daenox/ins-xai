"""Build the thesis PDF (LuaLaTeX + biber via latexmk, ADR-001) and report problems.

Usage:  python scripts/thesis/build_thesis.py [--final] [--validate] [--skip-build] [--reference TEXT ...]

  1) runs, in my_thesis/:  latexmk -lualatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
     (output in my_thesis/build/, see my_thesis/latexmkrc); --final defines \\thesisfinal, so
     \\kdpuaipending{n} becomes a compile error and overfull boxes > 1 pt count as problems (\\stub{...} is a
     compile error in both modes, D51);
  2) parses build/main.log and build/main.blg (errors, undefined references and citations, lost
     characters, overfull \\hbox > 1 pt, biber WARN/ERROR) into my_thesis/build/report.json;
  3) copies build/main.pdf to my_thesis/Харченко_Ім-25_КР_2026.pdf (D8, REG-73);
  4) --validate: veraPDF PDF/A-2b (D:/tools/verapdf/verapdf.bat --flavour 2b) and a PyMuPDF text-layer
     round trip of reference sentences (defaults below, plus every --reference).
Exit code 0 only when there are no problems.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THESIS = ROOT / "my_thesis"
BUILD = THESIS / "build"
TEX_BIN = r"D:\texlive\2026\bin\windows"
VERAPDF = r"D:\tools\verapdf\verapdf.bat"
FINAL_PDF_NAME = "Харченко_Ім-25_КР_2026.pdf"
# Permanent sentences of the declaration form (REG-64): they cover «і» and «ї».
DEFAULT_REFERENCES = [
    "розумію і підтримую політику Криворізького державного педагогічного університету "
    "з академічної доброчесності",
]

_ERROR_RX = re.compile(r"^(?:! .*|[^\s:]+\.(?:tex|sty|cls|cfg|def|ltx|bbl|aux|toc):\d+: .*)$", re.M)
_UNDEF_REF_RX = re.compile(r"Reference [`']([^']*)' on page \S+ undefined")
_UNDEF_CITE_RX = re.compile(r"Citation [`']([^']*)' on page \S+ undefined")
_LOST_RX = re.compile(r"^Missing character: .*$", re.M)
_OVERFULL_RX = re.compile(r"^Overfull \\hbox \(([\d.]+)pt too wide\)", re.M)
_PAGES_RX = re.compile(r"Output written on .*?\((\d+) pages?")
_BLG_RX = re.compile(r"^\[\d+\] \S+> (WARN|ERROR) - (.*)$", re.M)


def parse_log(text):
    overfull = [float(v) for v in _OVERFULL_RX.findall(text)]
    pages = _PAGES_RX.search(text)
    return {
        "errors": [m.group(0).strip() for m in _ERROR_RX.finditer(text)],
        "undefined_references": sorted(set(_UNDEF_REF_RX.findall(text))),
        "undefined_citations": sorted(set(_UNDEF_CITE_RX.findall(text))),
        "undefined_references_warning": "There were undefined references" in text,
        "lost_characters": [m.group(0).strip() for m in _LOST_RX.finditer(text)],
        "overfull_total": len(overfull),
        "overfull_over_1pt": [v for v in overfull if v > 1.0],
        "rerun_needed": bool(re.search(r"Rerun to get|Label\(s\) may have changed", text)),
        "pages": int(pages.group(1)) if pages else None,
    }


def parse_blg(text):
    out = {"warnings": [], "errors": []}
    for level, msg in _BLG_RX.findall(text):
        out["warnings" if level == "WARN" else "errors"].append(msg.strip())
    return out


def problems(report, final=False):
    """Human-readable list of problems; empty means the build is clean."""
    found = []
    if report.get("latexmk_exit") not in (0, None):
        found.append(f"latexmk exit code {report['latexmk_exit']}")
    log = report.get("log") or {}
    found += [f"error: {e}" for e in log.get("errors", [])]
    found += [f"undefined reference: {k}" for k in log.get("undefined_references", [])]
    found += [f"undefined citation: {k}" for k in log.get("undefined_citations", [])]
    if log.get("undefined_references_warning") and not (log.get("undefined_references")
                                                        or log.get("undefined_citations")):
        found.append("undefined references (LaTeX warning)")
    found += [f"lost character: {c}" for c in log.get("lost_characters", [])]
    if log.get("rerun_needed"):
        found.append("rerun needed (labels may have changed)")
    if final and log.get("overfull_over_1pt"):
        found.append(f"overfull \\hbox > 1pt: {len(log['overfull_over_1pt'])}")
    biber = report.get("biber") or {}
    found += [f"biber error: {m}" for m in biber.get("errors", [])]
    found += [f"biber warning: {m}" for m in biber.get("warnings", [])]
    if report.get("pdfa") is False:
        found.append("veraPDF: not PDF/A-2b compliant")
    for ref, ok in (report.get("text_layer") or {}).items():
        if not ok:
            found.append(f"text layer: reference not found: {ref}")
    return found


def write_report(report, path=BUILD / "report.json"):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def tex_exe(name, tex_bin=TEX_BIN, search_path=None):
    """Full path of a TeX tool: TeX Live's bin dir first, then PATH.

    Needed on Windows, where CreateProcess resolves the program from the parent's PATH,
    not from the env passed to subprocess (same approach as scripts/setup/tex_smoke/run_smoke.py).
    """
    path = tex_bin + os.pathsep + (os.environ.get("PATH", "") if search_path is None else search_path)
    exe = shutil.which(name, path=path)
    if exe is None:
        raise FileNotFoundError(f"{name} not found in {tex_bin} or PATH")
    return exe


def latexmk_command(latexmk, final=False):
    # -g: always run, otherwise latexmk skips the build when only the mode (pretex) changed.
    cmd = [latexmk, "-g", "-lualatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error"]
    if final:
        cmd.append(r"-usepretex=\def\thesisfinal{}")
    cmd.append("main.tex")
    return cmd


def _env():
    env = dict(os.environ)
    env["PATH"] = TEX_BIN + os.pathsep + env.get("PATH", "")
    return env


def run_latexmk(final=False):
    proc = subprocess.run(latexmk_command(tex_exe("latexmk"), final), cwd=THESIS, env=_env(),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    (BUILD).mkdir(exist_ok=True)
    (BUILD / "latexmk-output.txt").write_text(proc.stdout + proc.stderr, encoding="utf-8")
    return proc.returncode


def verapdf_passed(stdout):
    lines = [ln.strip() for ln in stdout.splitlines()]
    return any(ln.startswith("PASS ") for ln in lines) and not any(ln.startswith("FAIL ") for ln in lines)


def run_verapdf(pdf, verapdf=VERAPDF):
    proc = subprocess.run([verapdf, "--flavour", "2b", "--format", "text", str(pdf)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    return verapdf_passed(proc.stdout), proc.stdout[-3000:]


def _norm(text):
    text = text.replace("\x0c", " ")
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # soft hyphenation at line ends
    return re.sub(r"\s+", " ", text).strip()


def text_roundtrip_ok(extracted, expected):
    return _norm(expected) in _norm(extracted)


def pdf_text(pdf):
    import pymupdf
    with pymupdf.open(pdf) as doc:
        return "".join(page.get_text() for page in doc)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--final", action="store_true", help="final mode: \\stub is an error, overfull > 1pt fails")
    ap.add_argument("--validate", action="store_true", help="veraPDF PDF/A-2b and text-layer round trip")
    ap.add_argument("--skip-build", action="store_true", help="only parse logs / validate the existing build")
    ap.add_argument("--reference", action="append", default=[], help="extra text-layer reference sentence")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    report = {"final": a.final, "latexmk_exit": None}
    if not a.skip_build:
        report["latexmk_exit"] = run_latexmk(a.final)
    log, blg, pdf = BUILD / "main.log", BUILD / "main.blg", BUILD / "main.pdf"
    report["log"] = parse_log(log.read_text(encoding="utf-8", errors="replace")) if log.exists() else {}
    report["biber"] = parse_blg(blg.read_text(encoding="utf-8", errors="replace")) if blg.exists() else {}
    if pdf.exists() and report["latexmk_exit"] in (0, None):
        target = THESIS / FINAL_PDF_NAME
        shutil.copyfile(pdf, target)
        report["pdf"] = str(target.relative_to(ROOT))
        if a.validate:
            report["pdfa"], report["verapdf_out"] = run_verapdf(pdf)
            text = pdf_text(pdf)
            report["text_layer"] = {ref: text_roundtrip_ok(text, ref) for ref in DEFAULT_REFERENCES + a.reference}
    elif not pdf.exists():
        report["pdf"] = None
    report["problems"] = problems(report, a.final)
    if report.get("pdf") is None:
        report["problems"].append("no PDF produced")
    path = write_report(report)

    lg = report["log"]
    print(f"latexmk exit={report['latexmk_exit']} pages={lg.get('pages')} "
          f"overfull>1pt={len(lg.get('overfull_over_1pt', []))} report={path.relative_to(ROOT)}")
    if a.validate:
        print(f"PDF/A-2b={report.get('pdfa')} text_layer={report.get('text_layer')}")
    for p in report["problems"]:
        print("  PROBLEM:", p)
    return 1 if report["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
