# writer-app-lessons — state

Status: DONE (started and finished 2026-12-01; resumed once after a usage-limit cut-off)

## Task
Write appendix «Сценарії уроків із використанням системи» (label app:lessons) in `my_thesis/appendices/app-lessons.tex` (currently a stub).
- 3 scenarios (Розгалуження / Повторення / Опрацювання списків), each: grade, topic, «9 ІФО» code, aim, real task titles, 6-stage table matching tab:lesson-flow, formative evidence, risks, fallbacks without LLM and without network (check Pyodide loading in course.html).
- Then Л0–Л3 list, ПР-1…ПР-8 one line each, printable AI check sheet (3 lines, as in s3-1).
- Only existing features; UI strings verbatim in \sysout{}; illustrative text labelled «ілюстративно». 5–8 pages. No lessons were held.
- Build in scratch copy `<scratchpad>/th-applessons`; check_thesis --section app:lessons, 0 fail.
- Edit only the appendix, this state file, docs/logs/ai-use/writer-app-lessons.jsonl. No commit.

## Done
- Read: lesson-methodology (§1.3, 1.7, 3.1–3.5, 4.1–4.3, OQ-3), s3-1.tex, brief, style-guide, sections.yaml entry, kmu898-2020 notes (rows 6,8,9,18,19,20,21,22,26 = codes used), templates (course, student, teacher, teacher_student, ai_notice, about_ai, _tutor_reply), explain.py strings, ai_tutor rule_reply strings, curriculum.json tasks.
- Real outputs: scratch script `<scratchpad>/applessons_tools/real_outputs.py <task_id> <code file>` (temp DB, Flask test client, demo login student, no GEMINI key, _get_client patched). Run from repo root with PYTHONUTF8=1. Codes: bound.py (if-else-02, `if h > 120`), acc.py (accumulators-01, `s = 0` in loop), lst.py (list-filter-sum-03, `x > 10`).
  - if-else-02 E4: «Логічна помилка: на межовому значенні умова в рядку 2 спрацьовує не так, як потрібно. Перевір, що тут має бути: «>» чи «>=».» + «Перевір програму саме на межовому числі: чи має воно задовольняти умову?»; rule tutor: same E4 + hint L1 «Що має вивести програма для зросту рівно 120 см?» + E3 line; label «Підказка системи (без ШІ)»; «Підказку сформовано правилами системи: результат перевірки, підказка до завдання, твій прогрес у темі.»; «Без ШІ тьютор не розуміє запитання, але підказує до поточного завдання.»
  - accumulators-01 E4: «Логічна помилка: у рядку 3 змінна «s» щоразу отримує початкове значення всередині циклу, тож накопичення починається знову. Перенеси це присвоєння перед цикл.»; hint L1 «Де зберігати суму, поки цикл додає числа?»
  - list-filter-sum-03 E4: same boundary text with «рядку 4»; hint L1 «Чи вважається оцінка десять високою?»

- Draft 1 written: my_thesis/appendices/app-lessons.tex (3 scenarios with longtables tab:lessons-s1/s2/s3, tab:lessons-rule-output, tab:lessons-cards, Л0–Л3, ПР-1..8, tab:lessons-ai-sheet [p] float). Checkpoint commit a1dd201 by main session.

- Draft 2 (final): 14 pages -> 9 pages (pp. 97–105 in scratch build: 8 pp. content + 1-page form). Evidence/risks/fallbacks as spanning rows of each scenario longtable; cards, types, routines as longtables; rule-output table dropped (texts quoted inline / on cards).
- Scratch build exit 0; no undefined refs; no overfull boxes in the appendix.
- check_thesis --mode draft --section app:lessons --no-verapdf: exit 0, 0 fail, 0 warn.
- AI-use log appended: docs/logs/ai-use/writer-app-lessons.jsonl.

## Next steps
- None. Report to main session.
3. AI log, report.

## Findings
- Pyodide v0.26.4 loaded from cdn.jsdelivr.net inside a Web Worker (course.html); no service worker / offline mode. On failure: «Не вдалося завантажити Python. Перевірте підключення до інтернету.» Tailwind/Chart.js also from CDN (base.html). => without internet run/check impossible (only browser HTTP cache may help, not guaranteed) -> paper fallback.
- Flags in class matrix are raw strings: `stuck`, `pool_short:<id>`, `pool_exhausted:<id>`.
- No per-class LLM switch (OQ-1): «без ШІ» is organisational.
- Override («Призначення завдань») IS implemented (design note says [should]); «Рішення на момент спроби #n» implemented.
- Topic title in curriculum.json/UI: «Опрацювання списків» (description: «Списки як набори однотипних об’єктів…»); 3.1 uses the long name.
- 2.2.1-3 (design note sc.2) has no kmu898 notes row -> not used.
- Chat rate limit 6 msgs / 60 s per user (CHAT_RATE).
