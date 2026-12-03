# review-delphi-r3-tooling — state

Status: DONE (2026-12-01; resumed once after a usage-limit cut; diff base fc1adf6, HEAD afeff4a includes the diff)

## Goal
Read-only review of the diff vs `fc1adf6` for Tasks 1–3 of
`docs/plans/2026-12-01-delphi-r3.md`: `scripts/delphi/qual.py`, `analyze.py`,
`report_tex.py`, tests `test_delphi_{qual,analyze,report_tex,feedback}.py`, new
`scripts/tests/test_delphi_r3.py`. Spec: plan Tasks 1–3, A-15…A-27 + R3 change
policy (`materials/delphi/run-log.md`), protocol §10.2–10.5, §12. Assess the 11
reported judgement calls. Output findings RV-nn here.

## Done
- Read plan Tasks 0–4, A-01…A-27, R3 change policy; full diff of the three tools and five test files.
- `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network"` → **1054 passed, 13 skipped, 5 deselected in 141.23s**.
- `PYTHONUTF8=1 python scripts/delphi/analyze.py --track A --check` → exit 0; `git status materials/delphi/analysis/` clean.
- Rendered report_tex macros from the current analysis JSON to stdout (no write): no existing macro changed or removed;
  new: StabilityOneTwo{Stable 36, Unstable 2, NotDetermined 0}, FinalNewItems 8, FinalNewItemsConsensus 0,
  ProposalCount 7, SupportedProposals 6.
- load_meta first-bank rule vs real banks: items present in more than one of bank/items.json, R0/items-R0.json,
  R2/items-R2.json are all "initial" in each → meta unchanged for R1/R2 → no risk to R1-stats.json / R2-stats.json /
  track-A-summary.json from this change. R1/R2 stats files cannot change: per-round stats do not depend on origin, and
  rounds R1/R2 still load identically (12 valid each).
- Scratch experiments (scratchpad/review-r3-tooling/rv01.py, rv01b.py, rv07.py) against tmp copies of the test fixture.

## Findings

### RV-01 — confirmed defect (vs A-17 / R3 change policy rule 1)
- **Where:** `scripts/delphi/qual.py` `_check_changes`, the `elif c.next == "R3" and tag in NO_CHANGE_KINDS_R3`
  branch (~L1068), and `_check_freeze` (no compensating check).
- **What:** for R2→R3 only [design]/[wording]/[editorial] are refused. Any number of [implementation] rows, with any
  `affected`, pass, including rows that rewrite a proposal passage. A-17 permits exactly «CH-R2-01 `[implementation]`
  (`00-instructions.md`, `commit = inputs-freeze`)» plus [fidelity] rows. Policy rule 1: «the packet changes only by
  CH-R2-01 and by [fidelity] rows».
- **Failure scenario (reproduced):** R2-to-R3.csv = CH-R2-01 + `CH-R2-02,,,[implementation] переписано пасаж P4-§1.1,
  Будь-що.,P4-§1.1,inputs-freeze`. R3 P4.md passage 1 rewritten, changes.md lists CH-R2-02 →
  `check --stage changes` → [] and `check --stage freeze` → [] (P4-§1.1 is cited only by closed P4.1, so the stimulus
  rule is silent). The C-5 deviation is never triggered. `test_r3_proposal_files_and_context_are_unchanged_except_mapped_changes`
  would also pass, because it accepts any row naming the file (see RV-05).
- **Fix direction:** for next R3, an [implementation] row must be `CH-R2-01` (or: at most one [implementation] row)
  and its `affected` must be exactly `00-instructions.md` (optionally `changes.md`).
- **Failing test:** `test_check_changes_r2_to_r3_implementation_row_only_for_instructions` in test_delphi_qual.py: with
  `r2_changes_ready`, add the CH-R2-02 [implementation] row on `P4-§1.1` →
  `assert any("CH-R2-02" in p and "A-17" in p for p in r2_problems(root, "changes"))`, and CH_R2_01 alone still gives `[]`.

### RV-02 — nit (judgement call 8 / 11)
- **Where:** `report_tex.py` `FinalNewItemsConsensus` (`final_counts.new_items.final_status.consensus`).
- **What:** on the current two-round data it renders 0, although all 8 N items reached consensus in R2: their final
  status is "open", and `final_round_status.consensus` = 8. The value is correct by definition, and correct after R3.
  But a writer who cites `\…FinalNewItemsConsensus` before R3 is analysed would report «0 нових тверджень з консенсусом».
- **Suggestion:** also emit `FinalNewItemsRoundConsensus` from `final_round_status.consensus`, or document in the
  hand-off (Task 16) that the macro is valid only after R3.
- **Test:** `test_report_tex_new_items_round_consensus_after_two_rounds`: two-round lineage render →
  `…FinalNewItemsConsensus}{0}` and `…FinalNewItemsRoundConsensus}{1}`.

### RV-03 — nit
- **Where:** `qual.py` `_check_records` + `_final_disposition_problems`.
- **What:** in the final round, «не прийнято» or «поза межами пропозиції» with change_ids reports the same defect twice
  (reproduced: «рішення «не прийнято» не може мати change_ids» and «…change_ids має бути порожнім (A-26)»).
- **Fix:** skip the A-26 change_ids message when the generic one already fired, or the reverse.
- **Test:** `assert sum("CHG-R3-P3-01" in p for p in ps) == 1`.

### RV-04 — process nit (judgement call 11)
- **What:** `scripts/thesis/checks/meta.py` regenerates the delphi macros and raises a **fail** finding (C05) when the
  committed `my_thesis/generated/delphi_macros.tex` differs. The 7 new macros make the committed file stale.
- **Action:** the main session must run `report_tex.py` in the same commit as the tooling (it is outside the reviewer's
  remit). The values were checked above and are correct for the two-round state, except for the RV-02 caveat.

### RV-05 — nit / test weakness (judgement call 9, linked to RV-01)
- **Where:** `scripts/tests/test_delphi_r3.py::test_r3_proposal_files_and_context_are_unchanged_except_mapped_changes`
  (`named` is built from every CSV row).
- **What:** a P*.md or 01-context.md change is accepted if any row, of any tag, names the file or one of its anchors.
  Under A-17 only [fidelity] rows may change those files.
- **Fix:** build `named` only from rows whose `change` starts with `[fidelity]`.
- **Test:** a unit test of the helper with a `[implementation]` row naming `P3-§1.2` should still demand byte equality.

### RV-06 — plausible defect (low; gap in the final-round mode)
- **Where:** `qual.py` `check_problems` for FINAL_ROUNDS (records stage only).
- **What:** for R1/R2, `_check_freeze` verifies that every RISK row has a code and that every codebook row has an
  `example_id` (A-25). For R3 the only stage is `records`, which checks neither, although plan Task 14 runs
  `codebook-lot` and then `check --round R3 --stage records` "expect OK". An R3 risk-codes CSV with empty codes, or a
  codebook without example_id, passes.
- **Fix:** add these two checks to the final round's records stage. Do not add reviewed_by: mark-reviewed comes after
  the check.
- **Test:** `test_final_round_records_require_risk_codes_and_codebook_examples`: `make_r3_records` + R3-risk-codes.csv
  with an empty `codes` cell → a problem naming the RISK id.

### RV-07 — plausible defect (policy interpretation; R3 change policy rule 3)
- **Where:** `qual.py` `_check_changes` dispositions-vs-change-IDs block for next R3.
- **What:** an R2 disposition «прийнято» with `change_ids = CH-R2-01` passes (reproduced: `check --stage changes` → []).
  CH-R2-01 is a trigger-less [implementation] row that answers no suggestion. Rule 3 says R2 suggestions become
  thesis-only «прийнято частково» or «не прийнято». At most a [fidelity] row could be named.
- **Fix:** for next R3, a disposition's change_ids may name only [fidelity] rows; never an [implementation] row.
- **Test:** `test_check_changes_r2_to_r3_disposition_cannot_cite_the_implementation_row` → problem containing the
  CHG id and "A-17".

## Judgement calls (items 1–11)
1. `check_problems(root, round_code, next_round=None, stage="records", …)` — **accept** (positional callers unchanged;
   QualError on a missing or extra --next).
2. Fixture bank with P1, P2, P4 (no sentinels); R2 bank P1.2→P1.2v2, P2.N1 — **accept**.
3. Final-round records check (no change_ids, no «прийнято», «прийнято частково» thesis-only, groups finalized) —
   **accept** (A-26, A-08); see RV-03 (duplicate message) and RV-06 (risk codes not checked).
4. Included groups after R2 refused at the records stage — **accept** (the plan's test name requires records).
5. `cmd_next_bank` refuses R3 without a sentinel key — **accept** (§10.5; a silent sentinel-less bank would be worse).
6. `open_after(Path(root), round_code)` without track — **accept** (only the pair R2→R3 is reachable; Track A).
7. A round with instruments but no valid response is left out, and its blocked panelists are not added to S2 —
   **accept** (A-22). Adding them would change S2 of the analysed rounds and the summary for a round not analysed.
8. `FinalNewItemsConsensus` from `final_counts.new_items.final_status.consensus` — **accept** for the after-R3 report;
   see RV-02 for the two-round reading.
9. test_delphi_r3 fidelity mapping via R2-to-R3.csv — **accept** with RV-05 (restrict to [fidelity] rows).
10. Fixture fix in `test_load_study_and_check_mode` — **accept**. Before the fix, R2 of that fixture had 0 valid
    responses (instruments without feedback), so the old test was vacuous for R2. Nit: add
    `len(study["rounds"]["R2"]) == 12`.
11. New macros with two rounds — values correct (StabilityOneTwo 36/2/0, FinalNewItems 8, ProposalCount 7,
    SupportedProposals 6); FinalNewItemsConsensus 0 (RV-02); the committed macros file must be regenerated (RV-04).

## Also checked, no finding
- R1→R2 paths: `build_next_bank` R2, `_check_freeze` (keep=None, comparable=identity), `finalize_groups` for R1
  (cap and lot unchanged; a test pins R1 → included), skeletons/digest with --next, worksheets for R1 (A1 bank).
- `_build_r3_bank`: R2 order, Track A, proposals without items dropped, deep copies, closed and sentinel parents refused,
  new items refused, check_bank.
- `open_after(root,"R2")` is stable after an R3 bank or R3 responses exist. Truncated order; a fidelity vN+1 in the
  R3 bank is unrated in R1/R2, so `successors` ignores it.
- Conformity R2→R3: m = R2 median, items with pairs only, retest subset — matches A-23.
- feedback characterization tests: P5.2v2 and P5.N1 have their own R2 vectors; a v3 takes the v2 feedback — matches A-16/A-17.
- test_delphi_r3: the pool comparison is valid (feedback.build_pool does not depend on the bank).

## Next steps
None for this reviewer. Main session: route RV-01, RV-05 and RV-06 (and optionally RV-07, RV-02, RV-03) to
tooling-a/b, regenerate delphi_macros.tex (RV-04), then run the Task 4 real-data regression.
