# thesis-checks-final — state

**Goal:** Task 7 («Checks and helpers») of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`:
C05 drift runs report_tables/report_app --check; C15 TT markers + DEV/A disclosure; C04 keyword count 5–8;
new `scripts/thesis/page_map.py`, `scripts/verify_all.py`; tests (7 named) TDD.

Owned: scripts/thesis/checks/meta.py, structure.py, scripts/thesis/page_map.py, scripts/verify_all.py,
scripts/tests/test_checkers.py, test_page_map.py, test_verify_all.py, fixtures under scripts/tests/fixtures/thesis/.

## Status
- [x] read existing code
- [x] write 7 failing tests, see them fail (4 failed in test_checkers.py + 2 modules missing: test_page_map.py, test_verify_all.py; fixture scripts/tests/fixtures/thesis/producers/fake_producer.py)
- [x] implement
- [x] tests pass, full suite
- [x] dry run check_thesis --mode final --no-build --no-verapdf --no-producers
- [x] AI-use log line

## Findings / decisions (2026-12-01)
- build_thesis.py has `--final` and `--validate` (no rename needed).
- report_tex.py has no `--check`: verify_all step 3 compares `report_tex.py --out <tmp>` with generated/delphi_macros.tex (as meta.macro_drift does).
- analyze.py: `--track A --check`; record_round.py: `verify`; verify_bib at scripts/lit/verify_bib.py; git_guard at scripts/git/git_guard.py.
- TT CSV targets = `sec:` labels split by `;` → unit via sections.yaml labels (appendix label too); marker `% TT: <id>` searched in raw text of unit files (incl. \input-ed).
- DEV/A disclosure searched in comment-stripped text of the app:delphi unit files; ranges A-xx…A-yy / -- / – / \ldots count.
- C15 skips only if none of traceability.csv, TT CSV, deviations.md, run-log.md exist (keeps test_traceability_skips_without_specs).
- Missing producer (report_tables/report_app) in C05 → `expected` finding, no crash.
- page_map.compute() shared with C12 (check_pages refactored to use it; same semantics).

## Progress log
- meta.py: `delphi_objects_drift` (C05, called from macro_drift), `tt_findings`, `disclosure_findings`, C15 skip rule — DONE, tests pass.
- page_map.py created; structure.check_pages now uses page_map.compute (same semantics); C04 `keyword_findings` — DONE. test_checkers + test_page_map: 122 passed.
- NEXT: scripts/verify_all.py, then full suite, dry run, AI-use log line.
- verify_all.py created; test_verify_all 2 passed. page_map on the real build works (71 pp main text; ch2-concl OVER, s3-3/conclusions UNDER).
- Dry run `check_thesis.py --mode final --no-build --no-verapdf --no-producers` (report in scratchpad): C02 27, C03 27, C04 3 (ВИСНОВКИ items + 0 keywords uk/en), C12 3, C14 1 (7 of 272 unapproved), C15 30 (24 TT markers, DEV-01…11, A-01…33, 4 labels); others pass, C16 warn.
- Did NOT run C05 with producers on the real repo: the sentinel key file exists, so report_app would get --key (plan Global Constraint 3: only the main session runs tools with --key).
- Owned test files: 124 passed. IN PROGRESS: full suite running in background (output in scratchpad full_suite.txt). NEXT: record result, AI-use log line, mark DONE, handback.
- 21:51 resumed after usage-limit reset (checkpoint dc760dd by main). First full-suite run: collection errors only in test_delphi_report_app.py / test_delphi_report_tables.py (other agents' modules not yet present).
- 21:58 resumed again (checkpoint 9ff0dbc). Full-suite runs in background were cut off twice (likely by the session interruptions); running the suite in parts.
- part 1 (test files 1–26): 761 passed, 1 collection error test_delphi_report_tables.py (report_tables.py not yet written by delphi-report-b).
- part 2 (test files 27–58): 432 passed, 5 deselected. Whole suite: 1193 passed, 5 deselected (network), 1 collection error in another agent's file (test_delphi_report_tables.py).
- AI-use line logged (docs/logs/ai-use/thesis-checks-final.jsonl).

## DONE (2026-12-02)

# Follow-up (2026-12-02): review docs/state/review-delphi-report.md — M2, m1, m2, m3, m12
Status: IN PROGRESS. Plan (TDD): tests
- test_tt_marker_required_in_every_target (M2; also appendix target app:… resolves)
- test_disclosure_range_needs_second_id (m1)
- test_keywords_bold_lead_with_colon_outside, test_keywords_comma_inside_parentheses_is_one, test_keywords_stop_at_line_break (m2)
- test_cyrillic_homoglyph_id_gets_a_hint (m3)
- test_drift_check_passes_key_only_when_allowed (m12; check_thesis --sentinel-key PATH → Context.sentinel_key; verify_all --sentinel-key PATH)
- Tests written; red: 7 new tests + 2 adapted (drift test: key file alone no longer passes --key; verify_all: --sentinel-key). NEXT: implement in meta.py, structure.py, check_thesis.py, verify_all.py.
- Implemented: meta.py (M2 every target, m1 both-prefix ranges, m3 Cyrillic hints, m12 opt-in key via ctx.sentinel_key), check_thesis.py --sentinel-key, structure.py keywords (m2), verify_all.py --sentinel-key. NB: bash heredocs collapsed '\' to '\' once — fixed in meta.py and tests via python with chr(92). NEXT: owned tests, full suite, AI-use line.
- Owned tests 131 passed. Dry run final (no producers): C15 33 fails (27 per-target TT markers, DEV, A, 4 labels); C04 3; others as before.
- Resumed (checkpoint 38cd7a8). Full suite part 1 (files 1–26): 800 passed.
- Full suite part 2 (files 27–58): 454 passed, 5 deselected. Whole suite: 1254 passed, 5 deselected, 0 errors.
- verify_all.py --list: no --key by default; with --sentinel-key the path goes to report_app.py --key and check_thesis.py --sentinel-key. (verify_all not executed for real: step 6 builds into my_thesis/build.)
- AI-use line 2 logged.

## Follow-up DONE (2026-12-02)
