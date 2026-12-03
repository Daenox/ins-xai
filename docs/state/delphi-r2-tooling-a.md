# delphi-r2-tooling-a — state — DONE incl. review fixes and fidelity kind (2026-12-01)

**Task (from main session):** implement Delphi R2 tooling test-first per `docs/plans/2026-11-30-delphi-r2.md`:
1. Task 1 Steps 1–5 (`scripts/delphi/record_round.py`: seeds.json, instrument parts, retries, CLI `hash-packet`, `record-batch`; write `materials/delphi/requested-panel.json`). No run log / commit.
2. Task 3 Steps 1–4 (`scripts/delphi/qual.py` part A + `scripts/tests/test_delphi_qual.py`). No real-data run.
3. Task 4 deliverable 1 (`qual.py` part B + tests).
4. Task 4 deliverable 4 (`scripts/tests/test_delphi_r2.py`, skipped until files exist).

Constraints: do not edit feedback.py/analyze.py/report_tex.py (agent tooling-b), frozen tools, immutable data; no commits; synthetic fixtures `qual_*`/`record_*`.

## Status
- [x] state file created (this)
- [x] Task 1 red: 6 new tests in scripts/tests/test_delphi_record_round.py fail (25 old pass)
- [x] Task 1 green: 31 passed (record_round.py: attempt_name, instrument_files_and_seed, attempt_validation_status, agent_hashes_for, write_packet_hashes, record_batch, CLI hash-packet --write / record-batch)
- [x] materials/delphi/requested-panel.json written (= R1 audit per-spawn requested, cross-checked with plan table)
- [x] Task 3 red: scripts/tests/test_delphi_qual.py written (10 part-A tests), fails on import
- [x] Task 3 green: scripts/delphi/qual.py part A (pool/worksheets/skeletons, lot, load_round_responses, build_round_pool); 9 passed
- [x] Task 4.1 red: 19 part-B tests appended to scripts/tests/test_delphi_qual.py, all fail (9 part-A pass). Impl drafted in scratchpad qual_b_impl.py (resume 2026-12-01 after checkpoint 4a2aeca)
- [x] Task 4.1 green: part B spliced into scripts/delphi/qual.py (groups, codebook-lot, next-bank, check, digest, mark-reviewed); test_delphi_qual.py 28 passed
- [x] Task 4.4: scripts/tests/test_delphi_r2.py (12 tests; 11 skip until files exist, guard test synthetic and passes); logic sanity-checked on R1 analogues (sample validation, prompt render)
- qual.audit_failed_names now delegates to analyze.audit_failed_dir (tooling-b's final helper)
- [x] full suite green: `PYTHONUTF8=1 python -m pytest scripts/tests -q -m "not network"` → 920 passed, 11 skipped (test_delphi_r2.py), 5 deselected; AI-use line in docs/logs/ai-use/delphi-r2-tooling-a.jsonl
- record_round.py sha256 8145a45a08b7ca2ea6701de333b5d489c014d7d580c3409f291627462f1d8800; qual.py sha256 a389746c1d3d6c0b9bed7efeda777463dde26e06db9e84b975d3ecfa6fcf3a5d
- Next (main session): review, commit; Task 3 Step 5 real-data run (pool, worksheets, skeletons)

## Notes / decisions
- record-batch: added `--root` and `--ai-log-dir` (default <root>/docs/logs/ai-use) for testability; --notes goes to header and each record (R1 practice); without --retry refuses if round already in manifest; --retry appends note 'retry batch <start> – <end>: <notes>' and only unrecorded (round,pid,attempt).
- qual.py part B design (decided): groups reads analysis/<R>-comment-pool.json (recorded file) + revisions/<R>-new-item-assignments.csv; new_ids joined by ';'; lot round = --round (R1), master = bank master_seed; `groups` without --finalize preserves existing declined_* decisions/reasons of unchanged groups; --finalize resets included/not_selected_cap to candidate then greedy cap (2/proposal, 8/round), reason filled for not_selected_cap. check stages cumulative (records ⊂ changes ⊂ freeze); --proposal filters records stage only. mark-reviewed --target dispositions|codes (default dispositions), value '<by>, <date>'.

## Review fixes (coordinator message 2026-12-01, findings 1–8)
Verified against protocol §10.2 steps 5–6, §10.5 (rejection = «rejection consensus») and plan Task 4.
Decisions:
- F1 accept: changes/freeze reject `candidate` rows; recompute finalize_groups on a copy (declines kept) and compare decision + resulting_item_id.
- F2 accept: changes.md entry = any line containing a CH id (first id on the line) plus following lines until the next CH line or a heading without an id; every CSV id needs an entry; ≤ 80 words incl. the id.
- F3 accept: rule (a) needs R1 status exactly "none" (rejection is a consensus type per §10.5; missing/not_classified refused). Fixtures "no_consensus" -> "none".
- F4 accept, option 1: [editorial] rows may not list a whole proposal file (P<k>.md / X1.md) in `affected`; they must name the anchor/section (checked from the changes stage on). Keeps frozen diff_packets unchanged and makes the editorial claim per passage.
- F5 accept: groups errors if a declined group's membership changed or the declined group disappeared.
- F6 accept: analyze open_after_last_round = [] when only one round analysed.
- F7 accept: rule (a) counts only C entries of the parent item and CHG/RISK entries of its proposal.
- F8 accept: next-bank refuses next_round != "R2".
Progress:
- RED (after resume, checkpoint a1dd201): review-fix tests inserted in scripts/tests/test_delphi_qual.py (13 new incl. params) and test_delphi_analyze.py one-round assertion -> []; 17 failed as expected; fixtures 'no_consensus' -> 'none'.
- GREEN F2 (changes_md_problems any-format entries + change_ids coverage), F3 (status must be 'none'), F7 (rule_a_triggers) in scripts/delphi/qual.py.
- GREEN F1 (_check_groups_final in changes/freeze), F4 (editorial rows may not list P<k>.md/X1.md), F5 (declined_group_drift in groups + records check; records check no longer stops at a missing dispositions file), F8 (build_next_bank R2 only). test_delphi_qual.py: 44 passed.
- GREEN F6: analyze.py open_after_last_round = [] when only one round (docstring updated); test_delphi_analyze adjusted; in-memory recompute: R1-stats.json byte-identical, open list []. qual.py docstring updated.
- DONE: full suite `pytest scripts/tests -q -m "not network" -p no:cacheprovider` -> 990 passed, 11 skipped, 5 deselected. qual.py sha256 b6cb23461070b207a0742e7e685a725042418cf355b310b5debb772dccc2684d; analyze.py 7c0c46099c180f28f2c4dd6c086be5bc8f61ff996eb7709f85b8e063ba2d7c65; record_round.py unchanged 8145a45a…. AI-use line added. Next: main session reviews/commits; regenerate track-A-summary.json with analyze.py (R1-stats.json unchanged).

## Fidelity kind (coordinator 2026-12-01; decisions.md D29 (2))
Task: add change kind `[fidelity]` to qual.py check rules (7 rules in the coordinator message). build_packet.py/lint_packet.py do not parse kinds (grep: no 'editorial|design|wording' in them) -> nothing frozen rejects it.
Decisions: evidence token = `Project/<path>` or `docs/specs/<file>.md#…` / `docs/specs/<file>.md §…`; packet anchor token = `P<k>-§…`; "rationale names the evidence" = rationale contains the file name (basename or stem, case-insensitive) of at least one evidence token. Freeze: non-editorial -> material already, so fidelity hunks are material; vN justified by the material hunk.
Progress:
- RED: 7 fidelity tests (+params) appended to test_delphi_qual.py; freeze_ready gained r2_files; fail on unknown tag.
- GREEN: qual.py TAGS + 'fidelity'; fidelity_row_problems (evidence token, packet anchor, rationale names evidence); whole-file rule extended to [fidelity]; rule (a) stays [wording]-only; freeze/digest need no change (non-editorial = material; digest counts by tag). test_delphi_qual.py 54 passed. Note: draft CH-R1-07 affected 'docs/specs/xai-design.md#7.10; P5-§1.9' fits; its rationale must name xai-design (or ai_tutor.py if Project/ai_tutor.py is added).
- DONE: full suite -> 1005 passed, 11 skipped, 5 deselected. qual.py sha256 7dba8b10afa2facf613feb20035049f91e6e0ed7694f1b657efc2ac48b309d89. AI-use line added. No commit.
