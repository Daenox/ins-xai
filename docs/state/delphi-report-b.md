# delphi-report-b — state

**Task:** Task 4 («Macros and results objects») of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`.
Binding: run-log entry «Reporting pre-specification» (2026-12-01T21:55Z). Protocol §11, §13.7, §15.
Owned: `scripts/delphi/report_tex.py`, new `scripts/delphi/report_tables.py`, `scripts/tests/test_delphi_report_tex.py`,
new `scripts/tests/test_delphi_report_tables.py`, fixtures under new `scripts/tests/fixtures/delphi_report/`.
Rules: TDD; no commits; never write to `my_thesis/generated/` or `materials/`; never open sentinels.private.json.

## Status: DONE (follow-up review fixes included)

## Done
- State file created; inputs read (plan, run-log pre-spec, protocol §11/§13.7/§15, real analysis JSON read-only).
- Fixtures: `scripts/tests/fixtures/delphi_report/` — `delphi_report_fixture.py` (3-round study, version P1.2v2,
  new P2.N1 consensus-in-final-round but unstable = RV-02 case, retest P01/P06, P01 flagged), `root/materials/delphi/`
  (revisions CSVs, risk codebooks/codes, manifest.json with retries 3 / missing 1, deviations.md with 2 DEV),
  `descriptives.json` (assumed A-30 shape), `statements.csv` (TT fixture), golden `old_macros_{three,two}_rounds.tex`
  (snapshot of the OLD render, made before any change to report_tex.py).
- Tests written and seen failing: `test_delphi_report_tex.py` (+5 new: 3 failed, 2 errors), `test_delphi_report_tables.py`
  (collection error: module missing).

- (after checkpoint dc760dd) report_tex.py implemented: new macros appended, `p_text`, `render_records`,
  `load_records`; header comment line 2 updated (only comment, no \newcommand changed). test_delphi_report_tex.py:
  11 passed (CLI test fixed to use a clean copy of the fixture root).

- report_tables.py implemented (16 objects, CLI with --check). Both test files: 23 passed (session 3, after
  checkpoint 9ff0dbc).

- Scratch compile check (scratchpad `th-b/`, synthetic random 7-proposal / 41-item study + fixture records,
  kdpu-master.sty, LuaLaTeX): exit 0, no overfull box, no missing characters (Unicode → in TNR OK); pages looked at.
  Layout fixes after the look: td4/td9 «Разом» column wider; td3 short status words (note explains); td6 widths;
  td5 W column wider; F-D2 axis title and legend moved below ticks, BAR_WIDTH 6.2; F-D3 legend spacing.
- Final: test_delphi_report_tex.py 11 passed, test_delphi_report_tables.py 12 passed. Full suite (before the last
  layout tweaks): 1209 passed, 3 failed in test_make_public_copy.py (public-copy agent mid-edit; passes 45/45 on rerun).
- AI-use line written: docs/logs/ai-use/delphi-report-b.jsonl (1 line, review pending).

- Final full suite (after all edits): 1234 passed, 5 deselected.

## Follow-up (review docs/state/review-delphi-report.md; code committed b035851)
Tasks: M1 ΔIQR column in td6 (iqr_change of conformity_first_to_second / _second_to_third) + straight-lining
(macros Round<k>StraightLining + note in td3-r<k>); m4 td9c header «Твердження для тексту роботи (робоче
формулювання)», note names F-P2-1 / D36 (2); m9 td4 CAF wording as code, td3 version note from data; m10 td10 note:
sentinel ratings -> tab:delphi-sentinels, risk/change length means, R2/R3 position effect «описово»; m11 contract test
analyze.descriptives -> render_all; m13 CLI: Track A with >= 3 rounds and no descriptives -> exit 1 (write and check).
A-35 read (no effect on report code). Progress:
- (step 1) failing tests written and seen failing (9): test_straight_lining_macros (tex);
  test_check_fails_without_descriptives_after_track_a, test_td6_reports_iqr_change_per_item,
  test_straight_lining_reported, test_td9c_note_names_fp2_1_and_draft_wording,
  test_td4_note_and_td3_version_follow_the_data, test_td10_points_to_sentinel_ratings,
  test_td10_fd4_render_from_analyze_descriptives (contract, uses test_delphi_analyze.write_study/write_round),
  updated test_td6_td7_match_summary (new ΔIQR cells) and the CLI part of test_td10_needs_... (2-round study).
- (step 2) implemented: report_tex Round<k>StraightLining (appended after proposal macros); report_tables td6 ΔIQR
  per pair (R2→R3 starred, A-23), td3 notes (versions from data; straight-lining), td4 CAF wording, td9c header and
  note (F-P2-1 / D36 (2)), td10 note (risk/change lengths, ref to tab:delphi-sentinels, R2/R3 «описово»), CLI fail
  closed without descriptives after R3. Report tests: 31 passed.
- (step 3, after checkpoint 38cd7a8) scratch compile: td6 ΔIQR* header overflowed (5.9 pt) -> ΔIQR columns 1.2 cm;
  recompiled: exit 0, no overfull, no missing chars; td9c caption now «Робочі формулювання тверджень…». 31 passed.
- Full suite: 1254 passed, 5 deselected. Second AI-use line written (2 lines in total). Handed back.

## Next steps
- tests -> implement -> rerun -> full suite -> AI-use line -> DONE -> hand back.

## Findings / decisions
- Real data read (read-only): summary keys final_counts, w_common_items, retest, secondary.conformity_* (5 kinds),
  sentinels.by_round_descriptive; per-round stats items/sentinels(by_panelist)/w. Dispositions values (qual.py):
  «прийнято», «прийнято частково», «не прийнято», «поза межами пропозиції». Change types: [implementation] [design]
  [wording] [fidelity] [editorial]. Groups decisions: included / not_candidate_single / not_selected_cap /
  declined_* / not_fielded. Manifest spawns: round, panelist_id, attempt, retries[], status, tier/effort_requested.
- Terminology from 3.2 tab:delphi-criteria: «консенсус доцільності», «консенсус недоцільності», «відсутність
  консенсусу»; groups практика / дослідження / управління; arms Haiku, Sonnet, Opus, Opus (max).
- Decisions (report these):
  - Records definitions: Retries = distinct (round, panelist, attempt≥2) over Track A rounds R1, R1-RT, R2, R3
    (spawns + retries lists); Missing = per round, expected panelists without a valid spawn (R1–R3: the R1 panel;
    R1-RT: its spawned panelists); PanelSize = distinct panelists spawned in R1; Deviations = distinct `| DEV-nn |`
    table rows; RevisedItems = «A -> B» mappings in *-to-*.csv item column; NewItemsFielded = groups with decision
    `included`; NewItemGroups = rows of groups CSV; RiskCodes = codebook rows; RiskEntries = risk-codes rows.
  - `--check` «extra file» only for files this tool owns (names starting `td` or `fd`), because `report_app.py`
    writes `ta-*` into the same folder.
  - Track B objects (if a B summary ever exists) get suffix `-trackb` in file and label; records/TT objects track A only.
  - T-D4 and T-D9 are transposed (rows = indicators, columns = P1…P7 + Разом) to fit 17 cm at 12 pt.
  - fd2-items split: first figure carries both `fig:delphi-distribution-items` and `…-a`; next ones `-b`, `-c`.
  - Item version in T-D3: parent_id → «2» (or vN suffix), ID `.N<k>` → «нове», else «1».
  - Descriptives shape now taken from delphi-report-a's `analyze.aggregate` (read 2nd session): by_arm/by_group entries
    = {panelists, n_panelists, MEAN_FIELDS means, <count>_sum for n_items/n_comments/competence_notes/role_refs,
    sentinel_ratings_mean}. Fixture `descriptives.json` regenerated in that shape. td10 uses `<count>_sum` (falls back
    to the bare key); fd4 takes arm membership from by_arm[...]["panelists"] (fallback: records panel arms).
