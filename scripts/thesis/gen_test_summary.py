"""Generate the per-claim test summary of section 2.6 from real test runs.

Usage:  python scripts/thesis/gen_test_summary.py [--project-xml F] [--scripts-xml F]
                                                   [--traceability CSV] [--out-dir DIR]

Without --project-xml / --scripts-xml it runs both suites itself (PYTHONUTF8=1):
  cd Project && INS_E2E=1 python -m pytest -q --junitxml=<tmp>   (browser e2e tests included; R1-021)
  python -m pytest scripts/tests -q -m "not network" --rootdir=. --junitxml=<tmp>   (repository root)
and reads pass / fail / skip from the JUnit XML.

Outputs (my_thesis/generated/):
  test_summary.tex  table tab:test-summary: claims C1–C11 of docs/specs/traceability.csv (column `tests`,
                    ';'-separated `path::name` ids), the number of key tests listed and how many passed;
  test_macros.tex   \\TestsProject{Collected,Passed,Skipped,Failed}, \\TestsScripts{...},
                    \\TestsKey{Total,Passed,Skipped} (unique key test ids over all claims).

                    \\TestsProjectBrowser{Collected,Passed} (tests/e2e, Playwright) and \\TestsProjectSkippedLive
                    (tests/live: real LLM calls, never run here).

The browser e2e tests must have run and passed: if they are skipped (no browsers) or absent, that is an error
(SuiteFailedError), not a skip, and nothing is written.
A key test id that is not found in the XML is an error (MissingTestError): nothing is written.
If any suite has a failing or erroring test, nothing is written either (SuiteFailedError).
A key test counts as passed only if every matching case passed: all parametrisations of `name`,
or all cases of the file for a file-level id (no '::').
"""
import argparse
import csv
import io
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_REL = Path("my_thesis") / "generated"
TRACE_REL = Path("docs") / "specs" / "traceability.csv"
BS = chr(92)

DEFAULT_BROWSERS = "D:" + BS + "ms-playwright"     # Playwright browsers on the author's machine (if env not set)

SUITES = ("Project", "scripts")
SUITE_TITLES = {"Project": "Project", "scripts": "Scripts"}
RANK = {"passed": 0, "skipped": 1, "failed": 2, "error": 3}

# Short Ukrainian names of the claims (titles of docs/specs/claims-ledger.md, shortened).
CLAIM_NAMES = {
    "C1": "Оцінка опанування та її пояснення (E1, E3)",
    "C2": "Пояснення рекомендацій селектора (E2, E3)",
    "C3": "Діагностика типових помилок (E4)",
    "C4": "LLM-тьютор із запобіжниками й мітками (E5)",
    "C5": "Пояснення за адресатом (учень, учитель)",
    "C6": "Прозорість і нагляд учителя (E0)",
    "C7": "Захист даних і безпека",
    "C8": "Робота без LLM (тьютор на правилах)",
    "C9": "Зміст, відібраний за критеріями K1–K7",
    "C10": "Пояснення як об’єкти навчання в методиці",
    "C11": "Симульована (на основі LLM) експертиза",
}

HEADER = [
    "% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.",
    "% Команда: {command}",
    "% Набори тестів: cd Project && INS_E2E=1 python -m pytest -q --junitxml=<tmp> (з тестами в браузері);",
    "%   python -m pytest scripts/tests -q -m \"not network\" --rootdir=. --junitxml=<tmp> (з кореня репозиторію).",
    "% Ключові тести — стовпець tests у docs/specs/traceability.csv; тест «пройдено», якщо пройдено всі його випадки.",
]


class MissingTestError(LookupError):
    """A test id listed in traceability.csv is not in the JUnit XML."""


class SuiteFailedError(RuntimeError):
    """A suite has failing or erroring tests."""


# --- parsing -------------------------------------------------------------------

def parse_junit(xml_text):
    """{'cases': {(classname, name): status}, 'totals': {collected, passed, skipped, failed}}.

    status is passed / skipped / failed / error; duplicates keep the worst status;
    errors count as failed in the totals."""
    root = ET.fromstring(xml_text)
    cases = {}
    for tc in root.iter("testcase"):
        key = (tc.get("classname", ""), tc.get("name", ""))
        tags = {child.tag for child in tc}
        if "error" in tags:
            st = "error"
        elif "failure" in tags:
            st = "failed"
        elif "skipped" in tags:
            st = "skipped"
        else:
            st = "passed"
        if key not in cases or RANK[st] > RANK[cases[key]]:
            cases[key] = st
    vals = list(cases.values())
    totals = {
        "collected": len(vals),
        "passed": vals.count("passed"),
        "skipped": vals.count("skipped"),
        "failed": vals.count("failed") + vals.count("error"),
    }
    return {"cases": cases, "totals": totals}


def parse_traceability(csv_text):
    """[(claim_id, [test ids])] in file order."""
    rows = []
    for r in csv.DictReader(io.StringIO(csv_text)):
        ids = [t.strip() for t in (r.get("tests") or "").split(";") if t.strip()]
        rows.append((r["claim_id"].strip(), ids))
    return rows


# --- mapping -------------------------------------------------------------------

def node_key(test_id):
    """'Project/tests/test_x.py::K::t' -> ('Project', 'tests.test_x.K', 't'); file-level ids give name None.

    Project runs with rootdir Project/ (classname 'tests.…'); scripts with rootdir = repository root
    (classname 'scripts.tests.…')."""
    parts = test_id.split("::")
    path = parts[0].replace(BS, "/")
    if path.startswith("Project/"):
        suite, rel = "Project", path[len("Project/"):]
    elif path.startswith("scripts/"):
        suite, rel = "scripts", path
    else:
        raise MissingTestError(f"unknown suite for test id {test_id!r}")
    if not rel.endswith(".py"):
        raise MissingTestError(f"test id {test_id!r} does not name a .py file")
    module = rel[:-3].replace("/", ".")
    classname = ".".join([module] + parts[1:-1]) if len(parts) > 1 else module
    name = parts[-1] if len(parts) > 1 else None
    return suite, classname, name


def resolve(test_id, results):
    """Statuses of all JUnit cases matching test_id; MissingTestError if there are none."""
    suite, classname, name = node_key(test_id)
    cases = results[suite]["cases"]
    if name is None:
        found = [st for (cn, _n), st in cases.items() if cn == classname or cn.startswith(classname + ".")]
    else:
        found = [st for (cn, n), st in cases.items()
                 if cn == classname and (n == name or n.startswith(name + "["))]
    if not found:
        raise MissingTestError(f"test id not found in the {suite} JUnit XML: {test_id}")
    return found


def key_status(statuses):
    if all(s == "passed" for s in statuses):
        return "passed"
    if any(s in ("failed", "error") for s in statuses):
        return "failed"
    return "skipped"


def claim_rows(trace_rows, results):
    """[{'claim', 'listed', 'passed', 'skipped', 'ids'}] for every claim that lists tests."""
    out = []
    for cid, ids in trace_rows:
        if not ids:
            continue
        sts = [key_status(resolve(t, results)) for t in ids]
        out.append({"claim": cid, "listed": len(ids), "passed": sts.count("passed"),
                    "skipped": sts.count("skipped"), "ids": ids})
    return out


def key_totals(rows, results):
    """Unique key test ids over all claims: total, passed, skipped."""
    ids = sorted({t for r in rows for t in r.get("ids", [])})
    if not ids:   # rows built without ids (tests): fall back to the row sums
        return {k: sum(r[k] for r in rows) for k in ("listed", "passed", "skipped")}
    sts = [key_status(resolve(t, results)) for t in ids]
    return {"listed": len(ids), "passed": sts.count("passed"), "skipped": sts.count("skipped")}


BROWSER_PREFIX = "tests.e2e"      # Project/tests/e2e: browser tests (Playwright), run with INS_E2E=1
LIVE_PREFIX = "tests.live"        # Project/tests/live: real LLM calls (INS_LIVE_LLM=1), never run in the summary


def _under(classname, prefix):
    return classname == prefix or classname.startswith(prefix + ".")


def project_breakdown(project):
    """Browser e2e cases (collected, passed) and the Project skips split into live-LLM and other (R1-021)."""
    cases = project["cases"]
    browser = [st for (cn, _n), st in cases.items() if _under(cn, BROWSER_PREFIX)]
    skipped = [cn for (cn, _n), st in cases.items() if st == "skipped"]
    live = sum(1 for cn in skipped if _under(cn, LIVE_PREFIX))
    return {"browser_collected": len(browser), "browser_passed": browser.count("passed"),
            "skipped_live": live, "skipped_other": len(skipped) - live}


def ensure_browser_tests_ran(results):
    """The summary reports the browser e2e tests as run: a skipped or absent e2e case is an error, not a skip."""
    b = project_breakdown(results["Project"])
    if b["browser_collected"] == 0:
        raise SuiteFailedError("no browser e2e tests (tests/e2e) in the Project JUnit XML; "
                               "run the Project suite with INS_E2E=1")
    if b["browser_passed"] != b["browser_collected"]:
        raise SuiteFailedError(f"browser e2e tests did not run ({b['browser_passed']} of {b['browser_collected']} "
                               "passed): install Playwright browsers (PLAYWRIGHT_BROWSERS_PATH) and run with INS_E2E=1")


def ensure_green(results):
    bad = [f"{suite}: {cn}::{n} ({st})" for suite in SUITES if suite in results
           for (cn, n), st in sorted(results[suite]["cases"].items()) if st in ("failed", "error")]
    empty = [suite for suite in SUITES if suite in results and results[suite]["totals"]["collected"] == 0]
    if bad or empty:
        msg = "; ".join(bad + [f"{s}: no tests collected" for s in empty])
        raise SuiteFailedError(f"suites are not green, nothing written: {msg}")


# --- formatting ----------------------------------------------------------------

def ua_int(n):
    """Integer in Ukrainian typesetting: five or more digits grouped by thin spaces (12\\,295)."""
    s = str(int(n))
    if len(s) < 5:
        return s
    groups = []
    while s:
        groups.insert(0, s[-3:])
        s = s[:-3]
    return (BS + ",").join(groups)


def tex_escape(s):
    for ch in ("%", "&", "#", "_", "$"):
        s = s.replace(ch, BS + ch)
    return s


def header(command):
    return "\n".join(HEADER).replace("{command}", command)


def render_macros(results, rows, command):
    lines = [header(command),
             "% Макроси — голі числа (тонкий пробіл у тисячах); узгоджену форму іменника додає проза.",
             "% TestsKey… — унікальні ідентифікатори ключових тестів з traceability.csv (C1–C11).",
             ""]

    def nc(name, value, comment):
        lines.append(BS + "newcommand{" + BS + name + "}{" + value + "}% " + comment)

    for suite in SUITES:
        t = results[suite]["totals"]
        title = SUITE_TITLES[suite]
        where = "Project/" if suite == "Project" else "scripts/tests (-m \"not network\")"
        nc(f"Tests{title}Collected", ua_int(t["collected"]), f"{where}: зібрано тестів")
        nc(f"Tests{title}Passed", ua_int(t["passed"]), f"{where}: пройдено")
        nc(f"Tests{title}Skipped", ua_int(t["skipped"]), f"{where}: пропущено")
        nc(f"Tests{title}Failed", ua_int(t["failed"]), f"{where}: не пройдено (з помилками)")
    b = project_breakdown(results["Project"])
    nc("TestsProjectBrowserCollected", ua_int(b["browser_collected"]),
       "Project/tests/e2e: наскрізні тести в браузері (INS_E2E=1), зібрано")
    nc("TestsProjectBrowserPassed", ua_int(b["browser_passed"]), "Project/tests/e2e: з них пройдено")
    nc("TestsProjectSkippedLive", ua_int(b["skipped_live"]),
       "Project/tests/live: пропущено (реальні виклики LLM, INS_LIVE_LLM=1, у зведенні не запускаються)")
    k = key_totals(rows, results)
    nc("TestsKeyTotal", ua_int(k["listed"]), "ключові тести (унікальні) з traceability.csv")
    nc("TestsKeyPassed", ua_int(k["passed"]), "з них пройдено")
    nc("TestsKeySkipped", ua_int(k["skipped"]), "з них пропущено")
    nc("TestsClaims", ua_int(len(rows)), "твердження, для яких у traceability.csv указано тести")
    return "\n".join(lines) + "\n"


def render_table(rows, command, results=None):
    """In-text longtable (D51, D56): caption and label in the first head, the head row (\\thd cells) repeated after
    \\tablecontinued; cell padding from the class (2 pt, D57)."""
    head = ("  " + " & ".join(BS + "thd{" + c + "}" for c in ("Код", "Твердження", "Ключових тестів", "Пройдено"))
            + " " + BS + BS + " " + BS + "hline")
    lines = [header(command), "",
             BS + "begin{longtable}{|p{1.1cm}|>{" + BS + "raggedright" + BS + "arraybackslash}p{9.0cm}"
             + "|p{2.0cm}|p{2.0cm}|}",
             "  " + BS + "caption{Ключові автоматизовані тести за твердженнями}" + BS + "label{tab:test-summary}"
             + BS + BS,
             "  " + BS + "hline", head, "  " + BS + "endfirsthead",
             "  " + BS + "tablecontinued{4}", "  " + BS + "hline", head, "  " + BS + "endhead"]
    for r in rows:
        name = tex_escape(CLAIM_NAMES.get(r["claim"], "–"))
        lines.append(f"  {r['claim']} & {name} & {ua_int(r['listed'])} & {ua_int(r['passed'])} "
                     + BS + BS + " " + BS + "hline")
    if results is not None:
        k = key_totals(rows, results)
        lines.append("  " + BS + "multicolumn{2}{|l|}{Усього (унікальних тестів)} & "
                     f"{ua_int(k['listed'])} & {ua_int(k['passed'])} " + BS + BS + " " + BS + "hline")
    lines.append(BS + "end{longtable}")
    return "\n".join(lines) + "\n"


# --- running -------------------------------------------------------------------

def run_suite(suite, root, xml_path):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    if suite == "Project":
        # R1-021: browser e2e tests run too (a missing browser makes them skip -> ensure_browser_tests_ran fails)
        env["INS_E2E"] = "1"
        env.setdefault("PLAYWRIGHT_BROWSERS_PATH", DEFAULT_BROWSERS)
        env.pop("INS_LIVE_LLM", None)
        cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml_path}"]
        cwd = Path(root) / "Project"
    else:
        cmd = [sys.executable, "-m", "pytest", "scripts/tests", "-q", "-m", "not network",
               "-p", "no:cacheprovider", "--rootdir=.", f"--junitxml={xml_path}"]
        cwd = Path(root)
    proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if proc.returncode not in (0, 1) or not Path(xml_path).exists():
        raise SuiteFailedError(f"{suite}: pytest exited with {proc.returncode}\n{proc.stdout[-2000:]}{proc.stderr[-2000:]}")
    tail = (proc.stdout.strip().splitlines() or [""])[-1]
    print(f"{suite}: {tail}")
    return Path(xml_path).read_text(encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-xml", help="use this JUnit XML instead of running the Project suite")
    ap.add_argument("--scripts-xml", help="use this JUnit XML instead of running the scripts suite")
    ap.add_argument("--traceability", default=str(ROOT / TRACE_REL))
    ap.add_argument("--out-dir", default=str(ROOT / OUT_REL))
    ap.add_argument("--root", default=str(ROOT))
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    command = "python scripts/thesis/gen_test_summary.py" + ("" if not argv else " " + " ".join(argv))

    try:
        with tempfile.TemporaryDirectory() as tmp:
            texts = {}
            for suite, given in (("Project", a.project_xml), ("scripts", a.scripts_xml)):
                if given:
                    texts[suite] = Path(given).read_text(encoding="utf-8")
                else:
                    texts[suite] = run_suite(suite, a.root, Path(tmp) / f"{suite}.xml")
        results = {s: parse_junit(texts[s]) for s in SUITES}
        ensure_green(results)
        ensure_browser_tests_ran(results)
        trace = parse_traceability(Path(a.traceability).read_text(encoding="utf-8"))
        rows = claim_rows(trace, results)
    except (MissingTestError, SuiteFailedError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in (("test_summary.tex", render_table(rows, command, results)),
                       ("test_macros.tex", render_macros(results, rows, command))):
        (out / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {out / name}")
    for s in SUITES:
        print(f"{s}: {results[s]['totals']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
