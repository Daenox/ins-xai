# thesis-fixes-1 — state

Status: DONE (2026-12-01). Final scratch build (scratchpad/build2): rc=0, 156 pp., 0 overfull, 0 undefined /
Missing character, biber clean; 520 on pp. 15, 59, 66, 139; 518/2/0 on pp. 63, 66; laws dated on p. 83.
Remaining for main: apply RawFeature={-spacekern} in kdpu-master.sty l.36 (defect 3), then rebuild.

## Task (from main session)
Fix four defects from docs/reviews/ai-use-author-review.md §3 (end):
1. Inconsistent Project test counts (2.5 + app. Ж say 520; 2.6 + ch2 conclusions say 518/516) -> one run, generated macros only.
2. Normative bib entries lack full date/number (lit-norm G-3) -> fix make_bib.py / bib fields test-first; regenerate bib.
3. tervo-clemmens2023 title «Acanonical» -> fix at source.
4. s3-2.tex wording on panelist agent tools (SubagentHandback added by harness).
Verify: scripts/tests green; scratch build; PyMuPDF check; check_thesis draft; gen_macros. AI-use log line at end. No git.

## Done
- Defect 1 root cause: two producers ran pytest separately. gen_macros.py \TestCount came from its own
  `pytest --collect-only` (520, later run) while gen_test_summary.py -> test_macros.tex (518/516/2, earlier run).
  Fix: gen_macros.project_test_count() now reads \TestsProjectCollected from my_thesis/generated/test_macros.tex
  (no pytest subprocess). Tests added in scripts/tests/test_gen_macros.py (3 new: from-summary, thin-space, missing->error).
  Text: ch2/conclusions.tex now «Із \TestCount ... пройдено, пропущено (наскрізні тести в браузері...)»;
  stale literal "516 passed" removed from comments of s2-2.tex, s2-5.tex.
  STILL TODO for defect 1: run gen_test_summary.py (both suites) at the END, then gen_macros.py.

- Defect 2 DONE: make_bib.py new _legal(): @legal gets type (meta legal_type) + date (ISO) + number, never year;
  type-with-own-date (top1430, mon-ai2025, kdpu-ai2026) -> type only; EU acts (number in title) -> nothing extra.
  Missing legal_type/ISO date -> ValueError. Tests: scripts/tests/test_lit_make_bib.py (+10). Regenerated
  my_thesis/bib/norm-ua.bib, reg-intl.bib (make_bib --cluster ...). No meta.json changed (all data already there).
- Defect 3 FINDING: meta.json + bib title are correct («A canonical», plain U+0020). Cause = Times New Roman
  space kerning (A+space, y+space) applied by luaotfload; on tight lines the gap after «A» drops to 1.78pt and
  PyMuPDF merges words («Acanonical» p.83, «Asystematic» pp.86, 96). Fix verified in scratch test:
  kdpu-master.sty l.36 `\setmainfont{Times New Roman}[Ligatures=TeX, RawFeature={-spacekern}]` (keeps glyph kerns).
  kdpu-master.sty is NOT in my file list -> propose to main, do not edit.

- Defect 4 DONE: s3-2.tex l.105-107 reworded (own tools = read/write; environment adds a non-removable
  service tool for the report to the main session, no file access; audit scans participant's own messages incl.
  that report for leakage) + source comment lines.

- Regenerated (2026-12-01): gen_test_summary.py -> Project 520 collected / 518 passed / 2 skipped / 0 failed;
  scripts 1116 passed, 0 skipped, 5 deselected. gen_macros.py -> \TestCount 520 (same run). s2-6.tex: removed the
  stale explanation of skipped script tests (now 0).

- Scratch build (scratchpad/build, before the reset): rc=0, 156 pp., 0 overfull, no undefined refs, no Missing
  character, biber no WARN. PyMuPDF: 520 tests in intro p15, 2.5 p59, app p139, concl p66; 2.6 p63 518/2;
  bib p83-84 legal entries dated + numbered; EU acts no «від 2024»; «Acanonical» still p84 (font, see defect 3).
- check_thesis --mode draft --no-verapdf: 0 fails; C05 pass; report identical to committed one (no new warnings).
- Resumed after usage reset (main checkpoint ec05046). New scripts/tests/test_make_public_copy.py appeared ->
  rerun gen_test_summary.py + gen_macros.py, rebuild, re-check numbers.

- Rerun after reset: Project 520/518/2/0 (unchanged); scripts 1147 passed, 0 skipped, 5 deselected (green).
  AI-use line written (docs/logs/ai-use/thesis-fixes-1.jsonl, review pending); gen_macros.py rerun
  (\TestCount 520; AiLog 267/83). Final scratch rebuild in scratchpad/build2 running.

## In progress / next steps
- Then: gen_test_summary.py (both suites) -> gen_macros.py; scratch build; PyMuPDF checks; check_thesis; ai_log.
