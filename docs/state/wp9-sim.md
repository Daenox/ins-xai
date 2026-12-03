# wp9-sim — state
Status: DONE
Goal: WP9 (docs/specs/software-spec.md §WP9, line ~1053): scripts/sim/*, scripts/tests/test_simulate_learners.py, materials/data/sim/*, my_thesis/generated/sim_macros.tex + sim_tables.tex. No commits, no git add. Project/** read-only. AI log: docs/logs/ai-use/wp9-sim.jsonl (actor wp9-sim, model claude-sonnet-5-5, effort high).
## Design decisions (made after reading modules)
- Files: scripts/sim/{sim_glue,sim_generator,sim_metrics,sim_output,simulate_learners}.py. Glue = replica of Project/app.py compute_state (app imports Flask; spec says no Flask). Optional test cross-checks vs app.compute_state with importorskip.
- Content tasks have str ids -> assign int ids 1..n in file order. concept dicts {id,title,position,prereqs}; tasks {id,concept_id,position,title}.
- Learner: hidden true BKT params uniform in ranges around A-BKT-1..4 (p_l0 .05-.40, p_t .03-.25, p_g .05-.25, p_s .02-.18); per-concept latent L bool; outcome pre-drawn per task; <=K_TRIES distinct tries, duplicates (same hash), abandonment, after_resolved resubmits; navigation q uniform .6-1: follow recommendation w.p. q else random unresolved task.
- Decisions = a state (decision/1 record + mastery records) after every attempt + initial state. Replay: fresh pass from JSON round-tripped log, reversed order, anchor = attempt id; compare canonical JSON.
- E3 CF check: append k fresh correct obs (fake task ids, same concept) to the log, run student_model.trace: reaches theta exactly at k-th; also E1 mastered counterfactual (3 fails on fresh task) vs level_if_next_wrong.
- F4 contrastive: perturb SelectorInput per reason (concept_locked, concept_mastered, resolved_*, not_current_concept, stuck_review); other reasons reported as untested.
- Label flips = downgrades of level between consecutive counted observations per learner-concept; macro = mean per learner-concept with observations.
- Macros: bare numbers, decimal comma as `{,}`, percent sign left to prose; truncated (never rounded up to 100,0).
- Should-items (only after must green): sensitivity grid (pure computation), adaptive vs fixed order.
## Done
- read spec, student_model, selector, explain, content, app.compute_state, kdpu-master.sty caption convention (table env + \caption on top, tabular with \hline; icomma loaded)
## Next
1. write scripts/tests/test_simulate_learners.py (fail), 2. implement modules, 3. run full default run, write materials/data/sim + generated tex, 4. should items, 5. both suites, ai log, DONE.
- implemented sim_glue/generator/metrics/output/simulate_learners + tests file written; now debugging first test run
- 17 tests green (incl. sabotage tests); next: full default run, timing, should-items review, suites, ai log
- (resumed) Full default run done: seed 42, 200 learners on real draft curriculum.json (sha256 86a9bd87...) -> decisions 2728, replay 2728/2728, E3 13640/13640, F4 27855/27855, text violations 0 of 108897 texts, label downgrades 0.0069/learner-concept. Files written: materials/data/sim/results.json, my_thesis/generated/sim_{macros,tables,tables_extra}.tex (extra = should-items: sensitivity grid + adaptive-vs-fixed).
- IN PROGRESS: LuaLaTeX scratch compile (scratchpad/tex/t.tex, TEXINPUTS=my_thesis//) of generated tables. Bug found: in sim_output.py I inserted `>{\raggedright\arraybackslash}` into NON-raw Python strings (\r,\a escapes) -> must be `\raggedright\arraybackslash`. Fixing, then recompile, check overfull boxes (texttt cells in table 2).
- Remaining: cheap content note in results (tasks per concept), run both suites, AI log (docs/logs/ai-use/wp9-sim.jsonl), mark DONE, final report via SubagentHandback.
- fixed raggedright escapes; LuaLaTeX compile clean (no overfull); content note added; regenerated; next: suites + ai log + DONE
- DONE: suites 651 passed (scripts) + 419 passed (Project); ai log written; final report sent
