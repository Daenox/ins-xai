# writer-s2-6 — state

Status: DONE (2026-12-01). Agent writer-s2-6 (claude-opus-5-5, effort high). No commits / git add.

## Task
Part 1 (TDD): `scripts/thesis/gen_test_summary.py` + `scripts/tests/test_gen_test_summary.py` ->
`my_thesis/generated/test_summary.tex` (tab:test-summary) and `my_thesis/generated/test_macros.tex`.
Part 2: section 2.6 `my_thesis/chapters/ch2/s2-6.tex` (brief docs/plans/2026-11-30-writer-brief-ch2-ch3.md,
sections.yaml s2-6).

## Result
- Generator: runs `cd Project && python -m pytest -q --junitxml=<tmp>` and
  `python -m pytest scripts/tests -q -m "not network" --rootdir=. --junitxml=<tmp>` (PYTHONUTF8=1), parses JUnit XML,
  maps traceability.csv `tests` ids per claim; missing id -> MissingTestError, failures -> SuiteFailedError, nothing
  written in either case. Options --project-xml/--scripts-xml/--traceability/--out-dir for reuse of XML.
  Decisions: --rootdir=. so scripts classnames are scripts.tests.*; Project classnames tests.*; file-level id
  (C11 has two) = all cases of the file; parametrised names match name[...]; key test passed iff all cases passed;
  TestsKey* = unique ids over claims; table: Код | Твердження (short UA names, CLAIM_NAMES) | Ключових тестів |
  Пройдено + total row; skips explained in prose.
- Unit tests: 19 (written first, watched fail: ModuleNotFoundError; later table change: 2 red then green).
- Real run (final): Project 518 collected / 516 passed / 2 skipped (e2e, INS_E2E) / 0 failed; scripts 873 passed /
  5 deselected (network); key tests 87 unique, 86 passed (C10 e2e skipped). Output single backslashes verified.
- Section: 420 prose words (scratchpad wc.py from s2-4), span p58–p60 = 3 pages in scratch build, 3 unique cites
  (doshi-velez2017 #9 #11, pelanek2017 #1 #13 #14, corbett1995 #2). check_thesis --section s2-6: 0 fail, 0 warn.
  Build: exit 0, no undefined refs/cites, no overfull, no missing chars.
- Deviation: once moved the line `\input{generated/sim_tables}` with a Python heredoc (file re-read: intact).
- AI log: docs/logs/ai-use/writer-s2-6.jsonl (2 lines: code, text).

## Open items for main session
- Style guide label «… а не дані реальних учнів» conflicts with s2-6 warn regex 'реальн\w*\s+учн'; used
  «згенерованих даних; жоден учень участі не брав».
- Per-cent spacing: used `\SimReplayEq\%` (style guide §4, no space); sim_tables.tex uses `\,\%`, sim_macros comment
  suggests `~\%` — inconsistent.
- app:artefacts should list the commands (gen_test_summary.py, simulate_learners.py) and result files;
  app:traceability the claim–test matrix. Both are stubs.
- Section text says Project skips are e2e browser tests — true for this run; re-check if the counts change.
- Page span depends on s2-5 floats (was 5 pages when s2-5's fig 2.9 landed in 2.6).
