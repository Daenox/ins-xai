# gen-style (T6 of docs/plans/2026-12-02-author-revisions.md)

Status: DONE (2026-12-02)

## Task (as given)
T6a (first): AI-use texts in gen_appendices (ai_use_intro + appendix) print no \stub, no human_review
breakdown, no pending counts. All approved -> D54 (8) wording; else omit approval sentence and emit
\kdpuaipending{n}. ai_use_intro drops «(підрозділ~\ref{sec:3-2})». R1-023: map kinds delphi-inputs,
delphi-revisions, notes, text-edit. Tests first (replace stub tests test_gen_appendices.py ~l.440-511).
T6b: \thd head cells; generated float tables -> longtables (caption+label in \endfirsthead, head row
repeated in \endhead after \tablecontinued{n}, notes after); figures [htb] + \centering (D56); drop local
\tabcolsep (D57); ta-hashes without commit column / «коміт» (item 17); R1-033 (sim-sensitivity shows
invalid P(L0)=0,10 marked). Tests first.
Owned files: scripts/thesis/gen_appendices.py, scripts/delphi/report_tables.py, scripts/delphi/report_app.py,
gen_test_summary.py, scripts/sim/sim_output.py, their tests. Never write my_thesis/generated/**,
never open sentinels.private.json, no commits, no git add.

## Done
- T6a DONE (tests first: 5 new tests failed, then pass). scripts/thesis/gen_appendices.py: pending_macro()
  replaces unapproved_stub(); all approved -> D54 (8) wording (intro + appendix); else intro sentence ends
  "(записів~– N).\kdpuaipending{n}" and appendix prints only "\kdpuaipending{n}" paragraph; human_review
  breakdown removed; intro Delphi sentence lost «(підрозділ~
ef{sec:3-2})» (appendix item keeps it);
  KINDS + delphi-inputs, delphi-revisions, notes, text-edit (R1-023). Tests in scripts/tests/test_gen_appendices.py
  (replaced stub tests; new: ..._emit_the_pending_macro, ..._all_entries_approved_d54_wording,
  ..._has_no_section_reference, test_render_ai_use_all_approved_d54_wording,
  test_render_ai_use_unapproved_emits_only_the_pending_macro, test_kinds_from_the_log_are_all_mapped). 51 pass.
  Scratch output: scratchpad/gen-style/gen_appendices/ (real log: 334 entries, 23 unapproved at time of run).

- T6b helper: NEW scripts/tests/gen_style_helpers.py (style_problems(tex): no table float, no local tabcolsep,
  longtable caption+label in first head, 	ablecontinued{ncols}, same head rows twice, 	hd head cells,
  notes after table, figures [htb] + \centering). Used by the tests of all five generators.
- T6b gen_appendices DONE: thd() + longtable_head() wraps head cells in 	hd, no explicit 
eedspace (sty hook
  covers every longtable), traceability without {\setlength{	abcolsep}{3pt}...}. Tests:
  test_style_helper_finds_the_old_form, test_generated_tables_have_the_d51_form (failed first). 53 pass.

- T6b report_tables DONE: thd(), hrow(); table() now delegates to longtable() (no float); longtable() without
  the {\setlength{\tabcolsep}{3pt} ...} group; figures [htb]; PAD_CM = 2*2pt for column-width arithmetic
  (_indicator_cols, td6). Multicolumn heads of td6/td8 wrap \thd. Tests: test_objects_have_the_d51_form,
  test_column_widths_assume_the_class_padding; notes split on \end{longtable}. 27 pass.
  Scratch output: scratchpad/gen-style/delphi/ (no materials/delphi/analysis change: git status clean there).
- T6b report_app DONE: _head()/_longtable(widths, caption, label, head_cells, rows) (no tabcolsep param);
  ta-proposals is a longtable; ta-hashes: commit column removed, caption «… хеш-суми входів і середовище»,
  widths (2.1, 2.4, 2.4, 2.4, 1.9, 2.0, 2.3). Tests: test_hashes_table_names_no_private_commits,
  test_objects_have_the_d51_form; hashes/proposals head tests updated. 19 pass. ta-personas/ta-texts unchanged.
- T6b gen_test_summary DONE: render_table -> longtable with \thd head. Test test_render_table_has_the_d51_form.
- T6b sim_output DONE: _longtable(), _notes(); four tables are longtables; R1-033: invalid one-at-a-time grid
  values printed «0{,}10 (недопустиме: $P(L_0) \le L^{*}$)» (rule from student_model validate via invalid_rule),
  note after tab:sim-sensitivity. Tests: test_sim_tables_have_the_d51_form,
  test_sensitivity_table_shows_invalid_grid_values; begin{table} -> begin{longtable} in two tests.

- Real simulation (seed 42, 200 learners) into scratchpad/gen-style/sim/: results.json and sim_macros.tex
  byte-identical to HEAD (format-only); new sim_tables*.tex there for inspection.
- Full suite: `python -m pytest scripts/tests -q -m "not network"` -> 1454 passed, 5 deselected, 0 failed.
  Owned test files: 126 tests before, 138 after.
- AI-use line: docs/logs/ai-use/gen-style.jsonl (kind code).

## In progress
Nothing.

## Next steps (main)
After T5's sty commit (\thd, \tablecontinued, \kdpuaipending, \tabcolsep 2pt, longtable hook):
1. python scripts/thesis/gen_appendices.py
2. python scripts/delphi/report_tables.py ; python scripts/delphi/report_app.py --key <key>
3. python scripts/sim/simulate_learners.py --seed 42 --learners 200 --out materials/data/sim/  (~11 min)
4. python scripts/thesis/gen_test_summary.py ; python scripts/thesis/gen_macros.py
5. V6: report_tables --check, report_app --check --key, git diff --exit-code materials/delphi/analysis

## Findings
- \kdpuaipending must exist in the sty before the regenerated ai_use_*.tex are built (real log: 23 unapproved).
- Text outside my files still names commits: my_thesis/appendices/app-delphi.tex:98 «Коміти входів, …» (lead-in to
  tab:delphi-hashes) -> T9b.
- report_tables/report_app: no explicit \needspace; the sty hook covers every longtable.
