# delphi-r2-tooling-b — state

**Status:** DONE (2026-11-30)

## Task
Plan `docs/plans/2026-11-30-delphi-r2.md` Task 4, deliverables 2 (feedback.py: track filter, audit-failed attempts)
and 3 (analyze.py lineage A-11, report_tex.py superseded). TDD. No commits. Frozen files untouched. No writes under
`materials/delphi/`.

## Done
- Read plan, protocol 10.2-10.5, 11.3, 11.7-11.8, code and tests.
- Baseline full suite started (background).
- Baseline suite: 873 passed, 5 deselected.
- Feedback: 2 tests appended to scripts/tests/test_delphi_feedback.py; RED confirmed, then GREEN after feedback.py (track filter, audit skip) + analyze.audit_failed_dir refactor.

- Analyze/report: 6 plan tests + updated test_load_meta_adds_items_of_later_round_banks (now asserts origin/parent_id);
  RED (7 failed) then GREEN after analyze.py (load_meta origin/parent_id, successors, superseded, open for late-first-rated,
  final_counts, first_round_counts, open_after_last_round, proposals items_first_round/items_final/new_items) and
  report_tex.py FINAL_NAMES superseded. 69 passed in the three delphi files.
- Real data, read-only: `analyze.py --track A --check` exit 1, only `track-A-summary.json` differs (new keys
  final_counts, first_round_counts, open_after_last_round; secondary.proposals `items` -> items_first_round/items_final/
  new_items). In memory: R1-stats.json bytes identical; items_final identical.

- Full suite: 897 passed, 5 deselected. AI-use log line written (docs/logs/ai-use/delphi-r2-tooling-b.jsonl).

## Design decisions
- feedback: track filter `p.get("track", ROUND_TRACK[round]) == ROUND_TRACK[round]` (same as build_instrument).
- feedback: audit failures read from `<round_dir>/audit/audit.json` via a dir-based helper `analyze.audit_failed_dir`
  (analyze._audit_failed delegates; same key semantics `P03`, `P03.try2`).
- analyze: superseded iff a child with `parent_id` == item is rated in an analysed round; final_status "open" for an
  item rated only in the last round when that round is not the first and not the third; open_after_last_round literal
  per plan (unstable in the last pair or first rated in the last round, last round not the third; superseded excluded).
- final_counts / first_round_counts: dicts with both final-round classification counts and final_status counts.

## Next
- None. Main session: review diff, regenerate analysis (`analyze.py --track A`), commit.
