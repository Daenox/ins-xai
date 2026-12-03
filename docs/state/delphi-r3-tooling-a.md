# delphi-r3-tooling-a — state

Status: DONE (2026-12-01)

## Goal (as given)
Implement Task 1 of `docs/plans/2026-12-01-delphi-r3.md` test-first: the `qual.py` R2→R3 mode and
final-round mode. Files allowed: `scripts/delphi/qual.py`, `scripts/tests/test_delphi_qual.py` only.
`analyze.open_after` may not exist yet (agent delphi-r3-tooling-b adds it): call it at call time,
monkeypatch in tests with `raising=False`. Keep `qual.py` importable/working at every moment: develop in
scratchpad copy, splice in one write. Don't change R1→R2 behaviour. Never commit. No private files.

## Plan
1. Read plan Task 1, Global Constraints 3,4,5,7,14, §0.2; run-log 2026-12-01T11:20Z; qual.py + tests.
2. Write the 12 failing tests in test_delphi_qual.py; red run.
3. Implement in scratchpad copy of qual.py; run tests against it (by temporarily ... see notes).
4. Splice into qual.py in one write; green run; full suite.
5. AI-use log line; mark DONE; report.

## Progress
- [x] 1 read (plan Task 1, GC, §0.2, run-log A-15…A-27, qual.py, tests). analyze.open_after not yet present.

## Decisions / notes
- Fixture bank for R2→R3 tests: public test bank + track-A proposals P1 (P1.1, P1.2), P2 (P2.1), P4 (P4.1);
  R2 bank = build_next_bank(ext, {P1.2->P1.2v2, new P2.N1}, "R2"); R2 open = P1.2v2, P2.N1, P3.2, P5.1;
  sentinels P3.4, P5.4, P7.4 (fixture key). P4 has nothing kept -> dropped in R3.
- check_problems signature: (root, round_code, next_round=None, stage="records", ...) (stage needs a default
  after next_round=None; existing positional calls unchanged).
- Final-round records stage also enforces A-26 (no change_ids; «прийнято» refused; «прийнято частково» only
  thesis-only) and finalized groups (no later stage exists).
- Dev workflow: tests written in the real test file; implementation in scratchpad
  `.../scratchpad/qualdev/qual.py`, run via pytest plugin `qual_dev_plugin` (PYTHONPATH=scratchpad/qualdev) that
  preloads the dev copy as sys.modules["qual"]; splice into scripts/delphi/qual.py in one write when green.
- [x] 2 tests + red: 12 new tests appended to scripts/tests/test_delphi_qual.py (+ helpers pool_entry/groups_rows/
  set_group got a round_code kw; test_next_bank_only_builds_r2 docstring only). Red: 12 failed, 54 passed
  (expected reasons: no carried kw, finalize gives included P2.N1, etc.).
- [x] 3 implement (dev copy green: 66 passed)
- [x] 4a splice: scripts/delphi/qual.py replaced in one cp (base sha 7dba8b10… unchanged before splice; new sha
  a25626a9a9d9e982a16c07e4b5877996a29d880e5ebfe5e700c0904b9c9c1346); test_delphi_qual.py 66 passed on the real file.
- [x] 4b full suite: 1 failed (known network test test_pw_fetch.py::test_fetches_blocked_legal_page_with_text,
  CAPTCHA page), 1056 passed, 13 skipped.
- [x] 5 AI-use line in docs/logs/ai-use/delphi-r3-tooling-a.jsonl. No commit (main session reviews and commits).

Status: DONE (2026-12-01). Next: main session review (Task 4) and commit.

## Review fixes (coordinator, 2026-12-01; docs/state/review-delphi-r3-tooling.md) — DONE
Earlier work is in checkpoint commit afeff4a. Decisions (main):
- RV-01: R2→R3 `[implementation]` only as CH-R2-01 with affected = `00-instructions.md` (changes and freeze; A-17).
- RV-07: R2→R3 disposition «прийнято» refused; change_ids may cite only `[fidelity]` rows (never CH-R2-01).
- RV-06: final-round records stage checks risk codes (every RISK row has a code) and codebook example_id (A-25).
- RV-03: final round «не прийнято»/«поза межами» with change_ids reported once (keep the A-26 message).
Plan: tests first (watch fail) -> implement directly in qual.py via Edit (small edits, file stays importable) ->
qual tests -> full suite `-m "not network"` -> AI-use line -> DONE.
- Red: 4 new tests failed, 66 passed. Implementing in scratchpad qualdev/qual.py (base sha a25626a9…).
- Green: fixes spliced into scripts/delphi/qual.py (sha 257bd174431dc6b8c9ac4551b409e9ef9e77a05492850e6629a2ac192ee941df); test_delphi_qual.py 70 passed. Next: full suite -m 'not network', AI-use line, DONE.
- Full suite `-m "not network"`: 1059 passed, 13 skipped, 5 deselected. AI-use line added.

Review fixes: DONE (2026-12-01). Tests added: test_check_changes_r2_to_r3_implementation_row_only_for_instructions,
test_check_changes_r2_to_r3_disposition_cannot_cite_the_implementation_row,
test_final_round_records_require_risk_codes_and_codebook_examples, test_final_round_disposition_with_change_ids_reported_once
(make_r3_records now also writes R3 risk codes + codebook and runs codebook-lot). New helper qual.risk_code_problems.
