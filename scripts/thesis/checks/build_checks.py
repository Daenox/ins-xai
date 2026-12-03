"""Check 1 (build log) and check 11 (PDF). Log parsing reuses scripts/thesis/build_thesis.py."""
import re
import subprocess
import sys
from pathlib import Path

from .core import Finding, finalize

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_thesis  # noqa: E402

FINAL_PDF_NAME = build_thesis.FINAL_PDF_NAME
NO_PATTERNS_RX = re.compile(r"No hyphenation patterns were preloaded for\s+(?:\(babel\)\s+)?the language\s+`?ukrainian",
                            re.I)


def run_build(ctx):
    """Draft build (no --final): stubs and overfull boxes are judged by the checks, per mode."""
    proc = subprocess.run([sys.executable, str(ctx.root / "scripts" / "thesis" / "build_thesis.py")],
                          cwd=ctx.root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout[-3000:] + proc.stderr[-2000:]


def check_build(ctx, build_exit=None, build_out=""):
    cid, title = "C01", "Build"
    log_rel = ctx.rel(ctx.build / "main.log")
    if ctx.log is None:
        return finalize(cid, title, [Finding("fail", "no build log (my_thesis/build/main.log)")], ctx.mode)
    f = []
    if build_exit not in (0, None):
        f.append(Finding("fail", f"build_thesis.py exit code {build_exit}: {build_out.strip()[-300:]}"))
    log = build_thesis.parse_log(ctx.log)
    f += [Finding("fail", f"LaTeX error: {e}", log_rel) for e in log["errors"]]
    f += [Finding("fail", f"undefined reference: {k}", log_rel) for k in log["undefined_references"]]
    f += [Finding("fail", f"undefined citation: {k}", log_rel) for k in log["undefined_citations"]]
    if log["undefined_references_warning"] and not (log["undefined_references"] or log["undefined_citations"]):
        f.append(Finding("fail", "LaTeX: there were undefined references", log_rel))
    f += [Finding("fail", f"lost character: {c}", log_rel) for c in log["lost_characters"]]
    if log["rerun_needed"]:
        f.append(Finding("fail", "labels may have changed (rerun needed)", log_rel))
    if log["overfull_over_1pt"]:
        f.append(Finding("expected", f"overfull \\hbox > 1 pt: {len(log['overfull_over_1pt'])} "
                                     f"(max {max(log['overfull_over_1pt']):.1f} pt)", log_rel))
    if "\\l@ukrainian=" not in ctx.log or NO_PATTERNS_RX.search(ctx.log):
        f.append(Finding("fail", "Ukrainian hyphenation patterns not loaded", log_rel))
    blg = ctx.build / "main.blg"
    if blg.exists():
        b = build_thesis.parse_blg(blg.read_text(encoding="utf-8", errors="replace"))
        f += [Finding("fail", f"biber error: {m}", ctx.rel(blg)) for m in b["errors"]]
        f += [Finding("expected", f"biber warning: {m}", ctx.rel(blg)) for m in b["warnings"]]
    if log["pages"]:
        f.append(Finding("info", f"{log['pages']} pages"))
    return finalize(cid, title, f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 11: PDF
# ---------------------------------------------------------------------------------------------
def page_texts(pdf):
    import pymupdf
    with pymupdf.open(pdf) as doc:
        return [p.get_text() for p in doc]


def pdf_fonts(pdf):
    """[(page number, font name, embedded?)]."""
    import pymupdf
    out, seen = [], set()
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc, 1):
            for xref, ext, _type, basefont, *_rest in page.get_fonts(full=True):
                if xref in seen:
                    continue
                seen.add(xref)
                out.append((i, basefont, ext not in ("n/a", "")))
    return out


def xmp(pdf):
    import pymupdf
    with pymupdf.open(pdf) as doc:
        return doc.get_xml_metadata() or ""


def run_verapdf(pdf, exe):
    return build_thesis.run_verapdf(pdf, exe)


def check_pdf(ctx):
    cid, title = "C11", "PDF"
    pdf = ctx.pdf_path
    if pdf is None:
        return finalize(cid, title, [Finding("fail", "no PDF (my_thesis/build/main.pdf)")], ctx.mode)
    rel = ctx.rel(pdf)
    f = []
    meta = xmp(pdf)
    part = re.search(r"pdfaid:part(?:>|=\")\s*(\d)", meta)
    conf = re.search(r"pdfaid:conformance(?:>|=\")\s*([ABUabu])", meta)
    if not part or not conf:
        f.append(Finding("fail", "no pdfaid:part / pdfaid:conformance in the XMP metadata (not PDF/A)", rel))
    elif (part.group(1), conf.group(1).upper()) != ("2", "B"):
        f.append(Finding("fail", f"PDF/A-{part.group(1)}{conf.group(1)} declared, PDF/A-2b expected", rel))
    for page, name, embedded in pdf_fonts(pdf):
        if not embedded:
            f.append(Finding("fail", f"font not embedded: {name} (first on page {page})", rel))
    texts = page_texts(pdf)
    whole = "".join(texts)
    for i, t in enumerate(texts, 1):
        if "�" in t:
            f.append(Finding("fail", f"U+FFFD (replacement character) in the text layer, page {i}", rel))
    for ref in build_thesis.DEFAULT_REFERENCES:
        if not build_thesis.text_roundtrip_ok(whole, ref):
            f.append(Finding("fail", f"text layer: reference sentence not found: «{ref[:60]}…»", rel))
    final = ctx.thesis / FINAL_PDF_NAME
    if not final.exists():
        f.append(Finding("fail", f"final file {FINAL_PDF_NAME} missing (REG-73; build_thesis.py copies it)"))
    elif final.stat().st_size != pdf.stat().st_size:
        f.append(Finding("expected", f"{FINAL_PDF_NAME} differs from build/main.pdf (stale copy)"))
    f.append(Finding("info", f"{len(texts)} pages"))
    if ctx.verapdf:
        try:
            ok, out = run_verapdf(pdf, ctx.verapdf)
        except OSError as e:
            ok, out = False, str(e)
        if not ok:
            f.append(Finding("fail", f"veraPDF: not PDF/A-2b compliant ({out.strip()[-200:]})", rel))
    else:
        f.append(Finding("info", "veraPDF not run"))
    return finalize(cid, title, f, ctx.mode)
