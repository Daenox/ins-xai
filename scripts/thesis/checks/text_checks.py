"""Checks on the running text: placeholders (3), literal numbers (5, part), typography (6), forbidden phrases (17)."""
import re

from .core import Finding, finalize, skip
from . import tex

# ---------------------------------------------------------------------------------------------
# Check 3: placeholders
# ---------------------------------------------------------------------------------------------
PLACEHOLDER_RX = [
    ("TODO", re.compile(r"\bTODO\b")),
    ("FIXME", re.compile(r"\bFIXME\b")),
    ("??", re.compile(r"\?\?")),
    ("[N]", re.compile(r"\[(?:N|\?+|X+|\.\.\.)\]")),
    ("lorem", re.compile(r"\blorem\b", re.I)),
]
PDF_PLACEHOLDER_RX = [("??", re.compile(r"\?\?")), ("[ЗАГЛУШКА]", re.compile(r"\[ЗАГЛУШКА\]")),
                      ("TODO", re.compile(r"\bTODO\b")), ("lorem", re.compile(r"\blorem\b", re.I))]


def placeholder_findings(text, rel):
    out = []
    src = tex.strip_comments(text)
    for s, _e in tex.stub_spans(src):
        out.append(Finding("fail", "\\stub{...} (заглушка)", rel, tex.line_no(src, s)))   # D51: fails in draft too
    masked = tex.blank(src, tex.env_spans(src, tex.CODE_ENVS) + tex.math_spans(src))
    for name, rx in PLACEHOLDER_RX:
        for m in rx.finditer(masked):
            out.append(Finding("expected", f"placeholder «{name}»", rel, tex.line_no(masked, m.start())))
    return out


def check_placeholders(ctx):
    cid, title = "C03", "Placeholders"
    findings = []
    for u in ctx.selected_units():
        t = ctx.text(u["file"])
        if t is not None:
            findings += placeholder_findings(t, ctx.rel(u["file"]))
    if ctx.mode == "final" and not ctx.section and ctx.pdf_path:
        import pymupdf
        with pymupdf.open(ctx.pdf_path) as doc:
            for i, page in enumerate(doc, 1):
                txt = page.get_text()
                for name, rx in PDF_PLACEHOLDER_RX:
                    if rx.search(txt):
                        findings.append(Finding("expected", f"PDF page {i}: «{name}» in the text layer",
                                                ctx.rel(ctx.pdf_path)))
    return finalize(cid, title, findings, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 5 (part): literal key numbers in the Вступ, анотації and висновки.
# NUMBER_ALLOWLIST is the single place that says which digits are legitimate there.
# ---------------------------------------------------------------------------------------------
NUMBER_SCOPE = ("sec:intro", "sec:abstract-uk", "sec:abstract-en", "sec:conclusions",
                "sec:ch1-concl", "sec:ch2-concl", "sec:ch3-concl")
NUMBER_ALLOWLIST = [
    ("grades «7–9 класи», «5-й клас»",
     re.compile(r"\b\d{1,2}(?:\s*[–-]\s*\d{1,2})?(?:-[а-яіїєґ]{1,3})?(?:\s|~)+клас", re.I)),
    ("ordinal «7-й», «2-го»", re.compile(r"\b\d{1,2}-(?:й|го|му|х|ми|м|ї|та|те)\b")),
    ("date «27.11.2026»", re.compile(r"\b\d{1,2}\.\d{1,2}\.(?:19|20)\d{2}\b")),
    ("document number «№ 4742-IX», «№~1556-р»", re.compile(r"№(?:\s|~)*[\dA-Za-zА-Яа-яІЇЄҐіїєґ/.\-–]+")),
    ("law number «4742-IX»", re.compile(r"\b\d+-[IVXLC]+\b")),
    ("EU act «(ЄС) 2016/679»", re.compile(r"\b\d{4}/\d+\b")),
    ("Standard code «9 ІФО 1.2.3-1»", re.compile(r"\b\d\s+ІФО\s+[\d.\-]+")),
    ("identifier family «E0–E5», «C11», «RQ-01», «P1–P8»",
     re.compile(r"\b[A-Z]{1,3}-?\d+(?:\s*[–-]\s*[A-Z]{0,3}-?\d+)?\b")),
    ("page or part reference «с. 23–37», «ст. 8 ч. 4», «п. 6»",
     re.compile(r"\b(?:с|ст|ч|п|розд|рис|табл)\.(?:\s|~)*\d+(?:[.,–-]\d+)*", re.I)),
    # last, so that the more specific patterns above see their years first
    ("year or year range «2026», «2021–2026 рр.»", re.compile(r"\b(?:19|20)\d{2}(?:\s*[–-]\s*(?:19|20)\d{2})?\b")),
]
NUMBER_RX = re.compile(r"\d+(?:[.,]\d+)?")


def literal_numbers(text, rel):
    """Digits left in running text after the allowlist; inside \\stub and macros they do not count."""
    plain = tex.detex(text)          # stubs, comments, maths, \ref/\cite/\label arguments removed
    for _why, rx in NUMBER_ALLOWLIST:
        plain = rx.sub(lambda m: " " * len(m.group(0)), plain)
    return [Finding("expected", f"literal number «{m.group(0)}» (use a generated macro)", rel,
                    tex.line_no(plain, m.start())) for m in NUMBER_RX.finditer(plain)]


# ---------------------------------------------------------------------------------------------
# Check 6: typography (style guide § 3, § 4, § 11; glossary § 11)
# ---------------------------------------------------------------------------------------------
CYR = "А-Яа-яІіЇїЄєҐґ"
LAT_HOMO = "AaBCcEeHIiKMOoPpTXxy"
HOMOGLYPH_RX = re.compile(rf"\b(?=[{CYR}{LAT_HOMO}]*[{CYR}])(?=[{CYR}{LAT_HOMO}]*[{LAT_HOMO}])[{CYR}{LAT_HOMO}]+\b")
TYPO_RULES = [
    ("straight quote \" (use «…» or „…“)", re.compile(r"\"")),
    ("TeX quotes `` '' or << >>", re.compile(r"``|''|<<|>>")),
    ("«(~» (no tie after a bracket)", re.compile(r"\(~")),
    ("«---» (use ~– , style guide § 3)", re.compile(r"---")),
    ("em dash «—» U+2014 (use «–» with ~ before it)", re.compile("\u2014")),
    ("« -- » between plain spaces (use ~– )", re.compile(r"(?<=[^\s~,]) -- ")),
    ("space before \\cite (use ~\\cite)", re.compile(r"(?<=[^\s~(\[{;])[ \t]*\n?[ \t]+\\(?:cite|parencite)\b|(?<=[^\s~(\[{;])\n\\(?:cite|parencite)\b")),
    ("decimal point (use a decimal comma)", re.compile(r"(?<![\w.,/:{\[=-])\d{1,3}\.\d+(?![\w.,/-])")),   # not TeX arguments {1.15}
    ("space before \\% (write «95\\%»)", re.compile(r"\d(?:\s|~|\\,)+\\%")),
    ("apostrophe ' or ʼ in a Ukrainian word (use ’)", re.compile(rf"[{CYR}]['\u02bc][{CYR}]")),
    ("double space", re.compile(r"(?<=\S)  +(?=\S)")),
]
# Numbers after these are section/table/figure locators or versions, not decimals (style guide § 6.1);
# a capitalised Latin word before the number is a product name with its version («Claude 1.0», «Flask 3.1»);
# up to four earlier locators may stand between the keyword and the number («розд. 1.2, 2.3»).
DECIMAL_CONTEXT = re.compile(r"((?i:підрозділ|пункт|розділ|розд\.|табл\.|рис\.|дод\.|ІФО|версі|п\.|с\.|ст\.|v)"
                             r"|[A-Z][A-Za-z]+)\W{0,3}(?:\d+(?:\.\d+)*\W{1,3}){0,4}$")
AVOID_TERMS = [  # glossary § 11 (consolidated "terms to avoid"); spelling decisions D22
    ("байєсівськ", "баєсівськ… (D22)"), ("ВММ", "LLM (D22, glossary § 1.2)"),
    ("пояснювальн\\w* (?:штучн|ШІ)", "пояснюваний ШІ"), ("інтерпретабельн", "інтерпретованість"),
    ("контрастн\\w* поясн", "контрастивне пояснення"), ("контрфактуальн|контрфактн", "контрфактичне"),
    ("ґраундинг", "заземлення"), ("міскончепц", "хибне уявлення"), ("фідбек", "зворотний зв’язок"),
    ("являється|являє собою", "є, становить"), ("співпада", "збігатися"), ("слідуюч", "наступний"),
    ("на протязі", "протягом"), ("приймати участь|приймав\\w* участь", "брати участь"),
    ("в якості", "як"), ("в залежності від", "залежно від"), ("датасет", "набір даних"),
    ("імплементува", "реалізувати"), ("трасування знань", "відстеження знань"),
]


SRC_GLUED_RX = re.compile(r"%\s*src:[^\n]*?#\d+[A-Za-zЀ-ӿ]")


def typography_findings(text, rel):
    out = []
    src = tex.prose(text, fill="\x00")   # masked text becomes NUL, so it never looks like spaces
    # \texttt, \url, \href and \piton arguments are code or addresses, not prose;
    # \sysout{…} is the app's own output quoted verbatim (its UI strings keep their own typography)
    spans = []
    for name, n in (("texttt", 1), ("url", 1), ("href", 1), ("piton", 1), ("label", 1), ("ref", 1),
                    ("includegraphics", 1), ("input", 1), ("sysout", 1)):
        spans += [(s, e) for s, e, _a in tex.command_spans(src, name, n)]
    src = tex.blank(src, spans, "\x00")
    for m in HOMOGLYPH_RX.finditer(src):
        out.append(Finding("expected", f"Latin homoglyph inside a Cyrillic word «{m.group(0)}»", rel,
                           tex.line_no(src, m.start())))
    for what, rx in TYPO_RULES:
        for m in rx.finditer(src):
            if what.startswith("decimal point") and DECIMAL_CONTEXT.search(src[max(0, m.start() - 40):m.start()]):
                continue
            if what == "double space" and src[:m.start()].rsplit("\n", 1)[-1].strip() == "":
                continue
            out.append(Finding("expected", what, rel, tex.line_no(src, m.start())))
    # comments are masked in prose(), so this rule reads the raw text: a word glued to the row number of
    # «% src: key#row» means a missing line break hid the next sentence inside the comment
    for m in SRC_GLUED_RX.finditer(text):
        out.append(Finding("expected", "text glued to a «% src» row number (missing line break hides it)", rel,
                           tex.line_no(text, m.start())))
    plain = tex.detex(text)
    for pat, use in AVOID_TERMS:
        for m in re.finditer(r"(?i)\b(?:" + pat + ")", plain):
            out.append(Finding("expected", f"term to avoid «{m.group(0)}» → {use}", rel,
                               tex.line_no(plain, m.start())))
    return out


def check_typography(ctx):
    findings = []
    for u in ctx.selected_units():
        t = ctx.text(u["file"])
        if t is not None:
            findings += typography_findings(t, ctx.rel(u["file"]))
    return finalize("C06", "Typography", findings, ctx.mode)


# ---------------------------------------------------------------------------------------------
# Check 17: forbidden phrases (sections.yaml forbidden_phrases; claims ledger rule 7)
# ---------------------------------------------------------------------------------------------
SUMMARY_LABELS = ("sec:intro", "sec:abstract-uk", "sec:abstract-en", "sec:ch1-concl", "sec:ch2-concl",
                  "sec:ch3-concl", "sec:conclusions")


def normalise(s):
    s = s.lower().replace("'", "’").replace("\u02bc", "’")
    return re.sub(r"\s+", " ", s).strip()


def _plain_keep_cites(s):
    """Strip LaTeX for matching (sections.yaml order: the cite flag is taken before this)."""
    s = tex.blank(s, tex.stub_spans(s))
    s = tex.CITE_RX.sub(" ", s)
    for name in ("label", "ref", "eqref", "input"):
        s = tex.blank(s, [(a, b) for a, b, _x in tex.command_spans(s, name, 1)])
    s = re.sub(r"\\([%&_#$])", r"\1", s)
    s = re.sub(r"\\[A-Za-z@]+\*?|[{}~]", " ", s)
    return normalise(s)


def _units_for_forbidden(ctx):
    out = []
    for u in ctx.selected_units():
        t = ctx.text(u["file"])
        if t is None:
            continue
        src = tex.prose(t, drop_stubs=False)
        pars = []
        for poff, par in tex.paragraphs(src):
            sents = []
            for soff, sent in tex.sentences(par):
                sents.append((poff + soff, bool(tex.CITE_RX.search(sent)), _plain_keep_cites(sent)))
            pars.append((poff, bool(tex.CITE_RX.search(par)), _plain_keep_cites(par), sents))
        out.append((u, src, pars))
    return out


def _match_entry(entry, label, part, pars, src, rel, findings, entry_id):
    scope = entry.get("scope")
    if scope is not None:
        if label not in scope:
            return
    elif part not in ("front", "main"):
        return
    # «expected»: a warning in draft, a failure in final (core.effective_level), e.g. FP-27 (D51)
    level = {"error": "fail", "warn": "warn", "expected": "expected"}.get(entry.get("level", "error"), "fail")
    exempt = label in (entry.get("exempt") or [])
    rx = re.compile(entry["pattern"], re.I)
    near = [re.compile(n, re.I) for n in entry.get("near", [])]
    for poff, pcite, ptext, sents in pars:
        units = [(poff, pcite, ptext)] if entry.get("context") == "paragraph" else sents
        for off, cited, text in units:
            for m in rx.finditer(text):
                if entry.get("type") == "require_near":
                    ctx_text = ptext if entry.get("context") == "paragraph" else text
                    if any(n.search(ctx_text) for n in near):
                        continue
                lv = level
                if lv == "fail" and (exempt or (entry.get("exempt_if_cited") and cited)):
                    lv = "warn"
                findings.append(Finding(lv, f"{entry_id}: «{m.group(0)}» — {entry.get('why', '')}".strip(),
                                        rel, tex.line_no(src, off)))


def ledger_wordings(ctx):
    """[(claim id, [labels], wording)] from docs/specs/claims-ledger.md (rule 7)."""
    p = ctx.root / "docs" / "specs" / "claims-ledger.md"
    if not p.exists():
        return []
    out = []
    for block in re.split(r"^### ", p.read_text(encoding="utf-8"), flags=re.M)[1:]:
        cid = block.split(" ", 1)[0]
        labels = re.search(r"^- \*\*Thesis labels:\*\* (.*)$", block, re.M)
        labs = [x.strip() for x in labels.group(1).split(",")] if labels else []
        forb = re.search(r"^- \*\*Forbidden wordings \(UA\):\*\*\n((?:  - .*\n)+)", block, re.M)
        for line in (forb.group(1).splitlines() if forb else []):
            out.append((cid, labs, line[4:].strip()))
    return out


def check_forbidden(ctx):
    fp = ctx.spec.get("forbidden_phrases") or {}
    findings = []
    ledger = ledger_wordings(ctx)
    for u, src, pars in _units_for_forbidden(ctx):
        rel = ctx.rel(u["file"])
        for e in fp.get("global", []):
            _match_entry(e, u["label"], u["part"], pars, src, rel, findings, e.get("id", "FP"))
        for i, e in enumerate(u["spec"].get("forbidden_phrases") or [], 1):
            e = dict(e, scope=[u["label"]])
            _match_entry(e, u["label"], u["part"], pars, src, rel, findings, f"{u['id']}#{i}")
        for cid, labels, wording in ledger:
            if u["label"] in labels or u["label"] in SUMMARY_LABELS:
                pat = r"\b" + r"\s+".join(re.escape(normalise(w)) for w in wording.split()) + r"\b"
                e = {"pattern": pat, "level": "error", "scope": [u["label"]], "exempt_if_cited": True,
                     "why": f"claims ledger {cid} forbidden wording"}
                _match_entry(e, u["label"], u["part"], pars, src, rel, findings, f"{cid}-ledger")
    return finalize("C17", "Forbidden phrases", findings, ctx.mode)


def check_numbers_literal(ctx):
    """Literal digits in the summary sections (part of check 5)."""
    findings = []
    for u in ctx.selected_units():
        if u["label"] in NUMBER_SCOPE:
            t = ctx.text(u["file"])
            if t is not None:
                findings += literal_numbers(t, ctx.rel(u["file"]))
    return findings


__all__ = ["check_placeholders", "check_typography", "check_forbidden", "check_numbers_literal",
           "literal_numbers", "typography_findings", "placeholder_findings", "skip"]
