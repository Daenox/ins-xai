# delphi-tt-map — state

**Goal:** Task 6 of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`: `docs/specs/delphi-thesis-statements.csv` (TT-2…TT-7, TT-9…TT-25, F-P2-1), TT-13 demo `scripts/examples/s3_3_tt13_threshold_demo.py` → `materials/data/examples/s3-3-tt13.txt`, tests `scripts/tests/test_delphi_thesis_statements.py`, `scripts/tests/test_examples_tt13.py`. TDD. No commits. Never touch `Project/`.

**Status:** DONE (follow-up verified and committed by main as dab4066, 2026-12-02; agent stopped by the usage limit before its report)

## Done
- Read plan header, §0.1, A-32, Task 6, run-log tail.

- Inputs read; row→TT mapping assembled in scratchpad `ttmap/mapping.py` (+ `dump.py` → `dump.txt` with all
  partial rationales). R3 P7 derived: 01 TT-21; 02 TT-24+21; 03 TT-4; 04 TT-21; 05 TT-21; 06 TT-23+21; 07 TT-24;
  08 TT-23; 10 TT-23; 11 TT-21+22.
- Tests written: scripts/tests/test_delphi_thesis_statements.py (4), scripts/tests/test_examples_tt13.py (2);
  run → 6 failed (as expected).

- CSV written by scratchpad `ttmap/build_csv.py` (mapping + statements) → docs/specs/delphi-thesis-statements.csv
  (24 rows, statements 127–213 chars). Demo scripts/examples/s3_3_tt13_threshold_demo.py → materials/data/examples/s3-3-tt13.txt:
  if-else, S F F → P(L) 0,5765 / 0,2309 / 0,1325; k = 3; 5 tasks per concept (all 11 concepts); tasks_left 2; pool_short True.
- 6 new tests pass.

- Resumed after usage-limit reset (main checkpoint dc760dd). Author 2026-12-01: system name «ІНС з XAI» («Поясни»
  dropped) — no CSV statement names the system (checked: 0 hits for «Поясни»).
- Full suite with -x: 1174 passed, 1 failed `test_verify_all.py::test_verify_all_order_and_exit_codes` (Task 7 agent's
  in-progress file, not mine). Rerunning without -x.

- Without -x: collection error in `test_delphi_report_tables.py` (no module `report_tables` yet — Task 4 agent's TDD
  file); rerunning with `--ignore` on it.
- AI-use lines written: docs/logs/ai-use/delphi-tt-map.jsonl (2 lines, text + code, review pending).

- Full suite (`--ignore=scripts/tests/test_delphi_report_tables.py`): 1192 passed, 5 deselected. `git status Project/`
  clean. Reported back to main.

## In progress
- Nothing. **DONE** (2026-12-01).

## Next steps
3. Full suite.
4. Two AI-use log lines.

## Findings
- Each partial rationale names exactly ONE section (R2: 3.3 43, 2.6 8, 2.1 8 [2 with «і додаток з аналізом програм»],
  3.1 2 [«і додаток зі сценаріями уроків»], 2.5 2; R3: 3.3 47, 2.6 8, 2.1 8, 2.5 3, 3.1 2).
- R2 row→TT mapping: docs/state/delphi-r3-qual.md l.110–200 (complete). R3: delphi-r3-close.md P1–P6 (P7 per-row
  mapping NOT in the state file → derive from the R3 P7 rationales).
- Targets: `sec:` labels only (plan); appendix mentions (app:curriculum for TT-6, app:lessons for TT-20) not in targets → report.
- TT-13 demo plan: concept `if-else` (5 tasks if-else-01…05); S = 1 passing attempt; F = 3 failing attempts with
  distinct code hashes (K_TRIES = 3 → obs_incorrect); remaining = unresolved tasks (app.py compute_state l.320–327).

## Follow-up (2026-12-02, review-delphi-report; work committed as 526830e; main fixed TT-9 per A-34 — keep that row)
Asked: (1) appendix targets TT-6 + app:curriculum, TT-20 + app:lessons (tests accept app: labels from sections.yaml);
(2) m5 TT-5 names PROV topics T-e, T-f (topic-criteria.md l.126, l.351); (3) m6 TT-7/TT-13 evidence — replace
Project/content.py:18 by lines that show the claim; (4) system name «ІНС з XAI» if named. One AI-use line.
Plan: edit CSV in place (NOT build_csv.py — it would undo the TT-9 fix). New evidence: TT-7 → Project/content.py:393
(task fields synced: no grade) + curriculum.json:205; TT-13 → Project/content/curriculum.json:625 (if-else-01) + demo.
Tests: extend target checks for app: labels (rationale phrases «додаток з аналізом програм» → app:curriculum,
«додаток зі сценаріями уроків» → app:lessons); add test_tt5_names_the_prov_topics, test_evidence_lines_exist
(keyword map per path:line).
- [x] tests written + failing (4 failed for the right reasons)  - [x] CSV edited in place (only TT-5/6/7/13/20 rows; TT-9 untouched)  - [x] 8/8 pass; [x] full suite (main: 1254 passed)  - [x] AI-use line  - [x] committed dab4066 (main)
