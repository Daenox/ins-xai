"""Checks 5 (numbers), 14 (AI disclosure), 15 (traceability, claims ledger), 16 (overlap, stub)."""
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from .core import Finding, finalize, skip
from . import tex, text_checks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spec"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "logs"))
import gen_macros  # noqa: E402

AI_FIELDS = ("ts", "actor", "model", "effort", "kind", "inputs", "outputs", "commit", "human_review")


# ---------------------------------------------------------------------------------------------
# Check 5: generated numbers are current; no literal key numbers in the summary sections
# ---------------------------------------------------------------------------------------------
def _diff(old, new):
    o, n = set(old.splitlines()), set(new.splitlines())
    return [f"- {x}" for x in sorted(o - n)] + [f"+ {x}" for x in sorted(n - o)]


def macro_drift(ctx):
    f = []
    out = ctx.thesis / "generated" / "macros.tex"
    try:
        new = gen_macros.render(gen_macros.collect(ctx.root))
    except Exception as e:  # noqa: BLE001 - any failure to regenerate is a finding
        return [Finding("fail", f"gen_macros.py cannot regenerate the macros: {e}")]
    old = out.read_text(encoding="utf-8") if out.exists() else ""
    if old != new:
        f.append(Finding("fail", "generated/macros.tex is out of date (run python scripts/thesis/gen_macros.py): "
                         + "; ".join(_diff(old, new)[:8]), ctx.rel(out)))
    sim = ctx.root / "scripts" / "sim" / "simulate_learners.py"
    if (ctx.thesis / "generated" / "sim_macros.tex").exists() and sim.exists():
        p = subprocess.run([sys.executable, str(sim), "--check"], cwd=ctx.root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if p.returncode != 0:
            f.append(Finding("fail", f"simulate_learners.py --check: drift ({(p.stdout + p.stderr).strip()[-200:]})"))
    else:
        f.append(Finding("info", "sim_macros: producer or file absent, not checked"))
    rep = ctx.root / "scripts" / "delphi" / "report_tex.py"
    cur = ctx.thesis / "generated" / "delphi_macros.tex"
    if cur.exists() and rep.exists():
        with tempfile.TemporaryDirectory() as tmp:
            tmp_out = Path(tmp) / "delphi_macros.tex"
            p = subprocess.run([sys.executable, str(rep), "--out", str(tmp_out)], cwd=ctx.root,
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            if p.returncode != 0 or not tmp_out.exists():
                f.append(Finding("info", "delphi_macros: report_tex.py could not regenerate (no analysis yet)"))
            elif tmp_out.read_text(encoding="utf-8") != cur.read_text(encoding="utf-8"):
                f.append(Finding("fail", "generated/delphi_macros.tex is out of date (run scripts/delphi/report_tex.py)",
                                 ctx.rel(cur)))
    else:
        f.append(Finding("info", "delphi_macros: file absent, not checked"))
    f += delphi_objects_drift(ctx)
    return f


# the producers of my_thesis/generated/delphi/*.tex (plan 2026-12-01, Tasks 4 and 5); each has --check
DELPHI_PRODUCERS = ("report_tables.py", "report_app.py")
PRODUCER_TIMEOUT = 900


def delphi_objects_drift(ctx):
    """Run every generated/delphi producer with --check; a non-zero exit means the objects are out of date.

    A producer that does not exist yet is `expected` (its objects cannot be checked), never a crash.
    The sentinel key (plan GC3; review m12) is used only when the caller opts in: `ctx.sentinel_key`, set by
    check_thesis.py --sentinel-key PATH. Its path is passed on to report_app.py --key; this module never opens
    it. Without it report_app.py --check runs without --key (and skips the sentinel-text table)."""
    f = []
    key = getattr(ctx, "sentinel_key", None)
    if key and not Path(key).exists():
        return [Finding("fail", f"generated/delphi: sentinel key {key} (--sentinel-key) does not exist; "
                                "the producers were not run")]
    for name in DELPHI_PRODUCERS:
        script = ctx.root / "scripts" / "delphi" / name
        if not script.exists():
            f.append(Finding("expected", f"generated/delphi: producer scripts/delphi/{name} not found, its objects "
                                         "are not checked"))
            continue
        cmd = [sys.executable, str(script), "--root", str(ctx.root), "--check"]
        if name == "report_app.py" and key:
            cmd += ["--key", str(key)]
        try:
            p = subprocess.run(cmd, cwd=ctx.root, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=PRODUCER_TIMEOUT)
        except subprocess.TimeoutExpired:
            f.append(Finding("fail", f"generated/delphi out of date or unverifiable: {name} --check timed out"))
            continue
        if p.returncode != 0:
            tail = (p.stdout + p.stderr).strip()[-300:]
            f.append(Finding("fail", f"generated/delphi out of date ({name} --check exit {p.returncode}; rerun "
                                     f"python scripts/delphi/{name}): {tail}"))
    return f


def check_numbers(ctx):
    f = text_checks.check_numbers_literal(ctx)
    if ctx.run_producers and not ctx.section:
        f += macro_drift(ctx)
    else:
        f.append(Finding("info", "generated-macro drift not checked (--no-producers or --section)"))
    return finalize("C05", "Numbers", f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 14: AI-use disclosure (law Art. 8 ч. 4; AI policy; framing § 3.14)
# ---------------------------------------------------------------------------------------------
def generated_targets(ctx):
    """[(unit, path)] of generated .tex files named in sections.yaml (components and appendices)."""
    out = []
    for u in ctx.units:
        spec = u["spec"]
        gens = [c.get("generated") for c in spec.get("components") or []] + [spec.get("generated")]
        for g in gens:
            if isinstance(g, str) and g.endswith(".tex"):
                out.append((u, ctx.root / g))
    return out


def author_approval(ctx):
    """The author must approve every log entry (docs/logs/ai-use-approvals.jsonl, scripts/logs/author_review.py):
    unapproved entries are `expected` — a warning in draft mode, a failure in final mode."""
    import author_review
    approvals = ctx.root / "docs" / "logs" / "ai-use-approvals.jsonl"
    try:
        st = author_review.approval_state(ctx.root / "docs" / "logs" / "ai-use", approvals)
    except ValueError as e:
        return [Finding("fail", f"AI-use approvals: {e}", ctx.rel(approvals))]
    if st["unapproved"]:
        return [Finding("expected", f"AI-use log: {len(st['unapproved'])} of {st['total']} entries not yet approved "
                                    "by the author (python scripts/logs/author_review.py status)")]
    return [Finding("info", f"AI-use log: all {st['total']} entries approved by the author")]


def check_ai(ctx):
    f = []
    logs = sorted((ctx.root / "docs" / "logs" / "ai-use").glob("*.jsonl"))
    total = 0
    for p in logs:
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            total += 1
            try:
                rec = json.loads(line)
            except ValueError:
                f.append(Finding("fail", "AI-use log: line is not JSON", ctx.rel(p), i))
                continue
            if not isinstance(rec, dict):
                f.append(Finding("fail", "AI-use log: line is not a JSON object", ctx.rel(p), i))
                continue
            missing = [k for k in AI_FIELDS if k not in rec]
            if missing:
                f.append(Finding("expected", f"AI-use log: missing fields {', '.join(missing)}", ctx.rel(p), i))
    if total == 0:
        f.append(Finding("fail", "AI-use log docs/logs/ai-use/*.jsonl is empty"))
    elif not any(x.level == "fail" for x in f):
        f += author_approval(ctx)
    for u, path in generated_targets(ctx):
        if not path.exists() or not path.read_text(encoding="utf-8").strip():
            f.append(Finding("expected", f"{ctx.rel(path)} (generated from the AI-use log) does not exist yet",
                             ctx.rel(u["file"])))
        elif path.resolve() not in {p.resolve() for p in ctx.unit_files(u)}:
            f.append(Finding("expected", f"{u['id']} does not \\input {ctx.rel(path)}", ctx.rel(u["file"])))
    f.append(Finding("info", f"{total} AI-use log entries in {len(logs)} files"))
    return finalize("C14", "AI disclosure", f, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 15: traceability and the claims ledger (reuses scripts/spec/check_claims.py)
# ---------------------------------------------------------------------------------------------
def claims_problems(root):
    import check_claims
    return check_claims.check(root)


TT_CSV = Path("docs") / "specs" / "delphi-thesis-statements.csv"
DEVIATIONS = Path("materials") / "delphi" / "deviations.md"
RUN_LOG = Path("materials") / "delphi" / "run-log.md"
DELPHI_APP = "app:delphi"
TT_MARKER_RX = re.compile(r"(?<!\\)%\s*TT:\s*([^\n]*)")
DEV_RX = re.compile(r"(?<![\w-])DEV-(\d+)(?!\d)")
INTERP_RX = re.compile(r"(?<![\w-])A-(\d+)(?![\d-])")
# a range names both ends with the prefix (review m1): «A-01…A-27», «A-01\,\ldots\,A-27», «A-01--A-27»,
# «A-01–A-27» (after the TeX spacing is normalised); «A-05 — 12 учасників» is A-05 alone
RANGE_DASH = r"(?:…|\.\.\.|\\ldots|\\dots|\\textendash|–|—|-{1,3})"
# Cyrillic letters that look like Latin ones (review m3): «А-28», «ТТ-5», «DЕV-01» typed on a Ukrainian layout
HOMOGLYPHS = str.maketrans("АВЕКМНОРСТХаеорсх", "ABEKMHOPCTXaeopcx")
CYRILLIC_RX = re.compile(r"[А-ЯЁЄІЇҐа-яёєіїґ]")


def _latin(text):
    return text.translate(HOMOGLYPHS)


def _unit_for_label(ctx, label):
    for u in ctx.units:
        labs = [u["label"]] if u["part"] == "appendix" else (u["spec"].get("labels") or [])
        if label in labs:
            return u
    return None


def _marker_ids(text):
    """(Latin IDs, IDs written with Cyrillic look-alikes) of the «% TT: …» markers in raw source text."""
    latin, cyr = set(), set()
    for m in TT_MARKER_RX.finditer(text):
        latin.update(x for x in re.split(r"[\s,;]+", m.group(1).strip()) if x)
    for line in text.splitlines():
        if CYRILLIC_RX.search(line):
            for m in TT_MARKER_RX.finditer(_latin(line)):
                cyr.update(x for x in re.split(r"[\s,;]+", m.group(1).strip()) if x)
    return latin, cyr - latin


def tt_findings(ctx):
    """Every row of the thesis-statement table has a `% TT: <id>` marker in EVERY one of its targets
    (review M2: F-P2-1 must be disclosed in both 2.1 and 3.3). A target is a `sec:` or `app:` label of
    sections.yaml; its files are the unit's file and the files it \\input-s."""
    path = ctx.root / TT_CSV
    f = []
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for i, row in enumerate(rows, 2):
        tt = (row.get("tt_id") or "").strip()
        if not tt:
            f.append(Finding("fail", "thesis-statement table: row without tt_id", ctx.rel(path), i))
            continue
        targets = [x.strip() for x in (row.get("targets") or "").split(";") if x.strip()]
        if not targets:
            f.append(Finding("fail", f"{tt}: no targets", ctx.rel(path), i))
            continue
        for lab in targets:
            u = _unit_for_label(ctx, lab)
            if u is None:
                f.append(Finding("fail", f"{tt}: target {lab} is not a label of sections.yaml", ctx.rel(path), i))
                continue
            latin, cyr = set(), set()
            for p in ctx.unit_files(u):
                a, b = _marker_ids(ctx.text(p) or "")
                latin |= a
                cyr |= b
            if tt in latin:
                continue
            hint = (f"; a marker for {tt} there is written with Cyrillic letters (ТТ/А…), write it in Latin"
                    if tt in cyr else "")
            f.append(Finding("expected", f"{tt}: no «% TT: {tt}» marker in target {lab} ({ctx.rel(u['file'])})"
                                         + hint, ctx.rel(path), i))
    f.append(Finding("info", f"thesis-statement table: {len(rows)} rows"))
    return f


def _disclosed(text, rx, prefix):
    """Numbers of the IDs named in `text`; a range «X-a…X-b» (both ends prefixed) is expanded."""
    t = re.sub(r"\\[,;: ]|~|\{\}", " ", text)
    nums = {int(m.group(1)) for m in rx.finditer(t)}
    p = re.escape(prefix)
    for m in re.finditer(rf"(?<![\w-]){p}-(\d+)\s*{RANGE_DASH}\s*{p}-(\d+)(?!\d)", t):
        a, b = int(m.group(1)), int(m.group(2))
        if a <= b:
            nums.update(range(a, b + 1))
    return nums


def disclosure_findings(ctx):
    """Every DEV-nn of deviations.md and every A-nn of the run log is named in the app:delphi appendix."""
    f = []
    sources = [(ctx.root / DEVIATIONS, DEV_RX, "DEV", "deviations"),
               (ctx.root / RUN_LOG, INTERP_RX, "A", "interpretations")]
    sources = [s for s in sources if s[0].exists()]
    if not sources:
        return f
    unit = _unit_for_label(ctx, DELPHI_APP)
    if unit is None or not unit["file"].exists():
        where = ctx.rel(unit["file"]) if unit else "sections.yaml"
        return [Finding("expected", f"{DELPHI_APP}: appendix file missing, deviations and interpretations not "
                                    "disclosed", where)]
    text = "\n".join(tex.strip_comments(ctx.text(p) or "") for p in ctx.unit_files(unit))
    for path, rx, prefix, what in sources:
        want = sorted({int(m.group(1)) for m in rx.finditer(path.read_text(encoding="utf-8"))})
        have = _disclosed(text, rx, prefix)
        missing = [n for n in want if n not in have]
        if not missing:
            continue
        cyr = _disclosed(_latin(text), rx, prefix) - have
        names = [f"{prefix}-{n:02d}" for n in missing]
        msg = f"{what} not disclosed in {DELPHI_APP} ({ctx.rel(path)}): " + ", ".join(names)
        homo = [f"{prefix}-{n:02d}" for n in missing if n in cyr]
        if homo:
            msg += (f"; written with Cyrillic letters in {DELPHI_APP} (use Latin {prefix}-nn): " + ", ".join(homo))
        f.append(Finding("expected", msg, ctx.rel(unit["file"])))
    return f


def check_traceability(ctx):
    cid, title = "C15", "Traceability and claims ledger"
    csv_path = ctx.root / "docs" / "specs" / "traceability.csv"
    delphi_inputs = [ctx.root / p for p in (TT_CSV, DEVIATIONS, RUN_LOG)]
    if not csv_path.exists() and not any(p.exists() for p in delphi_inputs):
        return skip(cid, title, "docs/specs/traceability.csv not found")
    f = []
    if (ctx.root / TT_CSV).exists():
        f += tt_findings(ctx)
    f += disclosure_findings(ctx)
    if not csv_path.exists():
        f.append(Finding("info", "docs/specs/traceability.csv not found: claims ledger and labels not checked"))
        return finalize(cid, title, f, ctx.mode)
    try:
        problems = claims_problems(ctx.root)
    except Exception as e:  # noqa: BLE001
        problems = [f"check_claims.py failed: {e}"]
    f += [Finding("fail", f"claims ledger / traceability: {p}") for p in problems]
    if ctx.aux is not None:
        have = ctx.aux_labels
        want = {}
        for u in ctx.units:
            labs = [u["label"]] if u["part"] == "appendix" else (u["spec"].get("labels") or [])
            for lab in labs:
                want.setdefault(lab, "sections.yaml")
        with open(csv_path, encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                for lab in (row.get("thesis_labels") or "").split(";"):
                    if lab.strip():
                        want.setdefault(lab.strip(), f"traceability.csv {row.get('claim_id', '')}")
        for lab, where in sorted(want.items()):
            if lab not in have:
                f.append(Finding("expected", f"label {lab} ({where}) is not defined in the thesis"))
    else:
        f.append(Finding("expected", "no build/main.aux: labels not checked"))
    return finalize(cid, title, f, ctx.mode)


def check_overlap(ctx):
    return finalize("C16", "Overlap", [Finding("warn", "overlap check not implemented (should; master-plan cut "
                                                       "list item 2): run the university similarity check")],
                    ctx.mode)


__all__ = ["check_numbers", "check_ai", "check_traceability", "check_overlap", "tex"]
