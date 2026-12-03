# sim-policy-report — state: DONE

## Goal
Make `tab:sim-sensitivity` and `tab:sim-policies` (generated/sim_tables_extra.tex) reportable; add end-of-session reasons.
No commits, no git add (main session verifies and commits).

## Done
- TDD: 3 tests in scripts/tests/test_simulate_learners.py; red 3 failed/17 passed (KeyError end_reason) -> green 20 passed.
- Code: sim_generator.simulate_learner returns end_reason (R-3/R-END = rule_id of final no-task decision; fixed
  all_tasks/all_mastered; max_visits); sim_metrics.policy_summary adds end_reasons, learners_one_concept_only;
  sim_output.extras_tex: END_REASONS_UK rows (raises on unlabelled reason), «N з 200» counts, «–» where a reason does
  not belong to the policy, new caption (описово; hand-over to teacher), header «Показник», columns 9.8/2.6/2.6 cm;
  sensitivity caption: «A-BKT» (undefined in thesis) -> «розрахунок за моделлю без учнів; ... решта~– апріорні значення
  системи»; single value when a range has lo == hi (P(L0) row: 0,79 instead of 0,79–0,79).
- Regenerated seed 42/200; --check exit 0 (run twice, after final column tweak too).
  adaptive end_reasons {R-3:132, R-END:68}, one concept 145/200; fixed {all_tasks:199, all_mastered:1}, one concept 0.
  results.json identical apart from new keys (scratchpad/json_identity.py). sim_macros.tex, sim_tables.tex byte-identical.
- Full suite 1263 passed, 5 deselected.
- Thesis: app-artefacts.tex new \section{Додаткові результати моделювання (описово)} (5 sentences + \input) before
  «Відтворення…»; s2-6.tex: table ref in TT-14 sentence + 2 sentences.
- Checks: check_thesis s2-6, app:artefacts 0 fail 0 warn; check_thesis_paths exit 0; scratch build exit 0, 0 overfull,
  no undefined refs. Main text unchanged vs baseline (ch2-concl p.69, ch3 p.71, main text 80 pp both); appendix +2 pp
  (PDF 214 -> 216). Tables Ж.1 p.151, Ж.2 p.152.
- AI-use log: 2 lines in docs/logs/ai-use/sim-policy-report.jsonl.
