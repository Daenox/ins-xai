# delphi-report-c — state

**Goal:** Task 5 («Method objects for К») of `docs/plans/2026-12-01-delphi-reporting-and-final-sections.md`:
new `scripts/delphi/report_app.py` + `scripts/tests/test_delphi_report_app.py` (+ fixtures under
`scripts/tests/fixtures/delphi_report_app/`). TDD. Never open the real sentinel key. Do not write
into `my_thesis/generated/` or `materials/`. No commits.

## Status: DONE (see end)

## Done
- Read plan header, §0, A-31/A-33, Task 5, Task 9.

- Read real (non-key) inputs: manifest.json, requested-panel.json, R*/audit/audit.json (spawns[pid]:
  attempt, model_id_observed[], effort_observed[], passed), bank/items.json (44 R1 items incl. sentinels +
  P8 track B), R2/items-R2.json, R3/items-R3.json, packet-map CSVs, personas, agent template, R1 instructions,
  R1/prompts/P01.txt (relative paths only, DEV-04).

- Tests written: `scripts/tests/test_delphi_report_app.py` (12 tests: the 9 named + test_redact_unit,
  test_groups_match_protocol_section_7_1, ...); fixture key `scripts/tests/fixtures/delphi_report_app/sentinel-key.fixture.json`.
  Red run: collection error ModuleNotFoundError report_app (expected).

- Implemented `scripts/delphi/report_app.py`; own tests: 11 passed. (Checkpoint commit dc760dd by main.)
- Coordinator addition (2026-12-01): system name now «ІНС з XAI»; report (do not edit) any verbatim text with «Поясни».

- Scratch real-data run WITHOUT key (out-dir in scratchpad only): 6 files; no «Поясни», no user name/root path,
  no sentinel marker. Scratch LuaLaTeX compile: fixed T-D2 column widths (ID/title swapped; new test
  test_every_row_has_as_many_cells_as_columns), sloppy verbatim titles, and ligature breaks: `{}` does not stop
  luaotfload tlig (YAML `---` printed as em dash) -> now `\kern0pt{}` between pairs -- ,, << >> `` '' !` ?`.
  12 tests pass. (Checkpoints dc760dd, 9ff0dbc by main.)

- Scratch compile after the kern fix: 0 errors, 0 overfull boxes, 17 pages; YAML `---` prints as hyphens.

- Full suite: 1205 passed, 7 failed, 5 deselected. All 7 failures are in test_make_public_copy.py (public-copy
  agent's in-progress work, not mine).
- AI-use line written: docs/logs/ai-use/delphi-report-c.jsonl (review pending).

## Status: DONE (report handed back; main runs the real-data step with --key in Task 9)

## Follow-up: review m8 (docs/state/review-delphi-report.md; code was committed as a05d7c2 by main)
- Test-first: added test_unfielded_track_a_proposal_is_an_error (P2 with no items in the R1 bank) and
  test_unfielded_track_b_with_a_b_round_is_an_error; red (2 failed), then fixed.
- report_app.py: new `not_fielded_note()` — the label «не оцінювалася (DEV-11)» applies only to a Track B proposal
  while the manifest has no Track B round; any other unfielded proposal raises ValueError. Used by ta-proposals
  and ta-items (render_items now takes the manifest).
- 14/14 own tests pass; real-data output (scratch, no key) byte-identical to before the fix.
- Done: AI-use line written; main ran the full suite (1254 passed) and committed the fix as dab4066 (2026-12-02).

## For main / review
- The verbatim persona cards (P09, P12 «фахівець…») and the agent template («роль фахівця») contain wording C17
  may flag; per plan Task 9, exempt generated/delphi/ta-* from C17 if it fires.
- No «Поясни» in any printed verbatim text (scratch real-data run, no key).
- ta-sentinels was compiled only on fixtures (same longtable code as the others); check it in Task 9.

## Next steps
1. Write fixture study + 9 failing tests (+ groups/protocol test); run, watch fail.
2. Implement report_app.py; rerun; full suite.
3. Scratch run on real data WITHOUT key into scratchpad out-dir (read-only; no key) + scratch compile.
4. AI-use log line; mark DONE; handback.

## Design decisions (costly to rediscover)
- bank/items.json CONTAINS the sentinel items (no flag); sentinel IDs without key come from
  `analysis/R*-stats.json["sentinels"]` keys (public: td8 shows IDs). Fail closed: no key and no stats -> error.
  With key: key IDs must equal stats IDs (if stats exist), else error.
- Sentinel items are excluded from ta-items and from T-D2 counts in both modes (ta-items identical with/without key);
  their texts + flaw kinds only in ta-sentinels (key only). Thesis term for sentinels: «контрольні пункти».
- --check without key skips ta-sentinels (not "extra"); "extra" = any other `ta-*.tex` in out-dir.
- Hashes: packet sha from manifest; if it is sha256("") (S0 runs) fall back to <dir>/packet-hashes.json.
  Bank sha from manifest item_bank_sha256 (S0: «—»); inputs = sha256 of `<round>-inputs.sha256` (S0/R0: «—»).
- Panel audit round-major: header row per round (Claude Code version, isolation), rows per panelist.
- Verbatim: each source line -> escaped line + `\par`; empty -> `\medskip`; leading spaces `\hspace*{0.5em}`;
  inner extra spaces `\ `; `\allowbreak{}` after `/`, `\`, `_`; `-{}`/`,{}` break TeX ligatures.
  Redaction before escaping: repo root (all spellings) -> «<корінь репозиторію>», home dir -> «<домашній каталог>»,
  bare user name -> «<користувач>»; safety net raises if a user name survives.

## Findings
