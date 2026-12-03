# writer-s2-4 state

Agent: writer-s2-4 (claude-opus-5-5, effort high). Started/resumed 2026-11-30 (resumed after usage-limit reset; no earlier state file existed).

## Task
Write section 2.4 «Заземлення й маркування відповідей тьютора на основі великої мовної моделі», `my_thesis/chapters/ch2/s2-4.tex` (stub).
Spec s2-4: 560–620 prose words; 3 pages; >=6 unique citations; required keys liffiton2023, kazemitabaar2024, bastani2025, turpin2023, denny2024; labels sec:2-4, fig:tutor-pipeline, tab:evidence-packet, tab:guards; refers app:explanations; claims C4, C8.
Procedure: docs/plans/2026-11-30-writer-brief-ch2-ch3.md. Scratch: C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\th-s2-4. No commits.

## Reading list
- [ ] style-guide.md, glossary.md, sections.yaml entry, thesis-framing, claims-ledger (C4, C8), traceability.csv
- [ ] xai-design.md (E5), software-spec.md (WP7b)
- [ ] Project/ai_tutor.py, guards.py, app.tutor_inputs, tests test_ai_tutor.py, test_guards.py
- [ ] notes.md of cited keys
- [ ] ch1 s1-2, s1-3 (what not to repeat), s2-2

## Done
- Reading done (style guide, brief, C4/C8, traceability: both claims implemented by WP7b, tests listed; xai-design §7; ai_tutor.py, guards.py, app.tutor_inputs, explain E5; notes of liffiton2023, kazemitabaar2024, bastani2025, turpin2023, denny2024, greshake2023, owasp2025).
- Real fallback run: `cd Project && python -I -X utf8 <scratch>/s2-4-demo/rule_demo.py <Project>` (script: scratchpad/s2-4-demo/rule_demo.py; temp DB via INS_DB_PATH, GEMINI_API_KEY/GEMINI_MODELS popped after import, seed user `student`, task slug for-range-01, code `n = int(input())\nfor i in range(1, n):\n    print(i)`, browser results reproduced with CPython per test stdin; then /api/check, then /api/chat twice). Output in scratchpad/s2-4-demo/out.txt. Results: reply 1 (allowed level 1, fallback_reason llm_disabled): diag:M-RANGE-01 + hint:1 + level; reply 2 (allowed 2): diag:M-RANGE-01 + hint:2 «range(a, b) дає числа від a до b, але саме b не включає.» + level line; label «Підказка системи (без ШІ)»; why «Підказку сформовано правилами системи: результат перевірки, підказка до завдання, твій прогрес у темі.»; packet ids task, concept, level, check, diag:M-RANGE-01, diag:M-OUT-01, hint:1, hint:2, example:1, code:L1..L3, output.

## Decisions / findings
- Citations planned (7): liffiton2023 #4,#5,#9; kazemitabaar2024 #4,#7; bastani2025 #5; denny2024 #7,#9; turpin2023 #4,#6,#9; greshake2023 #1,#9; owasp2025 #4,#5,#6.
- Spec–code mismatches: (1) V-2 in code checks reply AND explanation (spec: reply only); (2) rule-based reply adds the E3 «що далі» line (id level) after diagnosis + hint (spec: up to two parts, E3 only if neither exists); (3) extra fallback reason `internal_error` in code, absent from spec list; (4) sections.yaml content quotes label «згенеровано ШІ, може бути неточним» — code: «Згенеровано ШІ, може бути неточним»; rules label is «Підказка системи (без ШІ)», why-text «Підказку сформовано правилами системи: …».
- E5 labels quoted exactly from explain.py.

- Draft written: my_thesis/chapters/ch2/s2-4.tex, my_thesis/figures/tikz/tutor-pipeline.tex (3 run-in subsections, fig + 2 tables).
- Word count 613 (scratchpad/s2-4-demo/wc.py: checks.tex.detex, floats/headings/comments/cites removed).
- Scratch build exit 0, no undefined refs/cites, no overfull/missing chars from s2-4; pages 51–54 in current tree (span 4 = pages+1); floats on the page after first reference.
- check_thesis --mode draft --section s2-4: 0 fail; C10 warn 2 unknown words «недовіреного», «неіснуючими» (whitelist candidates).
- AI-use log line appended (docs/logs/ai-use/writer-s2-4.jsonl).
- Note: one early coordinate tweak of tutor-pipeline.tex was made with sed (no backslash content touched); all later edits with Edit.

## Status: DONE (2026-11-30), awaiting main-session review. No commits.
