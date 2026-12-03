# r1-code-lane — state (DONE)

## Task (from main)
Fix hostile-review R1 findings R1-010 (F4: name all missing prerequisites), R1-025 (E4 diagnose same truncated
output as stored), R1-026 (pupil E1 «чому не» reuses E3 wording + pool_short), R1-021 (e2e tests reported in
test macros). TDD. No commits. Don't edit my_thesis/chapters, my_thesis/appendices, CLAUDE.md, .claude/.
Don't run build_thesis.py / check_thesis.py. Re-run sim if F4 numbers change; re-run example scripts; update
evidence pointers, gen_code_listings, specs; run suites, gen_test_summary, gen_macros; AI-use log line at end.

## Status
- [x] R1-010 code+tests: selector.py sorts detail.missing by (position,id); explain.py _join_uk/_locked_text names all
  missing (short form w/o «бо …» if > 25 words); tests in test_selector.py (test_lock_lists_missing_prerequisites_in_curriculum_order)
  and test_explain.py (test_e2_lock_*). Project suites green for those files. Sim check update pending (raise ALL missing).
- [x] R1-025: db.stored_results (single truncation) used by add_attempt and /api/check E4; tests test_check_diagnoses_the_stored_truncated_results, test_stored_results_is_the_single_truncation (test_attempts.py).
- [x] R1-026: explain.py POOL_SHORT_TEXT + _k_condition shared by E1 why_not and E3; tests test_e1_why_not_* in test_explain.py.
- [x] R1-021: e2e passed (2/2, INS_E2E=1, 74 s). gen_test_summary.py: run_suite sets INS_E2E=1 + PLAYWRIGHT_BROWSERS_PATH default, project_breakdown, ensure_browser_tests_ran (fails loudly), macros TestsProjectBrowserCollected/Passed, TestsProjectSkippedLive. Tests in test_gen_test_summary.py (fixture e2e now passed + live skipped).
- [x] R1-009 (generator part) [sim_output.py pct_up/unperturbed/macros/table note; tests in test_simulate_learners.py]: tab:sim-contrastive note + macro for number/share of unperturbed reasons
- [x] R1-031 [sim_generator end_concept_id; sim_metrics.policy_summary(first_concept_id) end_r3_first_concept; macros]: macros for sim coverage (945/2200 pairs) and policy magnitudes (132/200 R-3 in first concept) + denominators
- [x] examples re-run (changed: s2-2-explanations/examples.{txt,json}, s2-3-bkt-selector.txt, s2-4-rule-tutor.txt [warning line gone; run with python -I -X utf8]); app-lessons, s2-3-e4, s3-3-tt13 unchanged
- [x] evidence pointers (csv + EVIDENCE_KEYWORDS: explain 221->232, 241->255, 297->191, 838->865; app 800->802, 852->854)
- [x] gen_code_listings (explain__explain_mastery.py changed)
- [x] specs xai-design.md (§5.4 locked, §5.6 F4 table, E1 why_not), software-spec.md (Stored, selector acceptance)
- [x] sim re-run done: all old metrics identical; NEW policy_comparison.*.end_r3_first_concept (adaptive 132, fixed 0); sim_macros/sim_tables regenerated
- [x] Project suite: 550 passed, 6 skipped (without INS_E2E)
- [x] scripts suite: 1468 passed, 5 deselected
- [x] gen_test_summary: Project 552 passed / 4 skipped (556), scripts 1468; e2e 2/2; macros written
- [x] main's overfull fix: POOL_SHORT_WHY_NOT constant (explain.py:192), listing regenerated; pointers shifted (232->233, 255->256, 865->866)
- [x] gen_macros (TestCount 556); AI log line docs/logs/ai-use/r1-code-lane.jsonl

**DONE** — report handed back to main.

## Findings
- Coordinator added R1-009 + R1-031 mid-task; do them BEFORE the sim re-run so one run covers all.
- R1-010 design: selector sorts detail.missing by (position,id) (curriculum order); explain student text names all;
  sim check_contrastive should raise ALL missing prereqs and expect not locked.

## Sim re-run
Started in background (seed 42, 200 learners); log in scratchpad sim_run.log; old outputs backed up in scratchpad
(results.old.json, sim_*.tex). sim_metrics.check_contrastive concept_locked now raises ALL missing (done).

## Next steps
1. Sim (R1-009/R1-031/R1-010): tests first in scripts/tests/test_simulate_learners.py; then sim_metrics check_contrastive
   (raise all missing), sim_generator end_concept_id/end_concept_first, policy_summary end_r3_first_concept,
   sim_output macros (SimUnperturbed*, SimPairs*, SimAdaptive*, SimFixedMasteredShare, SimPolicyLearners) + table note.
2. Re-run sim in background (11 min). 3. R1-025, R1-026. 4. R1-021.
