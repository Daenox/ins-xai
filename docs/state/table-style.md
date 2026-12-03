# table-style (T7) state

Task: plan docs/plans/2026-12-02-author-revisions.md T7. Write scripts/thesis/table_style.py + scripts/tests/test_table_style.py
(TDD), dry run on a scratch copy of my_thesis/chapters + appendices. PHASE 1: do NOT modify any .tex under my_thesis/.
Phase 2 (only after main's message): apply to real files.

Scratch: C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\table-style\

## Done
- (nothing yet) read plan, D56, D57, sty (\tablecontinued, kdputable caption format), surveyed hand-written tables/figures.

## In progress
- survey script, then tests, then implementation

## Next steps
1. tests (scripts/tests/test_table_style.py), watch fail
2. implement scripts/thesis/table_style.py
3. dry run in scratch, diff, label check, pytest -m "not network"
4. AI-use log line, mark DONE, SubagentHandback report

## Findings
- 18 `table` floats ([!htb] one [p] = И.7 worksheet), ~25 hand-written longtables already with \tablecontinued but plain head cells, figures already [!htb]+\centering.
- Longtables wrapped in `{\setlength{\tabcolsep}{3pt}` ... `\end{longtable}}` (app-curriculum) and `\begingroup\setlength{\tabcolsep}{4pt}` (app-delphi); table floats have inline `\setlength{\tabcolsep}{3pt}` (app-curriculum:282).

## Update (phase 1 progress)
- scripts/tests/test_table_style.py (47 tests) and scripts/thesis/table_style.py written; tests pass.
- NOTE: bash heredocs halve backslashes in this harness; edit LaTeX-bearing strings with the Edit tool only.
- Dry run scratch: .../scratchpad/table-style/{orig,work}; remaining: re-run after fix (parse_head allows `% TT:` after caption row), diff, label check, full pytest, ai_log, report.

## Update 2 (phase 1 nearly done)
- AI-use line logged (docs/logs/ai-use/table-style.jsonl). parse_head fixed for `% TT:` after caption row. 47 tests pass.
- Dry run (fresh copy): 55 blocks changed in 20 files, 3 flagged: tab:xai-taxonomy (cline, s1-3), tab:guards (cline, app-explanations), tab:lessons-ai-sheet (worksheet). Labels 93=93, % src/TT 402=402, cites 551=551, second run: 0 changes.
- Scratch compile of the converted copy: scratchpad/table-style/build1 (latexmk running). \thd already in the sty (l. 271).
- Remaining: read compile log, full pytest -m "not network", final report via SubagentHandback. Mark DONE after report.

## Update 3: PHASE 1 DONE (waiting for main's go for phase 2)
- Diff: scratchpad/table-style/table-style.diff (+ report.txt, check_labels.py). Scratch build of the converted copy (build1): 0 TeX errors, 0 undefined refs, 223 pages, layout_audit T1=T2=0 (layout-audit-after.md).
- Full pytest (-m "not network"): 1448 passed, 5 failed: test_evidence_lines_exist (known) and 4 in test_simulate_learners.py (gen-style work in progress, not table_style).
- Phase 2: `python scripts/thesis/table_style.py --root my_thesis --write` after T5 commit; flagged blocks (3) are for a human: tab:xai-taxonomy (s1-3, cline), tab:guards (app-explanations, cline in body only), tab:lessons-ai-sheet (И.7).
- Phase 2 needs main's message; table-style files only: scripts/thesis/table_style.py, scripts/tests/test_table_style.py, this state file, docs/logs/ai-use/table-style.jsonl.
Status: PHASE 1 DONE.

## PHASE 2 (GO received; base commit dec58bd)
Steps: (1) run tool --write on my_thesis + phase2.diff, second run 0 changes, check_labels; (2) hand-convert tab:xai-taxonomy, tab:guards, tab:lessons-ai-sheet; check tab:expl-trace font;
(3) build_thesis, check_thesis draft, layout_audit before/after, pytest; (4) main.aux \newlabel diff (before copy: scratchpad/table-style/main.aux.before); (5) ai_log, DONE, report.
Done so far: saved main.aux.before.
step1 done (55 changes, 2nd run 0, labels/src/cites equal)
step2a done: tab:xai-taxonomy, tab:guards hand-converted (cline kept in body)
step2b done: tab:lessons-ai-sheet -> in-text group with captionof (3 tabulars kept); next: expl-trace font check, build
step3a: build OK (225 pages, only known 163pt overfull)
step3b: layout audit before G1e/5w I2e/7w F0e/6w (3e/18w) -> after G1e/6w I2e/6w F0e/5w T0 (3e/17w); aux: 141 labels, 0 numbers changed, 47 anchor-only changes
step5: ai_log phase 2 line written; waiting for pytest_phase2 then report

## PHASE 2 DONE
Tool applied (55 blocks), 3 flagged blocks converted by hand. Build ok 225 pp; C07 pass; layout 3e/17w; pytest 1457 passed; aux: 0 number changes. Diff: scratchpad/table-style/phase2.diff. Status: DONE.
