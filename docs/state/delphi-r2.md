# State: Delphi R2 (Track A) — main session

Plan: `docs/plans/2026-11-30-delphi-r2.md` (Plan agent opus/max, 2026-11-30). Protocol `docs/specs/delphi-protocol.md` + amendment A1 are binding and override the plan.

## Goal
R1-RT retest and round R2 of Track A per protocol §10.2–10.8: comment pool, dispositions, new-item groups, minimal logged revision set, R2 bank/packet/instruments/prompts with controlled feedback, neutrality review, freeze, one 12-spawn batch, records, R2 analysis, §10.5 stop decision.

## Checklist
- [x] Task 0 — pre-specification (run-log entry «R1→R2 pre-specification», A-01…A-14, policy, lots, A-11; DEV-04..06) — 2026-11-30T19:20Z
- [ ] Task 1 — record_round.py seeds/parts/retries/CLI (TDD) → agent delphi-r2-tooling-a
- [ ] Task 3 — qual.py part A (TDD; real-data run by main) → agent delphi-r2-tooling-a
- [ ] Task 4 — qual.py part B + test_delphi_r2.py → agent delphi-r2-tooling-a; feedback.py / analyze.py / report_tex.py → agent delphi-r2-tooling-b
- [ ] Task 2 — R1-RT retest (quiet window: no agent running) — D2: full retest P01, P06, P08, P11 unless time forces the cut
- [ ] Task 5 — qualitative pass per proposal (worksheets only; fresh context)
- [ ] Task 6 — groups, declines, cap
- [ ] Task 7 — change set, versions, wording
- [ ] Task 8 — Gate A (user approval)
- [ ] Task 9 — spec edits + R2 packet (agent delphi-r2-revisions)
- [ ] Task 10 — R2 bank, packet map, lint, diff
- [ ] Task 11 — neutrality review (agent) + Gate B (user)
- [ ] Task 17 — risk coding
- [ ] Task 12 — build R2 inputs, size check, freeze
- [ ] Task 13 — R2 batch (fresh 5-hour window, quiet)
- [ ] Task 14 — record, retries
- [ ] Task 15 — R2 analysis
- [ ] Task 16 — R3 or cut (user)

## Decisions
- D1 (Task 0): interpretations A-01…A-14, lot formulas, minimal-change policy and reporting rule adopted as written in the plan; recorded in the run log before any open answer was read.
- Deviation from the plan's actor table (not a protocol deviation): Tasks 1 and 3 (code) go to tooling agents instead of the main session, to keep the main context small; the main session runs qual.py on the real data itself (Task 3 step 5) and reviews the diffs.

## Candidate changes (Task 5 fills)
Pre-identified fidelity candidates (policy rule 1 (a); found by thesis writers, checked by main in the code 19:30Z, before any open answer was read — they need no panel trigger):
- F-1 P5-§1.9 says the rule-based reply uses the «що далі» line only when there is no diagnosis or hint; `Project/ai_tutor.py` `rule_reply` (l. 314–340) always appends the E3 «що далі» line (id `level`) when the packet has level data, and the general advice only when there is neither diagnosis nor hint. Source spec: xai-design §7.10.
- F-2 P5-§1.9 fallback list lacks the internal-error case (`rule_reply(..., "internal_error")`, ai_tutor.py l. 377–379). Editorial-level; include only if F-1 changes the same bullet anyway.
- Spec-only (no packet text; fix with the Task 9 spec edits or after R2, as `[implementation]` rows if they touch a mapped section): xai-design §7.4 (V-2 checks reply and explanation), §6.3 (M-IDXVAL-01 priority 85 in curriculum.json vs 32), §5.4 (resolved_incorrect pupil text), software-spec S-20.

## Next (19:25Z)
Task 0 committed. Tooling agents running: tooling-a ac9bb847cc4d4b3d8, tooling-b a564e7b27cfc44da0. Then Task 3 step 5 (main), commits, then R1-RT in a quiet window.
- 2026-12-01 ~05:30Z: Tasks 1, 3 (code) and 4 DONE (tooling-a/-b, reviewed by review-delphi-r2-tooling, 8 findings fixed test-first; scripts suite 990 passed, 11 skipped). analyze re-run: R1-stats byte-identical, --check 0. Run-log entry with tool hashes. NEXT: Task 3 step 5 on real data (qual.py pool → pool --check → worksheets → skeletons --next R2), then QW and Task 2 (R1-RT batch) only when NO agents run; then Tasks 5–7 (main) → Gate A (user).
- 12-01 ~05:45Z Task 3 step 5 DONE on real data (pool 783; 7 worksheets; skeletons) → commit «Delphi tooling: qualitative worksheets and record skeletons». NEXT: QW + Task 2 (R1-RT batch) needs a quiet window: no agents running, advisor disabled (CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1), git clean. Tasks 5–7 (dispositions, grouping, risk coding) can run before or after R1-RT.
- 12-01 ~09:50Z Gate A approved by the user (D29). NEXT: (a) R1-RT now (quiet window): Task 2.1–2.3 freeze → QW → batch → record → analysis; (b) then resume delphi-r2-tooling-a for the [fidelity] change kind (TDD) → delphi-r2-qual adds CH-R1-07 / P5.7v2 → mark-reviewed → commit «Delphi R2: revision records» → Task 9.
- 12-01 ~06:35Z R1-RT batch DONE (4/4 audit passed, 4/4 valid on attempt 1; DEV-07 Claude Code 2.1.333) → commit «Delphi R1-RT: responses recorded». NEXT: Task 2.6 analysis (analyze --track A; R1-stats byte-identical; κ, exact/±1 agreement in run log) → «Delphi R1-RT: analysis recorded». Then [fidelity] kind (tooling-a) → CH-R1-07/P5.7v2 (delphi-r2-qual) → mark-reviewed → «Delphi R2: revision records» → Task 9.
- 12-01 ~06:45Z R1-RT analysis recorded (pooled κ_w 0,821; exact 0,909; ±1 1,000; conformity control 15/164 changes, index 0). NEXT: [fidelity] change kind (resume delphi-r2-tooling-a, TDD) → CH-R1-07/P5.7v2 (resume delphi-r2-qual) → mark-reviewed «Харченко О. Є., Семеріков С. О.» → commit «Delphi R2: revision records» → Task 9 (delphi-r2-revisions agent) → Task 10 → Task 11 neutrality + Task 17 risk coding → Gate B (user) → Task 12 freeze → R2 batch in a fresh 5-hour window.
- 12-01 ~07:40Z Task 8 DONE: records approved (reviewed_by filled), CH-R1-07 fidelity row + P5.7v2 → commit «Delphi R2: revision records». NEXT: Task 9 (spawn delphi-r2-revisions, opus/high: spec edits, R2 packet, changes.md; main verifies, spec commit, fill commit column) → Task 10 (main) → Task 11 + 17 → Gate B (user).
- 12-01 ~08:10Z Tasks 9–10 DONE (spec commit fe24020; R2 packet d8e02b76…; lint 0 errors; diff 10/0; freeze check: only risk codes pending). NEXT: Task 11 neutrality review (agent delphi-r2-neutrality, opus/high) ∥ Task 17 risk coding → fixes → Gate B (user) → Task 12 freeze → R2 batch in a fresh 5-hour window (QW9).
- 12-01 ~08:40Z Task 17 drafted by delphi-r1-riskcode: 49 codes (7 per proposal), 84 entries coded, codebook-lot filled example_id; freeze check: only 84 reviewed_by of codes. 9 merge judgement calls listed in docs/state/delphi-r1-riskcode.md for Gate B. Waiting for delphi-r2-neutrality.
- 12-01 ~09:20Z neutrality fixes applied, Task 10 rerun clean (packet 2c6755b0…). NEXT: commit, then Gate B (user approves fixes + risk codes) → mark-reviewed codes → Task 12 (build R2 inputs, size check, freeze) → R2 batch in a fresh 5-hour window.
- 12-01 ~09:35Z Gate B approved by the user (D30); codes reviewed; freeze check OK → commit «Delphi R2: Gate B recorded». NEXT: Task 12 (build R2 instruments/prompts, size check, freeze commit «Delphi R2: inputs frozen»), then the batch in a fresh 5-hour window.
- 12-01 ~09:55Z Task 12 DONE → commit «Delphi R2: inputs frozen». NEXT: Task 13 R2 batch at the START of a fresh 5-hour usage window (QW1–QW9; no other agents; git clean; advisor disabled); then Tasks 14–16 (audit/record, analysis, report).
- 12-01 ~10:05Z QW1–QW9 passed: editor-ch1/editor-ch2 stopped by a usage limit (429) ~09:58Z, their in-progress work committed in c544cf7 and pushed; no agent running; git clean; advisor tool absent (CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1); Claude Code 2.1.333 (DEV-07); memory 3 files, grep empty; panelist agent hashes = R1 values; preflight OK; fresh usage window (new login at ~10:00Z). Starting Task 13 (BATCH, R2, 12 panelists). While the batch runs, tracked files stay frozen: batch state is kept in the scratchpad delphi-private/R2-batch-state.md. After the batch: B6–B12 (Task 14), then resume editor-ch1/editor-ch2 via SendMessage.
