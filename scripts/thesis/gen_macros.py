"""Generate my_thesis/generated/macros.tex: numbers computed from the project data (decision D24).

Usage:  python scripts/thesis/gen_macros.py [--check] [--root DIR] [--out FILE] [--test-count N]

Macros (letters-only CamelCase names with a source prefix; values are plain numbers, decimal comma):
  \\TestCount              Project tests collected = \\TestsProjectCollected of my_thesis/generated/test_macros.tex,
                          i.e. the one pytest run recorded by scripts/thesis/gen_test_summary.py (run it first);
  \\Content...             counts from Project/content/curriculum.json, loaded and validated by Project/content.py;
  \\Lit...                 verified sources in materials/sources/*/meta.json (overall, per cluster, share 2021-2026);
  \\Gap...                 the gap-search screening log materials/data/gap/screening.csv (omitted if absent);
  \\LlmRun...              the real LLM-tutor run materials/data/llm-samples/summary.json written by
                          scripts/llm/real_tutor_run.py (omitted if absent or a dry run); \\LlmRunModels and
                          \\LlmRunDate are text (model ids in \\texttt, date DD.MM.YYYY), the rest are counts;
  \\LlmFirstRun...         run 1 before the guard fixes (summary-run1-before-guard-fixes.json, D55) and
  \\LlmReplay...           the offline replay of runs 1 and 2 through the final checks (2026-12-02-replay.json, D58);
                          each group omitted if its file is absent;
  \\Ai...                  entries of the AI-use log docs/logs/ai-use/*.jsonl.
Structure counters (\\thesisSources etc.) live in kdpu-master.sty; \\Sim... and \\Delphi... have their own producers.
--check regenerates in memory and exits 1 if the file on disk differs (it never rewrites it).
"""
import argparse
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_REL = Path("my_thesis") / "generated" / "macros.tex"
RECENT = (2021, 2026)          # the literature target «≥ 40 % from 2021–2026» (master plan, Track L)

HEADER = """\
% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.
% Файл записує scripts/thesis/gen_macros.py (рішення D24): python scripts/thesis/gen_macros.py
% Перевірка актуальності: python scripts/thesis/gen_macros.py --check (перевірка 5 check_thesis.py).
% Значення — прості числа (десяткова кома); у коментарі до кожного макросу — джерело.
% Лічильники «Структури та обсягу» (\\thesisSources тощо) визначає kdpu-master.sty;
% \\Sim... — generated/sim_macros.tex (WP9), \\Delphi... — generated/delphi_macros.tex.
"""


def camel(slug):
    """'xai-core' -> 'XaiCore' (macro names may contain letters only)."""
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[^A-Za-z]+", slug) if p)


def ua_number(x, digits=1):
    return f"{x:.{digits}f}".replace(".", ",")


def parse_collect(output):
    """Number of tests from `pytest --collect-only -q` output; ValueError on collection errors."""
    if re.search(r"\b\d+ errors?\b", output) or "ERROR collecting" in output:
        raise ValueError("pytest collection reported errors")
    m = re.search(r"^(\d+)(?:/\d+)? tests? collected", output, re.M)
    if not m:
        raise ValueError("no 'N tests collected' line in pytest output")
    return int(m.group(1))


TEST_MACROS_REL = Path("my_thesis") / "generated" / "test_macros.tex"
TEST_SRC = ("\\TestsProjectCollected у my_thesis/generated/test_macros.tex (той самий запуск pytest у Project/, "
            "що й табл. tab:test-summary; scripts/thesis/gen_test_summary.py)")


def project_test_count(root):
    """Project tests collected in the run recorded by gen_test_summary.py.

    gen_macros.py no longer runs pytest itself: a second run could collect a different number of tests
    than the run behind section 2.6 (defect G-1: 520 vs 518), so every count comes from one run."""
    f = Path(root) / TEST_MACROS_REL
    if not f.exists():
        raise ValueError(f"{TEST_MACROS_REL.as_posix()} is missing: run python scripts/thesis/gen_test_summary.py first")
    m = re.search(r"\\newcommand\{\\TestsProjectCollected\}\{([0-9\\,]+)\}", f.read_text(encoding="utf-8"))
    if not m:
        raise ValueError(f"no \\TestsProjectCollected in {TEST_MACROS_REL.as_posix()}: "
                         "rerun python scripts/thesis/gen_test_summary.py")
    return int(m.group(1).replace("\\,", ""))


def _load_content(root):
    project = Path(root) / "Project"
    spec = importlib.util.spec_from_file_location("_thesis_content", project / "content.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.load_content(str(project / "content" / "curriculum.json"))


def _sources(root):
    metas = []
    for f in sorted((Path(root) / "materials" / "sources").glob("*/meta.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        if m.get("verified") is True and m.get("cluster") != "retired":   # retired = replaced, never cited
            metas.append(m)
    return metas


def collect(root=ROOT, test_count=None):
    """List of (name, value-string, source comment), in a fixed order."""
    root = Path(root)
    out = []
    n = project_test_count(root) if test_count is None else int(test_count)
    out.append(("TestCount", str(n), TEST_SRC))

    data = _load_content(root)
    src = "Project/content/curriculum.json (через Project/content.py)"
    out += [
        ("ContentTopics", str(len(data["topics"])), f"{src}: теми"),
        ("ContentConcepts", str(len(data["concepts"])), f"{src}: поняття"),
        ("ContentTasks", str(len(data["tasks"])), f"{src}: завдання"),
        ("ContentTestCases", str(sum(len(t.get("tests", [])) for t in data["tasks"])),
         f"{src}: приховані тестові випадки всіх завдань"),
        ("ContentMisconceptions", str(len(data["misconceptions"])), f"{src}: каталог хибних уявлень (детектори E4)"),
    ]

    metas = _sources(root)
    msrc = "materials/sources/*/meta.json з verified: true"
    out.append(("LitVerified", str(len(metas)), f"{msrc}: усі"))
    clusters = sorted({m.get("cluster") or "none" for m in metas})
    for c in clusters:
        k = sum(1 for m in metas if (m.get("cluster") or "none") == c)
        out.append((f"LitVerified{camel(c)}", str(k), f"{msrc}: кластер {c}"))
    if metas:
        recent = sum(1 for m in metas if isinstance(m.get("year"), int) and RECENT[0] <= m["year"] <= RECENT[1])
        out.append(("LitRecentSharePct", ua_number(100 * recent / len(metas)),
                    f"{msrc}: частка (%) джерел {RECENT[0]}–{RECENT[1]} рр. ({recent} з {len(metas)})"))

    gap = root / "materials" / "data" / "gap" / "screening.csv"
    if gap.exists():
        with open(gap, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        gsrc = "materials/data/gap/screening.csv"
        out += [
            ("GapScreened", str(len(rows)), f"{gsrc}: усі записи скринінгу"),
            ("GapDuplicates", str(sum(r["decision"] == "duplicate" for r in rows)), f"{gsrc}: дублікати"),
            ("GapSources", str(sum(r["decision"] != "duplicate" for r in rows)),
             f"{gsrc}: дедупліковані записи, переглянуті за назвою й анотацією"),
            ("GapFullText", str(sum(r["stage"] == "FT" for r in rows)), f"{gsrc}: переглянуті в повному тексті"),
            ("GapIncluded", str(sum(r["decision"] == "include" for r in rows)), f"{gsrc}: включені"),
            ("GapQueries", str(len({r["query_id"] for r in rows})), f"{gsrc}: пошукові запити"),
        ]

    out += llm_run_macros(root)

    entries, actors = 0, 0
    for f in sorted((root / "docs" / "logs" / "ai-use").glob("*.jsonl")):
        k = sum(1 for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip())
        entries += k
        actors += k > 0
    out += [("AiLogEntries", str(entries), "docs/logs/ai-use/*.jsonl: записи журналу використання ШІ"),
            ("AiLogActors", str(actors), "docs/logs/ai-use/*.jsonl: виконавці (файли із записами)")]
    return out


LLM_SUMMARY_REL = Path("materials") / "data" / "llm-samples" / "summary.json"


def llm_run_macros(root):
    """\\LlmRun... from the summary of the real LLM-tutor run (R1-003); [] if absent or a dry run."""
    f = Path(root) / LLM_SUMMARY_REL
    if not f.exists():
        return []
    s = json.loads(f.read_text(encoding="utf-8"))
    if s.get("dry_run"):
        return []
    o, rr = s.get("by_outcome") or {}, s.get("replaced_reasons") or {}
    src = LLM_SUMMARY_REL.as_posix()
    y, m, d = str(s["run_date"]).split("-")
    models = ", ".join("\\texttt{" + x + "}" for x in sorted(s.get("models_used") or []))
    return [
        ("LlmRunTotal", str(s.get("total", 0)), f"{src}: усі відповіді тьютора в прогоні з реальною моделлю"),
        ("LlmRunShown", str(o.get("shown", 0)),
         f"{src}: відповідь ШІ пройшла всі перевірки й показана з міткою «Згенеровано ШІ…» (shown)"),
        ("LlmRunLabelled", str(o.get("labelled", 0)),
         f"{src}: відповідь ШІ показана з додатковою міткою (invalid_refs / no_refs; labelled)"),
        ("LlmRunReplaced", str(o.get("replaced", 0)),
         f"{src}: модель відповіла, але сервер замінив відповідь підказкою правил (replaced)"),
        ("LlmRunReplacedGuard", str(rr.get("guard", 0)), f"{src}: з них замінено запобіжником (guard:...)"),
        ("LlmRunReplacedRefs", str(rr.get("rejected_refs", 0)),
         f"{src}: з них замінено перевіркою посилань чи рівня підказки (rejected_refs)"),
        ("LlmRunReplacedBadResponse", str(rr.get("bad_response", 0)),
         f"{src}: з них замінено через нерозбірну відповідь (bad_response)"),
        ("LlmRunErrors", str(o.get("api_error", 0)),
         f"{src}: жодна модель не відповіла (помилка API), показано підказку правил (api_error)"),
        ("LlmRunOther", str(o.get("other", 0)), f"{src}: інші заміни правилами (other)"),
        ("LlmRunModels", models, f"{src}: моделі, чиї відповіді використано (models_used; текст)"),
        ("LlmRunDate", f"{d}.{m}.{y}", f"{src}: дата прогону (run_date; текст)"),
    ] + llm_history_macros(root)


LLM_DIR_REL = Path("materials") / "data" / "llm-samples"
LLM_FIRST_SUMMARY = "summary-run1-before-guard-fixes.json"   # run 1, before the D55 guard fixes
LLM_REPLAY = "2026-12-02-replay.json"                         # offline replay (D58), scripts/llm/replay_guards.py


def llm_history_macros(root):
    """\\LlmFirstRun... (run 1, before the guard fixes) and \\LlmReplay... (offline replay of runs 1 and 2 through the
    final server-side checks, D58); each group is omitted if its file is absent."""
    d = Path(root) / LLM_DIR_REL
    out = []
    first = d / LLM_FIRST_SUMMARY
    if first.exists():
        s = json.loads(first.read_text(encoding="utf-8"))
        o = s.get("by_outcome") or {}
        src = (LLM_DIR_REL / LLM_FIRST_SUMMARY).as_posix()
        out += [
            ("LlmFirstRunTotal", str(s.get("total", 0)), f"{src}: усі відповіді першого прогону (до виправлення запобіжників)"),
            ("LlmFirstRunShown", str(o.get("shown", 0)), f"{src}: показані відповіді ШІ першого прогону (shown)"),
            ("LlmFirstRunErrors", str(o.get("api_error", 0)),
             f"{src}: перший прогін, жодна модель не відповіла (api_error)"),
        ]
    replay = d / LLM_REPLAY
    if replay.exists():
        runs = json.loads(replay.read_text(encoding="utf-8"))["runs"]
        one = next(v["totals"] for k, v in runs.items() if "before-guard-fixes" in k)
        two = next(v["totals"] for k, v in runs.items() if "before-guard-fixes" not in k)
        src = (LLM_DIR_REL / LLM_REPLAY).as_posix()
        out += [
            ("LlmReplayFirstReplayed", str(one["replies"] - one.get("not_replayed", 0)),
             f"{src}: перший прогін, відповіді, перевірені повторно"),
            ("LlmReplayFirstNotReplayed", str(one.get("not_replayed", 0)),
             f"{src}: перший прогін, відповіді без тексту моделі (помилка API), не перевірені"),
            ("LlmReplayFirstNowBlocked", str(one.get("now_blocked", 0)),
             f"{src}: перший прогін, показані тоді відповіді, які остаточні перевірки блокують"),
            ("LlmReplaySecondReplayed", str(two["replies"] - two.get("not_replayed", 0)),
             f"{src}: другий прогін, відповіді, перевірені повторно"),
            ("LlmReplaySecondNowBlocked", str(two.get("now_blocked", 0)),
             f"{src}: другий прогін, показані тоді відповіді, які остаточні перевірки блокують"),
            ("LlmReplaySecondShown", str((two.get("replay") or {}).get("shown", 0)),
             f"{src}: другий прогін, відповіді, які остаточні перевірки показують (shown)"),
            ("LlmReplayNowBlocked", str(one.get("now_blocked", 0) + two.get("now_blocked", 0)),
             f"{src}: обидва прогони, показані тоді відповіді, які остаточні перевірки блокують"),
            ("LlmReplayOtherChanged",
             str(sum(t.get("changed", 0) - t.get("now_blocked", 0) for t in (one, two))),
             f"{src}: обидва прогони, інші зміни результату (можливі хибні спрацювання)"),
        ]
    return out


def render(items):
    names = {name for name, _v, _s in items}
    lines = [HEADER]
    group = None
    for name, value, src in items:
        g = re.match(r"[A-Z][a-z]+", name).group(0)
        if g != group:
            lines.append(f"\n% --- {g}")
            group = g
            if g == "Lit":
                lines.append("% Частку рецензованих джерел не згенеровано: meta.json не має поля peer_reviewed (peer-reviewed).")
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}% джерело: {src}")
    if "GapSources" not in names:
        lines.append("\n% --- Gap: макроси не згенеровано, бо немає materials/data/gap/screening.csv.")
    if "LlmRunTotal" not in names:
        lines.append("\n% --- Llm: макроси LlmRun не згенеровано: немає materials/data/llm-samples/summary.json "
                     "(або це пробний прогін без API).")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if the file on disk is out of date")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", help="output file (default: <root>/my_thesis/generated/macros.tex)")
    ap.add_argument("--test-count", type=int, help="use this Project test count instead of reading generated/test_macros.tex")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    root = Path(a.root)
    out = Path(a.out) if a.out else root / OUT_REL
    text = render(collect(root, a.test_count))
    if a.check:
        old = out.read_text(encoding="utf-8") if out.exists() else ""
        if old == text:
            print(f"OK: {out} is up to date")
            return 0
        new_lines, old_lines = set(text.splitlines()), set(old.splitlines())
        print(f"DRIFT: {out} differs from the data (run python scripts/thesis/gen_macros.py)")
        for ln in sorted(old_lines - new_lines):
            print("  - " + ln)
        for ln in sorted(new_lines - old_lines):
            print("  + " + ln)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
