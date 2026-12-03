"""Generate the data parts of four thesis appendices (app:errors, app:traceability, app:ai-use).

Usage:  python scripts/thesis/gen_appendices.py [--root DIR] [--check]

Outputs (my_thesis/generated/), each starting with «% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.»:
  app_errors.tex         longtable tab:errors-catalogue: the misconception catalogue of
                         Project/content/curriculum.json (loaded and validated by Project/content.py) joined with
                         the detector registry of Project/misconceptions.py (docstring summary, evidence keys parsed
                         from the detector's source); \\cite only for keys with a verified meta.json and notes.md,
                         each with a «% src: key#row» comment (rows: SRC_ROWS below, copied from tab:detectors in
                         my_thesis/chapters/ch2/s2-3.tex and the D-RS table of docs/state/lit-novice.md);
  app_traceability.tex   longtable tab:traceability from docs/specs/traceability.csv; thesis labels become \\ref
                         only if a \\label exists in my_thesis/**/*.tex (otherwise they are marked with «*»);
  ai_use_appendix.tex    the AI-use declaration (form of Додаток 1 to the KDPU AI policy) with aggregated tables
                         from docs/logs/ai-use/*.jsonl. The name follows sections.yaml (`generated:` of app:ai-use),
                         which check C14 of check_thesis.py reads. Only counts and repository areas are printed:
                         never the free text of `inputs` / `outputs` (no personal data, no e-mail addresses).
                         An entry counts as approved by the author ONLY if its sha256 is in
                         docs/logs/ai-use-approvals.jsonl (scripts/logs/author_review.py; --approvals overrides);
                         the human_review text never does. Only when every entry is approved do both AI-use texts
                         print the approval sentence of D54 (8); otherwise they omit it and emit \\kdpuaipending{n}
                         (kdpu-master.sty: nothing in draft, an error in final). No \\stub, no review breakdown;
  ai_use_intro.tex       the Вступ paragraph «Використання технологій штучного інтелекту» (sections.yaml: intro,
                         component 13, `generated:`) from the same log: tools (Claude tiers), stages of the work,
                         the log and its review counts, the simulated Delphi panel, a pointer to app:ai-use.

Deterministic: everything is sorted, no timestamps. --check writes nothing and exits 1 if a file is stale.
"""
import argparse
import ast
import csv
import inspect
import io
import json
import re
import sys
import textwrap
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BS = chr(92)
NL = BS + BS                       # TeX row end
COMMAND = "python scripts/thesis/gen_appendices.py"
OUTPUTS = {"errors": "app_errors.tex", "traceability": "app_traceability.tex", "ai_use": "ai_use_appendix.tex",
           "ai_intro": "ai_use_intro.tex"}
RAGGED = ">{" + BS + "raggedright" + BS + "arraybackslash}"


# --- TeX helpers -----------------------------------------------------------------------------

_ESC = {BS: BS + "textbackslash{}", "_": BS + "_", "%": BS + "%", "&": BS + "&", "#": BS + "#", "$": BS + "$",
        "{": BS + "{", "}": BS + "}", "~": BS + "textasciitilde{}", "^": BS + "textasciicircum{}"}


def tex_escape(s):
    """Escape TeX special characters; Unicode text («», ’, –) is kept."""
    return "".join(_ESC.get(ch, ch) for ch in str(s))


def prose(s):
    """Escaped running text with the style-guide dash: «a — b» -> «a~– b» (never an em dash)."""
    t = tex_escape(s)
    t = re.sub(r"\s+[—–]\s+", "~– ", t)
    return t.replace("—", "–")


def texttt(s, hyphen=False):
    """Monospace identifier with break points after «/» and «_» (and «-» if asked): long paths in narrow cells."""
    t = tex_escape(s)
    rx = r"(/|" + re.escape(BS) + r"_" + (r"|-" if hyphen else "") + r")(?=.)"
    t = re.sub(rx, lambda m: m.group(1) + BS + "allowbreak{}", t)
    return BS + "texttt{" + t + "}"


def header(note_lines):
    lines = ["% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.", f"% Команда: {COMMAND}"]
    return lines + [f"% {ln}" for ln in note_lines]


def thd(text):
    """A head cell: bold and centred (kdpu-master.sty, D51 item 12)."""
    return BS + "thd{" + text + "}"


def longtable_head(spec, caption, label, columns, ncols):
    """Longtable start: caption and label in the first head, the head row repeated after «Продовж. табл.».
    No \\needspace: kdpu-master.sty reserves room before every longtable (\\kdpultneed, D51 item 21)."""
    head = " & ".join(thd(c) for c in columns) + " " + NL + " " + BS + "hline"
    return [
            BS + "begin{longtable}{" + spec + "}",
            "  " + BS + "caption{" + caption + "}" + BS + "label{" + label + "}" + NL,
            "  " + BS + "hline", "  " + head, "  " + BS + "endfirsthead",
            "  " + BS + "tablecontinued{" + str(ncols) + "}", "  " + BS + "hline", "  " + head,
            "  " + BS + "endhead"]


def row(*cells, src=None):
    line = "  " + " & ".join(cells) + " " + NL + " " + BS + "hline"
    return line + (f" % src: {src}" if src else "")


def natural_key(s):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", s)]


# --- errors catalogue (app:errors) -----------------------------------------------------------

CLASS_ORDER = ("syntax", "runtime", "logic")
CLASS_UA = {"syntax": "синтаксична помилка", "runtime": "помилка виконання", "logic": "логічна помилка"}

# Rows of materials/sources/<key>/notes.md that support «key is a source of rule»: copied from the «% src:»
# comments of tab:detectors (my_thesis/chapters/ch2/s2-3.tex) and the D-RS table (docs/state/lit-novice.md);
# kohn2019#14–15 and qian2017#10 back the catalogue texts that name these keys.
SRC_ROWS = {
    ("M-ASSIGN-01", "radakovic2024"): "radakovic2024#5",
    ("M-ASSIGN-01", "altadmri2015"): "altadmri2015#4",
    ("M-ASSIGN-01", "qian2017"): "qian2017#3",
    ("M-IND-01", "kohn2019"): "kohn2019#7; kohn2019#8; kohn2019#9; kohn2019#11",
    ("M-SYN-01", "kohn2019"): "kohn2019#7; kohn2019#8; kohn2019#14; kohn2019#15",
    ("M-SYN-01", "altadmri2015"): "altadmri2015#5",
    ("M-SYN-01", "radakovic2024"): "radakovic2024#4",
    ("M-SYN-01", "denny2012"): "denny2012#3",
    ("M-NAME-01", "kohn2019"): "kohn2019#7; kohn2019#8; kohn2019#10",
    ("M-NAME-01", "denny2012"): "denny2012#3",
    ("M-INDEX-01", "ettles2018"): "ettles2018#7; ettles2018#10",
    ("M-RUN-01", "keuning2018"): "keuning2018#4",
    ("M-RUN-01", "kohn2019"): "kohn2019#8; kohn2019#16",
    ("M-RUN-01", "ettles2018"): "ettles2018#7",
    ("M-LOOPOUT-01", "qian2017"): "qian2017#8",
    ("M-LOOPOUT-01", "swidan2018"): "swidan2018#4",
    ("M-RANGE-01", "ettles2018"): "ettles2018#5; ettles2018#6; ettles2018#7",
    ("M-RANGE-01", "radakovic2024"): "radakovic2024#6; radakovic2024#7",
    ("M-RANGE-01", "qian2017"): "qian2017#8",
    ("M-BOUND-01", "qian2017"): "qian2017#9",
    ("M-BOUND-01", "radakovic2024"): "radakovic2024#7",
    ("M-ELIF-01", "ettles2018"): "ettles2018#8",
    ("M-IDXVAL-01", "duboulay1986"): "duboulay1986#7; duboulay1986#8",
    ("M-OUT-01", "keuning2018"): "keuning2018#2",
    ("M-OUT-01", "ettles2018"): "ettles2018#3; ettles2018#9",
    ("M-ACC-01", "qian2017"): "qian2017#10",
}

EVIDENCE_GLOSS = {
    "line": "рядок", "source_line": "текст рядка", "message": "повідомлення Python", "kind": "різновид помилки",
    "offset": "позиція в рядку", "hint_key": "ключ підказки", "test_index": "номер тесту", "name": "ім’я",
    "close_match": "схоже ім’я", "looks_like_text": "ознака тексту без лапок", "range_calls": "виклики range",
    "exception": "тип винятку", "timeout": "перевищення часу", "visible": "видимість тесту",
    "diff_class": "клас відмінності виводу", "lines": "рядки", "names": "імена змінних", "op": "оператор",
    "alt": "альтернативний оператор", "constant": "стала", "loop_line": "рядок циклу", "var": "змінна",
    "seq": "список", "shape": "форма межі", "shape_line": "рядок межі",
}

_RULE_PREFIX = re.compile(r"^M-[A-Z]+-\d{2}\s*(\(загальний\))?\s*:\s*")
_REF_PAREN = re.compile(r"\s*\((?:пор\.\s*)?[a-z][a-z-]*\d{4}[a-z]?#[^)]*\)")
_CAPS = re.compile(r"\b[А-ЯІЇЄҐ]{4,}\b")
_KEY = r"[a-z][a-z-]*\d{4}[a-z]?"
_KEY_IN_TEXT = re.compile(r"(?:\s*\((" + _KEY + r")\))|(?<![\w{\-])(" + _KEY + r")(?![\w}\-])")


def detector_summary(fn):
    """First paragraph of the detector's docstring, without the rule id, source rows and CAPS emphasis."""
    doc = inspect.getdoc(fn) or ""
    first = " ".join(doc.split("\n\n")[0].split())
    m = _RULE_PREFIX.match(first)
    if m:
        first = ("загальне правило: " if m.group(1) else "") + first[m.end():]
    first = _REF_PAREN.sub("", first)
    first = _CAPS.sub(lambda c: c.group(0).lower(), first)
    first = " ".join(first.split())
    return first if first.endswith((".", "?", "!")) else first + "."


def evidence_keys(fn):
    """String keys of every dict literal the detector returns, in source order, without repeats."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    returns = sorted((n for n in ast.walk(tree) if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict)),
                     key=lambda n: (n.lineno, n.col_offset))
    keys = []
    for r in returns:
        for k in r.value.keys:
            if isinstance(k, ast.Constant) and isinstance(k.value, str) and k.value not in keys:
                keys.append(k.value)
    return keys


def error_rows(data, detectors):
    """Catalogue entries joined with their detectors, ordered by error class, priority and id."""
    topic_order = [t["id"] for t in data["topics"]]
    topic_title = {t["id"]: t["title"] for t in data["topics"]}
    concepts = {c["id"]: c for c in data["concepts"]}
    rows = []
    for m in data["misconceptions"]:
        fn = detectors.get(m["id"])
        if fn is None:
            raise ValueError(f"{m['id']}: no detector in the registry")
        cs = [concepts[c] for c in m.get("concepts") or []]
        topics = sorted({c["topic"] for c in cs}, key=topic_order.index)
        rows.append({
            "id": m["id"], "title": m["title"], "error_class": m["error_class"], "priority": m["priority"],
            "teacher_note": m["teacher_note"], "student_hint": m["student_hint"],
            "sources": list(m.get("sources") or []), "design_assumption": m.get("design_assumption"),
            "function": fn.__name__, "summary": detector_summary(fn), "evidence": evidence_keys(fn),
            "topics": [topic_title[t] for t in topics],
            "refs": sorted({r for c in cs for r in c.get("curriculum_refs", [])}, key=natural_key),
        })
    return sorted(rows, key=lambda r: (CLASS_ORDER.index(r["error_class"]), r["priority"], r["id"]))


def verified_keys(sources_dir):
    """Keys whose meta.json says verified: true and that have a notes.md (citable, as the validator requires)."""
    out = set()
    for meta in sorted(Path(sources_dir).glob("*/meta.json")):
        try:
            ok = json.loads(meta.read_text(encoding="utf-8")).get("verified") is True
        except ValueError:
            ok = False
        if ok and (meta.parent / "notes.md").exists():
            out.add(meta.parent.name)
    return out


def _src_for(rule, key, src_rows):
    rows = src_rows.get((rule, key))
    if not rows:
        raise ValueError(f"{rule}: no notes.md rows for the cited key {key} (add them to SRC_ROWS)")
    return rows


def _join_src(parts):
    seen = []
    for p in parts:
        for item in (x.strip() for x in p.split(";")):
            if item and item not in seen:
                seen.append(item)
    return "; ".join(seen) or None


def cite_text(text, rule, verified, src_rows):
    """Running text in which citekeys named by the catalogue become \\cite (verified keys) or \\texttt."""
    used = []

    def sub(m):
        key = m.group(1) or m.group(2)
        if key not in verified:
            return m.group(0).replace(key, texttt(key))
        used.append(_src_for(rule, key, src_rows))
        return ("~" if m.group(1) else "") + BS + "cite{" + key + "}"

    return _KEY_IN_TEXT.sub(sub, prose(text)), _join_src(used)


def render_errors(rows, verified, src_rows):
    out = header([
        "Каталог хибних уявлень: Project/content/curriculum.json (через Project/content.py, з перевіркою);",
        "правила: реєстр DETECTORS у Project/misconceptions.py (перший абзац документації, ключі доказу з коду).",
        "\\cite — лише ключі з materials/sources/<ключ>/meta.json (verified: true) і notes.md.",
    ])
    out.append("")
    spec = "|" + RAGGED + "p{3.4cm}|" + RAGGED + "p{12.6cm}|"
    out += longtable_head(spec, "Каталог типових помилок учнів і правила їх діагностики (за "
                          + texttt("curriculum.json") + " і " + texttt("misconceptions.py") + ")",
                          "tab:errors-catalogue", ["Поле", "Значення"], 2)
    for r in rows:
        rid = r["id"]
        out.append("  " + BS + "multicolumn{2}{|l|}{" + texttt(rid) + "~– " + prose(r["title"]) + "} "
                   + NL + "* " + BS + "hline")          # «\\*»: no page break right after the rule's heading
        out.append(row("Клас, пріоритет", f"{CLASS_UA[r['error_class']]}; пріоритет {r['priority']}"))
        note, note_src = cite_text(r["teacher_note"], rid, verified, src_rows)
        out.append(row("Опис", note, src=note_src))
        out.append(row("Правило виявлення", "функція " + texttt(r["function"]) + ": " + prose(r["summary"])))
        ev = ", ".join(texttt(k) + (f" ({EVIDENCE_GLOSS[k]})" if k in EVIDENCE_GLOSS else "")
                       for k in r["evidence"]) or "–"
        out.append(row("Доказ у записі діагнозу", ev))
        out.append(row("Теми", "; ".join(prose(t) for t in r["topics"]) or "усі поняття курсу"))
        out.append(row("Коди програми", ", ".join(r["refs"]) or "–"))
        out.append(row("Підказка учневі", BS + "sysout{«" + prose(r["student_hint"]) + "»}"))
        cited = [k for k in r["sources"] if k in verified]
        named = [k for k in r["sources"] if k not in verified]
        parts = []
        if cited:
            parts.append(BS + "cite{" + ",".join(cited) + "}")
        if named:
            parts.append(", ".join(texttt(k) for k in named) + " (джерело не перевірено)")
        if not parts:
            parts.append("немає прямого джерела (див. проєктне припущення)")
        out.append(row("Джерела", "; ".join(parts),
                       src=_join_src([_src_for(rid, k, src_rows) for k in cited])))
        if r["design_assumption"]:
            text, src = cite_text(r["design_assumption"], rid, verified, src_rows)
            out.append(row("Проєктне припущення", text, src=src))
    out.append(BS + "end{longtable}")
    return "\n".join(out) + "\n"


# --- traceability matrix (app:traceability) --------------------------------------------------

STATUS_UA = {"planned": "заплановано", "implemented": "реалізовано", "verified": "перевірено"}
PRIORITY_UA = {"Must": "обов’язкова", "Should": "бажана", "Could": "можлива", "Won't": "не реалізується"}
LABEL_KINDS = (("sec", "підрозд.~", "ref"), ("tab", "табл.~", "ref"), ("fig", "рис.~", "ref"),
               ("eq", "формули~", "eqref"), ("app", "дод.~", "ref"))


def parse_traceability(csv_text):
    return list(csv.DictReader(io.StringIO(csv_text)))


def _split(value):
    return [x.strip() for x in (value or "").split(";") if x.strip()]


def defined_labels(tex_root):
    """Labels defined in the thesis sources (comments ignored; the build directory skipped)."""
    out = set()
    for p in sorted(Path(tex_root).rglob("*.tex")):
        if "build" in p.relative_to(tex_root).parts:
            continue
        text = re.sub(r"(?<!\\)%.*", "", p.read_text(encoding="utf-8", errors="replace"))
        out.update(re.findall(r"\\label\{([^}]+)\}", text))
    return out


def _claim_names():
    sys.path.insert(0, str(HERE))
    import gen_test_summary
    return gen_test_summary.CLAIM_NAMES


def render_labels(labels, defined):
    groups, missing = [], []
    for prefix, word, cmd in LABEL_KINDS:
        refs = [BS + cmd + "{" + lab + "}" for lab in labels if lab.split(":")[0] == prefix and lab in defined]
        if refs:
            groups.append(word + ", ".join(refs))
    known = {p for p, _w, _c in LABEL_KINDS}
    for lab in labels:
        if lab not in defined or lab.split(":")[0] not in known:
            missing.append(texttt(lab, hyphen=True) + "*")
    return "; ".join(groups + missing) or "–", bool(missing)


def render_traceability(rows, defined):
    names = _claim_names()
    out = header([
        "Джерело: docs/specs/traceability.csv (стовпці requirement_ids, delphi_proposal, modules, tests,",
        "thesis_labels, priority, status); стовпець features (англійською) не друкується.",
        "Мітки — \\ref лише для визначених у my_thesis/**/*.tex, інші позначено «*».",
    ])
    out.append("")
    spec = ("|" + RAGGED + "p{0.8cm}|" + RAGGED + "p{2.4cm}|" + RAGGED + "p{1.9cm}|" + RAGGED + "p{3.7cm}|"
            + RAGGED + "p{1.2cm}|" + RAGGED + "p{2.6cm}|" + RAGGED + "p{2.3cm}|")
    out += longtable_head(spec, "Матриця трасування тверджень, вимог, модулів, тестів і частин роботи",
                          "tab:traceability", ["Код", "Твердження", "Вимоги; пропозиції", "Модулі й файли",
                                               "Тести", "Частини роботи", "Пріоритет; статус"], 7)
    any_missing = False
    for r in rows:
        status, priority = r["status"].strip(), r["priority"].strip()
        if status not in STATUS_UA:
            raise ValueError(f"{r['claim_id']}: unknown status {status!r}")
        if priority not in PRIORITY_UA:
            raise ValueError(f"{r['claim_id']}: unknown priority {priority!r}")
        cid = r["claim_id"].strip()
        reqs = ", ".join(_split(r["requirement_ids"]))
        props = ", ".join(_split(r.get("delphi_proposal")))
        req_cell = reqs + ("; " + props if props else "")
        modules = (BS + "newline ").join(texttt(m.removeprefix("Project/")) for m in _split(r["modules"])) or "–"
        labels, missing = render_labels(_split(r["thesis_labels"]), defined)
        any_missing |= missing
        out.append(row(cid, prose(names.get(cid, r["claim_ua"])), prose(req_cell), modules,
                       str(len(_split(r["tests"]))), labels, PRIORITY_UA[priority] + ";" + BS + "newline " + STATUS_UA[status]))
    out.append(BS + "end{longtable}")
    if any_missing:
        out += ["", BS + "noindent{}* Мітку ще не визначено в тексті роботи: відповідну частину ще не написано."]
    return "\n".join(out) + "\n"


# --- AI-use declaration (app:ai-use) ---------------------------------------------------------

KINDS = {   # kind: (artefact, stage of work, character of use)
    "plan": ("плани робіт", "планування", "генерування"),
    "spec": ("специфікації", "проєктування", "генерування"),
    "code": ("програмний код і тести", "розроблення програмного забезпечення", "генерування"),
    "tests": ("тести", "розроблення програмного забезпечення", "генерування"),
    "code+spec": ("код і специфікація", "розроблення програмного забезпечення", "генерування"),
    "literature": ("пошук джерел, метадані й нотатки", "опрацювання літератури",
                   "допоміжне (пошук) і генерування нотаток"),
    "analysis": ("аналіз даних і документів", "аналіз", "генерування"),
    "generated data": ("синтетичні дані", "технічна валідація", "генерування даних"),
    "text": ("текст роботи", "написання тексту", "генерування"),
    "generated LaTeX": ("згенеровані фрагменти LaTeX", "написання тексту", "генерування"),
    "docs": ("документація проєкту", "оформлення документації", "генерування"),
    "review": ("рецензування й перевірка", "рецензування", "допоміжне"),
    "delphi-procedure": ("процедура симульованої експертизи", "симульована експертиза (метод дослідження)",
                         "генерування"),
    "delphi-response": ("відповіді учасників симульованої панелі", "симульована експертиза (метод дослідження)",
                        "генерування даних дослідження"),
    "delphi-qualitative": ("кодування відкритих відповідей симульованої панелі",
                           "симульована експертиза (метод дослідження)", "аналіз"),
    "llm-samples": ("відповіді LLM-тьютора на запити синтетичного учня", "технічна валідація",
                    "генерування даних"),
    # R1-023: kinds used in the log since the table was written
    "delphi-inputs": ("вхідні матеріали раундів симульованої експертизи (пакети, інструменти, запити)",
                      "симульована експертиза (метод дослідження)", "генерування"),
    "delphi-revisions": ("зміни специфікацій і пакетів за відгуками симульованої панелі",
                         "симульована експертиза (метод дослідження)", "редагування"),
    "notes": ("нотатки до джерел і покликання в тексті", "опрацювання літератури", "генерування"),
    "text-edit": ("скорочення й редагування тексту роботи", "написання тексту", "редагування"),
}
NO_EFFORT = ("n/a", "", "None")      # моделі без рівня зусиль (напр. Gemini у ролі LLM-тьютора системи): «–»
_GEMINI_ID = re.compile(r"^gemini-")
EFFORT_ORDER = ("low", "medium", "high", "xhigh", "max")
EFFORT_UA = {"low": "низький", "medium": "середній", "high": "високий", "xhigh": "дуже високий",
             "max": "максимальний"}
ACTOR_GROUPS = (   # actor-name prefix (digits stripped) -> group
    (("main",), "головна сесія"),
    (("writer", "appendix"), "автори розділів і додатків"),
    (("lit", "vor", "notes", "self"), "пошук і опрацювання джерел"),
    (("spec", "plan"), "специфікації й плани"),
    (("wp", "curriculum"), "програмне забезпечення і навчальний зміст"),
    (("delphi",), "симульована дельфійська експертиза"),
    (("latex", "thesis", "reg"), "шаблон роботи, вимоги положень і перевірки"),
    (("review",), "рецензування"),
)
OTHER_GROUP = "інші допоміжні завдання"
AREAS = (   # path prefix -> repository area (first match wins)
    ("Project/", "програмний код системи, зміст курсу й тести"),
    ("my_thesis/chapters/", "текст розділів роботи"),
    ("my_thesis/appendices/", "додатки"),
    ("my_thesis/generated/", "згенеровані таблиці й макроси"),
    ("my_thesis/figures/", "рисунки"),
    ("my_thesis/", "інші файли роботи (шаблон, бібліографія, специфікація розділів)"),
    ("scripts/", "допоміжні скрипти й тести"),
    ("docs/specs/", "специфікації"),
    ("docs/plans/", "плани"),
    ("docs/reviews/", "рецензії"),
    ("docs/", "інша документація проєкту (стан, рішення, журнали)"),
    ("materials/sources/", "метадані й нотатки джерел"),
    ("materials/delphi/", "матеріали симульованої експертизи"),
    ("materials/data/", "дані (синтетичні)"),
    ("materials/", "інші матеріали (протоколи пошуку, нормативні тексти)"),
    (".claude/", "визначення агентів"),
)
# D45: the thesis sources are not in the public repository, so their areas are named without a path
NOT_PUBLIC_PREFIXES = ("my_thesis/",)
OTHER_AREA, NO_PATH = "інші або скорочено записані шляхи", "без зазначеного шляху"
_PATH = re.compile(r"(?<![\w@.])((?:\.claude|[A-Za-z_][\w-]*)/[\w./*-]*)")
# Review classes of aggregate_ai (its counts keep this order). D54 (8): the texts never print them (no human_review
# breakdown); the labels name the classes for readers of the code and the tests.
REVIEW_UA = {"pending": "очікує перевірки", "author": "схвалено автором",
             "data": "сирі дані симульованої панелі (не редаговано)", "session": "перевірено головною сесією (ШІ)"}
# the human_review field alone: «pending» there means only that no preliminary check was recorded in the field;
# the field never yields «author» (see review_class)
REVIEW_FIELD_UA = dict(REVIEW_UA, pending="без попередньої перевірки")
APPROVALS_FILE = "docs/logs/ai-use-approvals.jsonl"


def _author_review():
    sys.path.insert(0, str(ROOT / "scripts" / "logs"))
    import author_review
    return author_review


def load_log(log_dir):
    """All records of docs/logs/ai-use/*.jsonl (files sorted), each with `_file` = the file stem and `_sha256` =
    the entry hash of scripts/logs/author_review.py (the key of the author's approval)."""
    ar = _author_review()
    return [dict(e["record"], _file=e["file"], _sha256=e["sha256"]) for e in ar.load_entries(log_dir)]


def _sha256(r):
    """The approval key of a record: `_sha256` from load_log, else the hash of its fields without `_` keys."""
    return r.get("_sha256") or _author_review().entry_hash({k: v for k, v in r.items() if not k.startswith("_")})


def actor_group(actor):
    prefix = re.sub(r"\d+$", "", str(actor).split("-")[0])
    return next((g for prefixes, g in ACTOR_GROUPS if prefix in prefixes), OTHER_GROUP)


def areas_of(outputs):
    text = outputs if isinstance(outputs, str) else " ".join(map(str, outputs or []))
    found = set()
    for m in _PATH.finditer(text):
        path = m.group(1)
        found.add(next((label for prefix, label in AREAS if path.startswith(prefix)), OTHER_AREA))
    return found or {NO_PATH}


def review_class(value, approved=False):
    """Review state of an entry: «author» only if its hash is in the approvals file (`approved`); otherwise from
    the human_review field, whose text (even «approved by user …») is self-asserted and never an approval."""
    v = str(value).strip().lower()
    if approved:
        return "author"
    if v.startswith("pending"):
        return "pending"
    if v.startswith("data"):
        return "data"
    return "session"


def aggregate_ai(records, approved=frozenset()):
    """Counts of the log; `approved` is the set of sha256 values from docs/logs/ai-use-approvals.jsonl."""
    actors_by_group = {}
    entries_by_group = Counter()
    areas, review, review_field = Counter(), Counter(), Counter()
    for r in records:
        g = actor_group(r.get("actor", ""))
        actors_by_group.setdefault(g, set()).add(r.get("actor", ""))
        entries_by_group[g] += 1
        areas.update(areas_of(r.get("outputs", "")))
        review[review_class(r.get("human_review", ""), approved=_sha256(r) in approved)] += 1
        review_field[review_class(r.get("human_review", ""))] += 1
    return {
        "approved": review["author"],
        "unapproved": len(records) - review["author"],
        "review_field": {k: review_field[k] for k in REVIEW_UA if review_field[k]},
        "entries": len(records),
        "files": len({r.get("_file", r.get("actor")) for r in records}),
        "models": Counter((str(r.get("model")), str(r.get("effort"))) for r in records),
        "kinds": Counter(str(r.get("kind")) for r in records),
        "actor_groups": {g: {"actors": len(actors_by_group[g]), "entries": entries_by_group[g]}
                         for g in actors_by_group},
        "areas": dict(areas),
        "review": {k: review[k] for k in REVIEW_UA if review[k]},
    }


def load_ai(log_dir, approvals_path):
    """aggregate_ai of the log with the author's approvals read from `approvals_path` (missing file: none)."""
    return aggregate_ai(load_log(log_dir), approved=_author_review().load_approvals(approvals_path))


def pending_macro(agg):
    """\\kdpuaipending{n} (kdpu-master.sty: nothing in draft, an error in final) while n entries are not approved
    by the author; empty when every entry is approved."""
    return BS + "kdpuaipending{" + str(agg["unapproved"]) + "}" if agg["unapproved"] else ""


def _kind_order(kind):
    keys = list(KINDS)
    return (keys.index(kind), "") if kind in keys else (len(keys), kind)


def _effort_order(effort):
    return (EFFORT_ORDER.index(effort), "") if effort in EFFORT_ORDER else (len(EFFORT_ORDER), effort)


def _kind_info(kind):
    return KINDS.get(kind, (texttt(kind), "–", "–"))


def render_ai_use(agg):
    out = header([
        "Джерело: docs/logs/ai-use/*.jsonl (поля model, effort, kind, actor, outputs, human_review) і схвалення",
        "автора docs/logs/ai-use-approvals.jsonl (scripts/logs/author_review.py; поки є несхвалені записи, речення",
        "про схвалення немає, а макрос kdpuaipending зупиняє фінальну збірку);",
        "друкуються лише лічильники й частини репозиторію, ніколи не текст полів inputs/outputs.",
        "Форма: додаток 1 до Положення КДПУ про використання технологій ШІ (materials/regulations/kdpu-ai-policy).",
    ])
    kinds = sorted(agg["kinds"], key=_kind_order)
    models = sorted({m for m, _e in agg["models"]})
    stages, characters = [], []
    for k in kinds:
        _a, stage, char = _kind_info(k)
        if stage != "–" and stage not in stages:
            stages.append(stage)
        for c in (x.strip() for x in char.split(";")):
            if c != "–" and c not in characters:
                characters.append(c)
    gemini = [m for m in models if _GEMINI_ID.match(m)]
    gemini_text = ("; великі мовні моделі Gemini (постачальник Google) у ролі LLM-тьютора системи, що є об’єктом "
                   "розроблення, під час її технічної валідації: " + ", ".join(texttt(m) for m in gemini)
                   if gemini else "")
    tutor_sentence = ("Записи виду " + texttt("llm-samples") + " стосуються відповідей LLM-тьютора системи на "
                      "запити синтетичного учня, а не підготовки тексту роботи."
                      if "llm-samples" in agg["kinds"] else
                      "Журнал не містить записів про результати, створені LLM-тьютором системи, що є об’єктом "
                      "розроблення.")
    t_models, t_kinds = "табл.~" + BS + "ref{tab:ai-use-models}", "табл.~" + BS + "ref{tab:ai-use-kinds}"
    t_actors, t_areas = "табл.~" + BS + "ref{tab:ai-use-actors}", "табл.~" + BS + "ref{tab:ai-use-areas}"
    out += [
        "",
        BS + "begin{center}" + BS + "textbf{" + BS + "MakeUppercase{Декларація про використання технологій "
        "штучного інтелекту}}" + BS + "end{center}",
        "",
        "Я, " + BS + "thesisauthor, автор академічного твору «" + BS + "thesistitle», повідомляю, що під час його "
        "підготовки використовував технології штучного інтелекту.",
        f"Відомості нижче згенеровано з журналу використання ШІ ({texttt('docs/logs/ai-use/*.jsonl')}): "
        f"записів~– {agg['entries']}, файлів виконавців~– {agg['files']}.",
        "",
        "Інформація про використання ШІ:",
        BS + "begin{enumerate}",
        "  " + BS + "item Назва використаної системи ШІ: великі мовні моделі Claude (постачальник Anthropic) "
        "у середовищі Claude Code; ідентифікатори моделей: " + ", ".join(texttt(m) for m in models if m not in gemini)
        + gemini_text + f"; моделі й рівні зусиль за журналом наведено в {t_models}. " + tutor_sentence,
        "  " + BS + f"item Мета використання: створення артефактів, перелічених у {t_kinds}; розподіл записів "
        f"між головною сесією й агентами, яким вона доручала окремі завдання,~– у {t_actors}.",
        "  " + BS + "item Етап роботи, на якому використовувалася система ШІ: " + ", ".join(stages) + ".",
        "  " + BS + "item Характер використання: " + ", ".join(characters) + "; у симульованій дельфійській "
        "експертизі ШІ є методом дослідження (підрозділ~" + BS + "ref{sec:3-2}).",
        "  " + BS + "item Інформація про результати, створені або істотно змінені з використанням ШІ: "
        f"{t_areas} (запис журналу, що стосується кількох частин репозиторію, враховано в кожній із них).",
        BS + "end{enumerate}",
        "",
    ]
    # models x effort
    out += longtable_head("|" + RAGGED + "p{6.0cm}|" + RAGGED + "p{6.0cm}|p{2.6cm}|",
                          "Моделі ШІ та рівні зусиль за журналом використання ШІ", "tab:ai-use-models",
                          ["Модель", "Рівень зусиль", "Записів"], 3)
    for (m, e) in sorted(agg["models"], key=lambda me: (me[0], _effort_order(me[1]))):
        gloss = f" ({EFFORT_UA[e]})" if e in EFFORT_UA else ""
        effort = "–" if e in NO_EFFORT else texttt(e) + gloss
        out.append(row(texttt(m), effort, str(agg["models"][(m, e)])))
    out.append(row(BS + "multicolumn{2}{|l|}{Разом}", str(agg["entries"])))
    out += [BS + "end{longtable}", ""]
    # kinds
    out += longtable_head("|" + RAGGED + "p{4.4cm}|" + RAGGED + "p{3.8cm}|" + RAGGED + "p{5.0cm}|p{1.9cm}|",
                          "Види артефактів, етапи роботи й характер використання ШІ", "tab:ai-use-kinds",
                          ["Вид артефакту", "Етап роботи", "Характер використання", "Записів"], 4)
    for k in kinds:
        artefact, stage, char = _kind_info(k)
        out.append(row(artefact, stage, char, str(agg["kinds"][k])))
    out += [BS + "end{longtable}", ""]
    # actor groups
    out += longtable_head("|" + RAGGED + "p{10.0cm}|p{2.6cm}|p{2.6cm}|",
                          "Виконавці за групами завдань (головна сесія та агенти)", "tab:ai-use-actors",
                          ["Група виконавців", "Виконавців", "Записів"], 3)
    order = [g for _p, g in ACTOR_GROUPS] + [OTHER_GROUP]
    for g in sorted(agg["actor_groups"], key=order.index):
        v = agg["actor_groups"][g]
        out.append(row(g, str(v["actors"]), str(v["entries"])))
    out += [BS + "end{longtable}", ""]
    # areas
    out += longtable_head("|" + RAGGED + "p{12.6cm}|p{2.6cm}|",
                          "Частини репозиторію з результатами, створеними або зміненими з використанням ШІ",
                          "tab:ai-use-areas", ["Частина репозиторію", "Записів"], 2)
    area_order = [label for _p, label in AREAS] + [OTHER_AREA, NO_PATH]
    prefix_of = {label: p for p, label in AREAS if not p.startswith(NOT_PUBLIC_PREFIXES)}
    for a in sorted(agg["areas"], key=area_order.index):
        name = a + (f" ({texttt(prefix_of[a])})" if a in prefix_of else "")
        out.append(row(name, str(agg["areas"][a])))
    out += [BS + "end{longtable}", ""]
    if agg["unapproved"] == 0:     # D54 (8)
        out += [
            f"Усі {agg['entries']} записів журналу автор перевірив і схвалив (схвалення кожного запису разом із "
            f"контрольною сумою SHA-256~– у файлі {texttt(APPROVALS_FILE)}).",
            "",
        ]
    else:
        out += [pending_macro(agg), ""]
    out += [
        "Підтверджую, що:",
        BS + "begin{itemize}",
        "  " + BS + "item перевірив достовірність результатів, отриманих із використанням ШІ;",
        "  " + BS + "item несу відповідальність за зміст і результати роботи;",
        "  " + BS + "item належним чином зазначив використання результатів, згенерованих ШІ, у випадках, "
        "передбачених законодавством та вимогами до відповідного академічного твору;",
        "  " + BS + "item дотримався вимог академічної доброчесності.",
        BS + "end{itemize}",
        "",
        "Дата: " + BS + "thesisaideclarationdate",   # the author's date, my_thesis/front/thesisdata.tex (D35)
        "",
        BS + "vspace{2" + BS + "baselineskip}",
        BS + "noindent" + BS + "hfill" + BS + "kdpusignature",   # signature image + «(підпис)», D32
    ]
    return "\n".join(out) + "\n"


# --- AI-use paragraph of the Вступ (sec:intro, component 13; law Art. 8 ч. 4; AIP-05..07) ----

TIER_ORDER = ("opus", "sonnet", "haiku")
_CLAUDE_ID = re.compile(r"^claude-([a-z]+)-")
DELPHI_STAGE = KINDS["delphi-procedure"][1]     # stated in a sentence of its own (AI as a research method)


def model_tiers(models):
    """([Claude tier names: Opus, Sonnet, Haiku, then others A–Z], [other model ids, sorted]) of the log."""
    tiers, other = set(), set()
    for m in (str(x) for x in models):
        if m in ("", "None"):
            continue
        hit = _CLAUDE_ID.match(m)
        if hit:
            tiers.add(hit.group(1))
        else:
            other.add(m)
    order = sorted(tiers, key=lambda t: (TIER_ORDER.index(t) if t in TIER_ORDER else len(TIER_ORDER), t))
    return [t.capitalize() for t in order], sorted(other)


def _ua_and(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " і " + items[-1]


def render_ai_intro(agg):
    """The Вступ paragraph; facts come only from the aggregated log (no free text of inputs/outputs)."""
    out = header([
        "Абзац «Використання технологій штучного інтелекту» Вступу (sections.yaml: intro, компонент 13).",
        "Джерело: docs/logs/ai-use/*.jsonl (поля model, kind); числа взято з журналу на час генерування.",
        "Схвалення автора: docs/logs/ai-use-approvals.jsonl (scripts/logs/author_review.py); поки є несхвалені",
        "записи, речення про журнал не каже про схвалення, а макрос kdpuaipending зупиняє фінальну збірку.",
        "Повну декларацію (додаток app:ai-use) генерує той самий скрипт у ai_use_appendix.tex.",
        "Жирний заголовок абзацу стоїть в intro.tex перед \\input (його читає перевірка порядку компонентів);",
        "порожніх рядків тут немає, тож текст продовжує абзац заголовка.",
    ])
    tiers, other = model_tiers(m for m, _e in agg["models"])
    tools = "великих мовних моделей Claude" + (" рівнів " + _ua_and(tiers) if tiers else "") \
        + " компанії Anthropic у середовищі Claude Code"
    gemini = [m for m in other if _GEMINI_ID.match(m)]
    other = [m for m in other if m not in gemini]
    if other:
        tools += ", а також моделей " + ", ".join(texttt(m) for m in other)
    if gemini:
        tools += (", а для технічної валідації LLM-тьютора системи~– моделей Gemini компанії Google ("
                  + ", ".join(texttt(m) for m in gemini) + ")")
    stages = []
    for k in sorted(agg["kinds"], key=_kind_order):
        stage = KINDS[k][1] if k in KINDS else None
        if stage and stage != DELPHI_STAGE and stage not in stages:
            stages.append(stage)
    delphi = any(str(k).startswith("delphi") for k in agg["kinds"])
    cite_law = "~" + BS + "cite[ст.~8 ч.~4]{law4742}"
    out += [
        "Відповідно до Закону України «Про академічну доброчесність»" + cite_law + " і Положення університету "
        "про використання технологій ШІ~" + BS + "cite[п.~7.1]{kdpu-ai2026} зазначаємо, що роботу підготовлено "
        "за погодженням із науковим керівником з використанням " + tools + ". % src: law4742#1; kdpu-ai2026#6",
    ]
    if stages:
        out.append("ШІ застосовано на етапах: " + ", ".join(stages) + ".")
    log_sentence = ("Кожен результат, який ШІ згенерував або істотно змінив, записано в журнал використання ШІ із "
                    f"зазначенням моделі та стану перевірки (записів~– {agg['entries']})")
    out += [
        log_sentence + ("; усі записи автор перевірив і схвалив." if agg["unapproved"] == 0     # D54 (8)
                        else "." + pending_macro(agg)),
        "Автор перевіряє ці результати за джерелами, даними й тестами і відповідає за зміст роботи; ШІ не є її "
        "автором~" + BS + "cite[п.~1.7, 6.6]{kdpu-ai2026}. % src: kdpu-ai2026#4; kdpu-ai2026#5",
    ]
    if delphi:
        out.append("Учасників симульованої дельфійської експертизи змодельовано мовними моделями Claude, тож у ній "
                   "ШІ є методом дослідження.")      # item 4 (D51): no subsection references in the Вступ
    out.append("Повну декларацію за формою Положення~" + BS + "cite[п.~7.3]{kdpu-ai2026} наведено в додатку~"
               + BS + "ref{app:ai-use}. % src: kdpu-ai2026#7")
    return "\n".join(out) + "\n"


# --- driver ----------------------------------------------------------------------------------

def build_outputs(root=ROOT, approvals=None):
    """All four outputs; `approvals` = the author's approvals file (default <root>/docs/logs/ai-use-approvals.jsonl)."""
    root = Path(root)
    approvals = Path(approvals) if approvals else root / APPROVALS_FILE
    project = root / "Project"
    sys.path.insert(0, str(project))
    import content
    import misconceptions
    data = content.load_content(str(project / "content" / "curriculum.json"),
                                detector_ids=misconceptions.DETECTORS.keys())
    verified = verified_keys(root / "materials" / "sources")
    trace = parse_traceability((root / "docs" / "specs" / "traceability.csv").read_text(encoding="utf-8"))
    ai = load_ai(root / "docs" / "logs" / "ai-use", approvals)
    return {
        OUTPUTS["errors"]: render_errors(error_rows(data, misconceptions.DETECTORS), verified, SRC_ROWS),
        OUTPUTS["traceability"]: render_traceability(trace, defined_labels(root / "my_thesis")),
        OUTPUTS["ai_use"]: render_ai_use(ai),
        OUTPUTS["ai_intro"]: render_ai_intro(ai),
    }


def write_outputs(outputs, out_dir, check=False):
    """Names of the files that differ from `outputs` (sorted); written unless check is set."""
    out_dir = Path(out_dir)
    changed = []
    for name in sorted(outputs):
        p = out_dir / name
        old = p.read_text(encoding="utf-8") if p.exists() else None
        if old != outputs[name]:
            changed.append(name)
            if not check:
                out_dir.mkdir(parents=True, exist_ok=True)
                p.write_text(outputs[name], encoding="utf-8", newline="\n")
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if a generated file is stale")
    ap.add_argument("--approvals", default=None, help=f"the author's approvals (default <root>/{APPROVALS_FILE})")
    a = ap.parse_args(argv)
    root = Path(a.root)
    changed = write_outputs(build_outputs(root, a.approvals), root / "my_thesis" / "generated", check=a.check)
    verb = "stale" if a.check else "written"
    print(f"{verb}: {', '.join(changed) if changed else 'none'}")
    return 1 if (a.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
