# writer-s3-1 — state

Status: DONE (started 2026-11-30, resumed twice after usage-limit cut-offs, finished 2026-12-01)

## Task
Write section 3.1 «Методика використання системи на уроках інформатики в 7–9 класах» in `my_thesis/chapters/ch3/s3-1.tex` (currently a stub), per `docs/plans/2026-11-30-writer-brief-ch2-ch3.md` and the spawn prompt.
- 1100–1320 prose words, 5–6 pages (span ≤ 7), ≥ 10 unique citations.
- Required keys: mon-letter-2026, kmu898-2020, kharchenko2026, kharchenko2026b, hattie2007, shute2008, sweller1988, wood1976, biggs1996, bull2016.
- Labels: sec:3-1, tab:lesson-flow, tab:ai-modes, fig:explanation-learning-cycle (new TikZ `my_thesis/figures/tikz/explanation-learning-cycle.tex`).
- Ref app:lessons (stub; report needed content). Claims C10, C6. Reuse A, B.
- No Delphi results: `\stub{результати симульованої експертизи (P6)~– після завершення раундів}`.
- Scratch: C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\th-s3-1
- If scratch build stops on \Tests… macros: replace scratch copy of chapters/ch2/s2-6.tex with placeholder.
- No commit, no git add.

## Plan
1. Read: brief (done), style-guide, glossary, sections.yaml s3-1 + global forbidden, thesis-framing, claims-ledger C10/C6, traceability, lesson-methodology, curriculum-survey, topic-criteria, notes.md of required keys, Project templates/routes for the listed features, ch1/ch2 labels.
2. Outline.
3. Draft s3-1.tex + TikZ figure.
4. Scratch build, render pages, check_thesis.
5. AI-use log; report.

## Reading list / progress
- [x] brief
- [x] style-guide, glossary (§1, §5 terms, §10 UI names)
- [x] sections.yaml s3-1 + global FP
- [x] claims C6, C10 (allowed wording: «Сценарії уроків спираються лише на реалізовані…»; methodology «розроблено/запропоновано»)
- [x] lesson-methodology (main), curriculum-survey §4 (MON table of operations)
- [x] notes.md of all 10 required keys
- [x] Project features: /student (E1 «Чому?», E3 «Що далі?», E2 «Рекомендоване завдання», «А чому не інше завдання?»), course.html «Чому це завдання?», /teacher matrix «Рівні опанування понять» + «Типові помилки (за правилами каталогу)», /teacher/student/<id> «Трасування», «Рішення на момент спроби #n», «Призначення завдань» (override, implemented), /ai-notice «Перш ніж почати», /about-ai «Як працює ШІ»; labels «Згенеровано ШІ, може бути неточним», «Підказка системи (без ШІ)», «На що спирався тьютор:». No per-class LLM switch (OQ-1) -> organisational measure.

## Decisions / findings
- MON letter's table of operations (відбір за умовою ↔ фільтрація ↔ запит, PDF p. 46) has NO notes row; cite only row 20 (the line) and present the correspondence as the methodology's design; report need for a notes row.
- No screenshot (page budget).
- Timings in tab:lesson-flow are design values (label as такі).
- kharchenko2026/b transfer from HTML/CSS marked as author's inference (style guide §7).

## Outline
Intro (aim, status) / Узгодження з результатами навчання / Структура уроку і роль учителя (tab:lesson-flow) / Два режими роботи із ШІ (tab:ai-modes) / Пояснення як об’єкти навчання (fig:explanation-learning-cycle, C10, P6 stub, app:lessons).

## Done
- Figure `my_thesis/figures/tikz/explanation-learning-cycle.tex` (6-node loop + dashed teacher lane; no libraries).
- Section `my_thesis/chapters/ch3/s3-1.tex` drafted; 4 subsections; tab:lesson-flow, tab:ai-modes, fig cycle; P6 stub; refs app:lessons, sec:1-1, 2-1..2-5, 3-2, ch2.
- Word counter: scratchpad/tools31/wc.py (tex.py detex minus table/figure/headings). Latest: 1195 prose words.
- Scratch builds: exit 0, 0 undefined, 0 overfull. check_thesis --section s3-1: 0 fail, 1 warn (P6 stub).
- Trimmed several times for page span: s3-1 starts p.62 (chapter heading page), s3-2 starts p.68 (span 7 = limit).
- No system outputs shown (no example scripts needed).

- Final: 1195 prose words; s3-1 spans pp. 62–67 (6 pages, chapter heading on p. 62); 10 unique citations (all required keys), 21 \cite, all with % src.
- check_thesis --mode draft --section s3-1: exit 0, 0 fail, 1 warn (P6 stub). Claim-specific forbidden wordings (C6, C10): none (grep).
- AI-use log line appended: docs/logs/ai-use/writer-s3-1.jsonl (2026-12-01).

## Open items for main session
- app:lessons needs: 3 full scenarios (lesson-methodology §4.1–4.3: goals, outcomes, 6-stage tables, formative evidence, risks, fallbacks without LLM and without network), routines ПР-1..ПР-8 (§3.3), the «аркуш перевірки ШІ» worksheet (OQ-3), Л0–Л3 lesson types; scenario 2 is on the cut list.
- Missing notes row: mon-letter-2026 PDF p. 46 table of operations (відбір за умовою ↔ фільтрація ↔ запит ↔ перебір елементів масиву). Text currently presents the correspondence as the methodology's own move citing only row 20.
- Self-reuse: A and B cited in 3.1 (C13 pass); Вступ statement must list 3.1.
- Spec–code: no per-class/per-lesson LLM switch (OQ-1) → «без ШІ» mode is organisational (stated in tab:ai-modes).
- No new abbreviations, whitelist words or macros needed.

## Status: DONE (2026-12-01)
