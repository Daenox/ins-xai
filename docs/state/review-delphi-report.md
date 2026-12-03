# review-delphi-report — state

Status: DONE (2026-12-02; read-only review, nothing committed, no repository file edited except this one)

## Task
Task 8 («Tooling review») of docs/plans/2026-12-01-delphi-reporting-and-final-sections.md: read-only review of
Tasks 3–7 (diff vs 182c3d5) against the plan header, Global Constraints, Review Focus, A-28…A-33, the run-log
entries «Reporting pre-specification» and A-34, and protocol §11.7, §13.7, §15. Findings CONFIRMED/PLAUSIBLE with
severity, file:line, evidence and a failing test. Verdicts on the flagged choices. No --key, no analyze.py on real
data, sentinels.private.json not opened.

## What was done
- Read: plan (header … Task 9), run log l. 364–432, protocol §6.2, §6.4, §7.1, §11, §13.7, §15; state files
  delphi-report-a/-b/-c, delphi-tt-map, thesis-checks-final; diffs of analyze.py, report_tex.py, meta.py,
  structure.py; full report_tables.py, report_app.py, page_map.py, verify_all.py, TT CSV, TT-13 demo and tests.
- Full suite: `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network"` → **1234 passed, 5 deselected**.
- `report_tex.py --out <scratch>`: existing \newcommand lines unchanged (only header comment line 2 differs);
  every new macro checked against track-A-summary.json / run log «Track A complete» / plan §0.1: FinalItems 49,
  FinalRound 47/0/2, FinalNewItemsConsensus 7 vs FinalNewItemsFinalRoundConsensus 8 (RV-02 correct), retest 4 /
  0,69 / 1,00, conformity 456, control 0,00 15/164, retest index 1,00, R2→R3 pairs 156, W common 0,62/0,67 and
  0,53/0,58, p texts «<0,001», sentinels 3, proposals P1…P7 (P4 5/7 «ні»), dispositions 24/60, 63/21, 68/16,
  change rows 7/1, revised 3, new fielded 8, groups 83/54/61, risk codes 49/50/49, entries 84×3, retries 0,
  missing 0, panel 12, deviations 11. All match.
- `report_tables.py` and `report_app.py` **without --key** on real data into the scratchpad: 14 + 6 files, both
  `--check` exit 0; td4/td9/td3/td5/td6/td7/td8/fd2/fd3/td9c values read and checked; no `C:/Users`, user name,
  repository path, sentinel text, flaw kind or sentinel item row (P3.4, P5.2, P7.5) in ta-items; td8 IDs+ratings only.
- Scratch LuaLaTeX (copy of my_thesis, main.tex preamble + \input of all 20 files; plus td10/fd4 rendered from
  the fixture descriptives): exit 0, 47 + 2 pages, 0 overfull boxes, 0 missing characters, pages looked at.
- BKT of the TT-13 demo recomputed by hand (0,5765 / 0,2309 / 0,1325; k = 3; 2 tasks left) — correct.
- Every `Project/…:line` cited by the TT CSV opened; A-34 (TT-9) checked against base.html:52, student.html:80,
  explain.py:221.

## Findings

Counts: **blocker 0, major 2, minor 13.**

### Major
**M1 (CONFIRMED) — §11.7 (b) «change in IQR per item» and §11.7 (e) straight-lining are computed but reported
nowhere.** `track-A-summary.json` has `secondary.conformity_first_to_second.iqr_change` (38 items) and every
`R*-stats.json` has `straight_lining`; `scripts/delphi/report_tables.py` and `report_tex.py` never read either
(grep «iqr»/«straight»: no hit outside analyze.py). Protocol §11.7 (b): «Reported: the counts, the share of
changed ratings, the index …, and the change in IQR per item»; (e): «is reported». A-31 chose the conformity plot
for F-D3 (allowed by §15.1), which does not carry the IQR change. Fix: a ΔIQR (R1→R2) column in td6 (or td3-r2)
and a straight-lining sentence/macro (e.g. `\delphiAnalysisATrackRound<k>StraightLining` = count) — or a DEV.
Tests: `test_td6_reports_iqr_change_per_item` (fixture with a known iqr_change; the value appears in the row);
`test_straight_lining_reported` (fixture round with one straight-lining panelist; its ID/count appears in a
generated object or macro). (Per-proposal W `w_by_proposal`, §11.4, is also unreported; §15.1 does not require it.)

**M2 (CONFIRMED) — C15 accepts a TT marker in ANY target, so F-P2-1 passes with only one of its two required
places.** `scripts/thesis/checks/meta.py:201–233` (`tt_findings`: union of target files, `found` at l. 228).
F-P2-1 must be disclosed in both 2.1 and 3.3 (D36 (2), plan §0.1); its CSV targets are `sec:2-1;sec:3-3`. A
marker only in s2-1.tex makes C15 pass. Fix: require a marker in every target unit (this also covers the
appendix targets suggested for TT-6/TT-20 below). Test: `test_tt_marker_required_in_every_target` — row with
targets `sec:2-1;sec:3-3`, marker only in the 2.1 file → one `expected` finding naming sec:3-3.

### Minor
- **m1 (CONFIRMED) C15 range parser false pass.** `meta.py:190, 236–245`: the optional second prefix plus a
  spaced dash in RANGE_DASH turns prose into ranges: `_disclosed("Тлумачення A-05 — 12 учасників", INTERP_RX, "A")`
  → {5…12} (reproduced). Fix: require `A-` on the second number unless the dash is unspaced `--`/`–`, or accept
  only «…», `\ldots`, `--` between two prefixed IDs. Test: `test_disclosure_range_needs_second_id`
  (`_disclosed("A-05 — 12 учасників") == {5}`; `"A-01…A-27"` still 1…27).
- **m2 (CONFIRMED) C04 keyword parser.** `scripts/thesis/checks/structure.py:179–189`: (a) `\textbf{Ключові
  слова}: …` (the form in Приклади робіт/Мінтій) returns None → false «no line»; (b) commas inside parentheses
  split one keyword («explainable AI (XAI, interpretability)» → 2); (c) text after `\\` on the next line is
  counted («ґ.\\ УДК 37»). Reproduced. Current skeleton uses `\textbf{Ключові слова:}`, so no failure today.
  Tests: `test_keywords_bold_lead_with_colon_outside`, `test_keywords_comma_inside_parentheses_is_one`,
  `test_keywords_stop_at_line_break`.
- **m3 (PLAUSIBLE) C15 is Latin-only.** A Cyrillic «А-28» or «ТТ-2» (Ukrainian keyboard) gives a false «not
  disclosed» / «no marker» with no hint (`meta.py` DEV_RX/INTERP_RX/TT_MARKER_RX). Suggest detecting the
  homoglyph and saying so. Test: `test_cyrillic_homoglyph_id_gets_a_hint`.
- **m4 (CONFIRMED) td9c labels draft wording as thesis text.** `report_tables.py:672` header «Твердження в
  тексті роботи» and l. 679 note «Твердження, які автор вніс до тексту роботи за рішеннями «прийнято частково»
  після раундів 2 і 3» print `statement_uk`, which the plan (Task 6) defines as draft wording (≤ 220 chars), and
  F-P2-1 does not come from a «прийнято частково» decision (D36 (2)). Fix: header «Зобов’язання (стисле
  формулювання)», note naming F-P2-1/D36. Test: `test_td9c_note_names_fp2_1_and_draft_wording`.
- **m5 (CONFIRMED) TT-5 statement incomplete.** `docs/specs/delphi-thesis-statements.csv` row TT-5: «попередніми
  лишаються лише оцінки K5 частини інших змістових ліній»; `docs/specs/topic-criteria.md` l. 126, 351: PROV also
  for the topics T-e and T-f of the same line. Fix: «…частини інших змістових ліній і двох необраних тем лінії
  (T-e, T-f)». Test (content pin): `test_tt5_names_the_prov_topics`.
- **m6 (CONFIRMED) Two evidence pointers do not show what they cite.** TT-7 cites `Project/content.py:18`
  (`MIN_TASKS_PER_CONCEPT = 4`) for «у змісті немає ознаки класу»; TT-13 cites the same line for «На поняття 5
  завдань» (5 comes from curriculum.json; the minimum is 4). Fix: TT-7 → the task-field validation in content.py
  / the task object in curriculum.json; TT-13 → curriculum.json (the demo output already has it). Test:
  `test_evidence_lines_exist` (each `Project/<f>:<n>` exists and n ≤ line count) plus a small keyword map for
  the code-cited TTs.
- **m7 (CONFIRMED, process) A-28 operational details are not in the run log.** analyze.py fixes choices A-28
  does not state: comments counted over every rated item incl. sentinels (l. 473), role-ref text lower-cased and
  edge apostrophes stripped (l. 437–444), lengths after strip, blocks without `main_risk` count as 0 (l. 482),
  aggregate means over defined values only. They are written only into the JSON `definitions` at computation
  time; GC1 wants new operational definitions logged before computing. Fix (main): append «A-35 — clarifications
  of A-28» before the Task 9 analyze run. Test: `test_descriptive_definitions_match_run_log` (optional).
- **m8 (CONFIRMED) «не оцінювалася (DEV-11)» is attached to any proposal without fielded items.**
  `scripts/delphi/report_app.py:67, 426, 454` — correct today (only P8, Track B), but a Track A proposal that
  lost its items would be mislabelled DEV-11. Fix: apply only to Track B proposals when the manifest has no B
  round; raise otherwise. Test: `test_unfielded_track_a_proposal_is_an_error`.
- **m9 (CONFIRMED) td4 note defines «консенсус після зворотного зв’язку» more narrowly than the code.**
  `report_tables.py:254`: «…(або вихідний пункт якого) не мав консенсусу в R1»; `analyze.final_statuses`
  (l. 205–210) uses the first rated round of the oldest rated ancestor (R2 for N items). Same result on the real
  data (only P6.3v2). Fix: «…у першому раунді, в якому оцінювали пункт або його вихідну версію». Also l. 476
  hard-codes «2 — змінене після раунду 1» for any vN. Test: fixture N item without consensus in R2 and with
  consensus in R3 → note wording; vN created after R2 → version note.
- **m10 (CONFIRMED) td10 shows part of the A-28 per-panelist set only.** `report_tables.py:606–637`: no sentinel
  ratings (§11.7 c lists them), no `risk_chars_mean`/`change_chars_mean`; R2/R3 position-effect values in the
  note are not marked descriptive (A-28: R1 primary). Fix: a note «оцінки контрольних пунктів за учасниками — у
  табл. tab:delphi-sentinels» (or columns) and «R2, R3 — описово». Test: `test_td10_points_to_sentinel_ratings`.
- **m11 (PLAUSIBLE) No contract test analyze → report_tables.** The report tests use the hand-made
  `fixtures/delphi_report/descriptives.json` (keys match analyze.aggregate today — compared). Test:
  `test_td10_fd4_render_from_analyze_descriptives` (run `analyze.descriptives` on the analyze fixture study,
  feed render_all, assert td10/fd4 present and numbers equal).
- **m12 (CONFIRMED, process) C05 passes the real key to report_app whenever check_thesis runs the producers.**
  `meta.py:73–95` (`--key` at l. 87). Any agent that runs `check_thesis.py --mode final` without `--section` /
  `--no-producers` thereby runs a tool with `--key` (GC3; thesis-checks-final avoided it deliberately). Output
  shows no texts. Fix: pass `--key` only when the main session opts in (flag/env), else check without key
  (ta-sentinels skipped). Test: `test_drift_check_passes_key_only_when_allowed`.
- **m13 (CONFIRMED) Missing descriptives silently pass `report_tables --check`.** `report_tables.py:792–794,
  835–836`: without `track-A-descriptives.json` td10/fd4 are skipped with a note, and `--check`/C05 pass if those
  files are also absent; Л would then lose two objects with C05 green (C08/undefined refs may catch it). After
  Task 9 the JSON exists. Fix: once the summary is three-round Track A, missing descriptives → exit 1 (or C05
  `expected`). Test: `test_check_fails_without_descriptives_after_track_a`.
- Cosmetic (no finding count): caption tag differs — report_app «симульованої (на основі LLM) експертизи»,
  report_tables «…дельфійської експертизи»; both carry the required label. Redactor.check (report_app.py:197)
  is a case-insensitive substring test, so a short/common login (≥ 3 chars) would fail on ordinary words on
  another machine (PLAUSIBLE; suggest word boundaries).

### Verified as correct (no finding)
- Byte identity: stats/summary code paths unchanged; `outputs()` adds only the new file; descriptives use the same
  attempt selection as `load_study`; R2/R3 block positions are global across parts (checked in the instruments),
  so A-29 positions follow reading order. Fixture byte-identity test present.
- RV-02 macros and docstring; p-text macro; proposal macros; records macros (definitions above).
- No sentinel text/flaw kind without --key; FLAW_UK wording faithful to protocol §6.2; td8 matches §6.4 (flag
  rule, «діє в усіх раундах», panel warning).
- TT statements vs code: TT-2, 3, 9 (A-34), 10, 11, 12, 13, 14, 15, 16, 21, 22, 23, 24, 25 match the cited lines;
  every R2/R3 partial row maps (tests), multi-section rationale CHG-R3-P1-02 covered (TT-2/TT-4 + TT-6).
- page_map.compute = old C12 semantics (units/labels identical to core.units); verify_all order/exit codes.
- Honest labels: every caption «симульованої (на основі LLM)»; «додатковий аналіз» on td4 «Підтримана», td10,
  fd3, fd4; A-23 marker on both R2→R3 rows of fd3; «консенсус після зворотного зв’язку» in td4/td6.

## Flagged choices — verdicts
- report-a: `outputs(result, desc)` with summary unchanged — **accept**. Fixture `requested-panel.json` and two
  dir-listing tests updated — **accept**. Comments incl. sentinels, strip lengths, means over defined values —
  **accept, but log as A-35 before Task 9 (m7)**.
- report-b: record-count definitions (Retries, Missing, PanelSize, Deviations, RevisedItems, NewItemsFielded,
  groups, codes, entries) — **accept** (all reproduce the run-log values). `--check` «extra» limited to td*/fd* —
  **accept**. Track B suffix `-trackb` — **accept**. T-D4/T-D9 transposed — **accept** (compiles at 17 cm, readable).
  fd2-items split labels (first carries both) — **accept**. Version column rule — **accept**, fix note (m9).
  Descriptives shape from analyze.aggregate — **accept**, add contract test (m11).
- report-c: sentinel IDs from stats without key, fail closed — **accept**. Sentinels excluded from ta-items/T-D2 in
  both modes — **accept**. «контрольні пункти» — **accept** (matches td8). `--check` w/o key skips ta-sentinels —
  **accept**. Hash fallbacks (S0 packet-hashes.json, «—» for S0/R0 bank/inputs) — **accept**. Ukrainian flaw-kind
  wording — **accept** (faithful to §6.2). Hard-coded «не оцінювалася (DEV-11)» — **change** (m8). Persona/agent
  wording vs C17 — **accept** the Task 9 exemption plan (verbatim data). ta-sentinels compiled only on fixtures —
  main must look at it in Task 9.
- tt-map: targets `sec:` only, appendix mentions dropped (TT-6 app:curriculum, TT-20 app:lessons) — **change**:
  add the appendix labels as targets and let C15 require every target (M2); the statements themselves name those
  appendices. Note: the state file's «each rationale names exactly ONE section» is wrong for CHG-R3-P1-02 (3.3 and
  2.1), but the tests handle it. R3 P7 row→TT derivation — **accept** (spot-checked CHG-R3-P7-03 → TT-4). TT-13
  concept if-else and S,F,F — **accept** (hand-checked). TT-5 wording — **change** (m5); TT-7/TT-13 evidence — **change** (m6).
- thesis-checks-final: report_tex compared via a temp file — **accept**. C15 skip rule — **accept**. Missing
  producer → `expected` — **accept**. page_map shared with C12 — **accept**. Not running C05 with the key — **correct**;
  make that the default (m12).

## Notes for Task 9 (main)
- The committed delphi_macros.tex is stale against the new report_tex (header line 2 + appended macros) and
  track-A-descriptives.json does not exist: C05 and `analyze.py --check` fail until Task 9 regenerates them.
- Scratch outputs: C:/Users/<user>/AppData/Local/Temp/claude/…/scratchpad/gen/ and th-rev/ (not in the repo).

## AI-use line
Logged with scripts/logs/ai_log.py (actor review-delphi-report, kind review, review pending).
