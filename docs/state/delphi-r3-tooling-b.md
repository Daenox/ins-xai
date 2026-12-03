# delphi-r3-tooling-b — state

## Goal (as given)
Implement Task 2 and then Task 3 of `docs/plans/2026-12-01-delphi-r3.md` test-first.
- Task 2: `analyze.py` (load_meta lineage origin, load_study skips unrun rounds, `open_after`, conformity R2→R3) and `report_tex.py` (three-round macros); tests in `test_delphi_analyze.py`, `test_delphi_report_tex.py`.
- Task 3: new `scripts/tests/test_delphi_r3.py` (need()-skipped deliverable tests + synthetic guard test), two characterization tests in `test_delphi_feedback.py` (feedback.py must NOT change; if a test fails, stop and report).
- May change only: analyze.py, report_tex.py, test_delphi_analyze.py, test_delphi_report_tex.py, test_delphi_feedback.py, test_delphi_r3.py (new).
- Never write real analysis outputs (only `analyze.py --track A --check`). No commits. No `*private*` files opened.
- Concurrent: delphi-r3-tooling-a edits qual.py/test_delphi_qual.py; qual.py calls `analyze.open_after(root, last_round, track="A")`.

## Plan
1. Read plan Tasks 2–3, run-log A-15…A-27, analyze.py, report_tex.py, feedback.py, tests.
2. Task 2: write 7 failing tests → red (expect 7 failed) → implement → green → full suite.
3. Task 3: write test_delphi_r3.py + 2 feedback tests → run (skips + guard pass + 2 feedback pass) → full suite.
4. analyze.py --track A --check on real data (exit 0).
5. AI-use log line; mark DONE.

## Progress
- [x] step 1 reading done. Baseline real `analyze.py --track A --check` exit 0 (before changes).
- [x] step 2 Task 2 tests written (7 tests appended to test_delphi_analyze.py incl. helpers L3_VEC, OPEN_AFTER_L2,
  _write_lineage_r3, _three_round_study; 1 to test_delphi_report_tex.py). RED: 6 failed, 48 passed (the
  rejects-parent test passes already, as predicted). Each failure for the right reason.
- [x] step 3 implemented: analyze.py (load_meta first-bank origin; load_study skips rounds w/o valid responses;
  open_after(); secondary conformity_second_to_third [+ _retest_panelists]; docstring) and report_tex.py (Stability<pair>
  Stable/Unstable/NotDetermined, ConformitySecondToThirdIndex/Changes, FinalNewItems, FinalNewItemsConsensus,
  ProposalCount, SupportedProposals). GREEN: 54 passed in the two files.
  - Side effect found: old `test_load_study_and_check_mode` used `write_round(base, "R2", ...)` which wrote R2
    instruments without feedback -> every R2 response schema_invalid -> old code kept R2 as an EMPTY round. With A-22 it
    is now skipped, so fixed the fixture: `write_round` builds feedback-round instruments with real feedback views.
  - Real data: `analyze.py --track A --check` exit 0; `open_after('.', 'R2')` = the 13 D31 IDs; R3 -> ValueError.
- [x] step 4 full suite after Task 2: 1043 passed, 1 failed (known network test test_pw_fetch::test_fetches_blocked_legal_page_with_text).
- [x] Task 3: wrote scripts/tests/test_delphi_r3.py (14 tests, need()-skipped; guard synthetic). qual imported inside
  test_r3_bank_holds... only (calls qual.build_next_bank(b2, qual.load_edits(ROOT,"R2","R3"), "R3", carried=, sentinels=)).
- [x] Task 3: 2 characterization tests in test_delphi_feedback.py (P5.2v2/P5.N1 because fixture has P3/P5/P7 only).
  Run r3+feedback: 25 passed, 13 skipped (guard + both feedback tests pass; feedback.py unchanged).
  Dry-runs (scratch scripts, no key read): helpers on R1->R2 data OK; in-memory R3 bank from qual.build_next_bank
  (sentinels=()) matches test ids/order/equality logic; in-memory R3 feedback = own R2 stats; pool == R2-comment-pool.json;
  max total_chars 62 410.
- [x] full suite after Task 3: 1059 passed, 13 skipped (network test passed this time).
- [x] real `analyze.py --track A --check` exit 0; analysis JSONs and delphi_macros.tex untouched by me (the modified
  R2-risk-code CSVs belong to another agent).
- [x] AI-use line -> docs/logs/ai-use/delphi-r3-tooling-b.jsonl.

## Follow-up (Task 4 review fixes, docs/state/review-delphi-r3-tooling.md) — IN PROGRESS
- RV-05: test_delphi_r3 proposal/context check must excuse a file only via a `[fidelity]` row. Plan: helper
  `_excused_files(rows)` + synthetic unit test (always runs) → red with old any-row logic → restrict to [fidelity] → green.
- Item 10: add `len(study["rounds"]["R2"]) == 12` in test_load_study_and_check_mode.
- RV-02: no code change; optional one-line docstring note in report_tex.py.
- Earlier work is in checkpoint commit afeff4a.
- Done: new synthetic test `test_only_fidelity_rows_excuse_a_change_to_proposal_or_context_files` + helper
  `_excused_files`; RED with any-row logic (P3.md, P4.md excused by [implementation]/[design] rows); then restricted to
  `[fidelity]` rows → green. Item 10 assertion added. report_tex.py docstring line on FinalNewItemsConsensus.
  3 files: 56 passed, 13 skipped.
- Full suite -m "not network": first run 4 failed in test_delphi_qual.py (tooling-a mid-fix; the file alone passed
  70/70 minutes later); rerun: 1059 passed, 13 skipped, 5 deselected. AI-use line written.
- **Follow-up DONE (2026-12-01).**

**Status (Tasks 2–3): DONE (2026-12-01).** Next: main session review (Task 4), commit; regenerating delphi_macros.tex will ADD the new
macros (Stability*, FinalNewItems*, ProposalCount, SupportedProposals) even for two rounds.

## Findings / decisions
- `test_load_meta_rejects_a_parent_changed_by_a_later_bank` passes already on old code (old code also raises on parent
  mismatch); so red run for Task 2 is expected to be 6 failed + this one passing (plan says 7) — report it.
- `_write_lineage_r3(base, rnd, responses=True)`: extra kwarg to write instruments without responses (frozen-but-unrun).
- FinalNewItemsConsensus = final_counts.new_items.final_status.consensus (parallels FinalConsensus).
