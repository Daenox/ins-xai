"""Перевірка узгодженості docs/specs/traceability.csv і docs/specs/claims-ledger.md.

Перевіряє: 10 колонок і рядки C1..C11; непорожні списки; мітки існують у my_thesis/specs/sections.yaml;
кожне твердження, яке sections.yaml приписує розділу, має мітку цього розділу в CSV; назви тестів є в
docs/specs/software-spec.md; формулювання (UA) у CSV і реєстрі тверджень збігаються; поля реєстру мають
фіксований порядок; у найсильніших формулюваннях немає літеральних чисел; кожне заборонене формулювання
має щонайменше два слова; статус кожного твердження допустимий (planned, implemented, verified) і однаковий у CSV
та реєстрі.

Usage:  PYTHONUTF8=1 python scripts/spec/check_claims.py      (exit 1, якщо є проблеми)
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COLUMNS = ["claim_id", "claim_ua", "requirement_ids", "features", "modules", "tests",
           "delphi_proposal", "thesis_labels", "priority", "status"]
LEDGER_FIELDS = ["Claim (UA)", "Evidence type", "Strongest allowed wording (UA)", "Required qualifiers",
                 "Forbidden wordings (UA)", "Thesis labels", "Delphi proposals", "Status"]
# життєвий цикл статусу (claims-ledger.md, п. 5): planned -> implemented -> verified
STATUSES = ("planned", "implemented", "verified")
# тести, визначені поза software-spec.md (Delphi-протокол, робочий приклад BKT)
EXTERNAL_TEST_PREFIXES = ("scripts/tests/test_delphi", "scripts/tests/test_bkt_worked_example")


def check(root=ROOT):
    root = Path(root)
    problems = []
    with open(root / "docs/specs/traceability.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or list(rows[0].keys()) != COLUMNS:
        return [f"columns: {list(rows[0].keys()) if rows else 'no rows'}"]
    ids = [r["claim_id"] for r in rows]
    if ids != [f"C{i}" for i in range(1, 12)]:
        problems.append(f"ids: {ids}")
    for r in rows:
        if None in r.values() or None in r:
            problems.append(f"{r['claim_id']}: wrong field count")
        for k in ("requirement_ids", "features", "modules", "tests", "delphi_proposal", "thesis_labels"):
            if not (r[k] or "").strip():
                problems.append(f"{r['claim_id']}: empty {k}")

    sy_text = (root / "my_thesis/specs/sections.yaml").read_text(encoding="utf-8")
    labels_known = set(re.findall(r'"((?:sec|tab|fig|eq|lst|app):[a-z0-9-]+)"', sy_text))
    for r in rows:
        for lab in r["thesis_labels"].split("; "):
            if lab not in labels_known:
                problems.append(f"{r['claim_id']}: label not in sections.yaml: {lab}")
    pattern = r'labels: \["(sec:[a-z0-9-]+)"[^\n]*\n(?:[^\n]*\n){0,6}?\s*claims: \[([^\]]*)\]'
    sec_claims = {m.group(1): [c.strip() for c in m.group(2).split(",") if c.strip()]
                  for m in re.finditer(pattern, sy_text)}
    if not sec_claims:
        problems.append("no section claims parsed from sections.yaml")
    by_id = {r["claim_id"]: r for r in rows}
    for sec, claims in sec_claims.items():
        if sec == "sec:conclusions":
            continue
        for c in claims:
            if c not in by_id:
                problems.append(f"sections.yaml {sec} lists unknown claim {c}")
            elif sec not in by_id[c]["thesis_labels"].split("; "):
                problems.append(f"sections.yaml {sec} lists {c}, but CSV row {c} lacks label {sec}")

    sdd = (root / "docs/specs/software-spec.md").read_text(encoding="utf-8")
    for r in rows:
        for t in r["tests"].split("; "):
            if t.startswith(EXTERNAL_TEST_PREFIXES):
                continue
            name = t.split("::")[-1] if "::" in t else Path(t).name
            if name not in sdd:
                problems.append(f"{r['claim_id']}: test not in software-spec.md: {t}")

    led = (root / "docs/specs/claims-ledger.md").read_text(encoding="utf-8")
    for r in rows:
        if f"- **Claim (UA):** {r['claim_ua']}\n" not in led:
            problems.append(f"{r['claim_id']}: ledger wording differs from CSV")
    heads = re.findall(r"^### (C\d+) — ", led, flags=re.M)
    if heads != ids:
        problems.append(f"ledger headings: {heads}")
    for block in re.split(r"^### ", led, flags=re.M)[1:]:
        cid = block.split(" ", 1)[0]
        got = re.findall(r"^- \*\*([^*]+):\*\*", block, flags=re.M)
        if got != LEDGER_FIELDS:
            problems.append(f"ledger fields in {cid}: {got}")
        forb = re.search(r"^- \*\*Forbidden wordings \(UA\):\*\*\n((?:  - .*\n)+)", block, flags=re.M)
        if not forb:
            problems.append(f"{cid}: no forbidden wordings")
        else:
            for line in forb.group(1).splitlines():
                if len(line[4:].split()) < 2:
                    problems.append(f"{cid}: forbidden wording is a single word: {line.strip()}")
    led_status = {b.split(" ", 1)[0]: (re.findall(r"^- \*\*Status:\*\* (\S+) \(", b, flags=re.M) or [""])[0]
                  for b in re.split(r"^### ", led, flags=re.M)[1:]}
    for r in rows:
        if r["status"] not in STATUSES:
            problems.append(f"{r['claim_id']}: unknown status {r['status']!r} (allowed: {', '.join(STATUSES)})")
        elif led_status.get(r["claim_id"]) != r["status"]:
            problems.append(f"{r['claim_id']}: status {r['status']} in CSV, {led_status.get(r['claim_id'])!r} in ledger")
    for m in re.finditer(r"^- \*\*Strongest allowed wording \(UA\):\*\* (.*)$", led, flags=re.M):
        txt = re.sub(r"(7–9|P1–P8|K1–K7|9 ІФО)", "", m.group(1))
        if re.search(r"\d", txt):
            problems.append(f"literal digit in strongest wording: {m.group(1)[:80]}")
    return problems


def main():
    problems = check()
    print("OK: traceability.csv and claims-ledger.md are consistent" if not problems else "PROBLEMS:")
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
