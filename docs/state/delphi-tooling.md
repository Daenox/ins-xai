# delphi-tooling (agent state)
Status: DONE (2026-11-27)
Goal: TDD tooling for the simulated Delphi study. Own scripts/delphi/*.py except stats.py; tests scripts/tests/test_delphi_*.py; fixtures scripts/tests/fixtures/delphi/. No git writes, no agents, no .claude/ edits, no edits to scripts/delphi/schema/. Final: full suite `python -m pytest scripts/tests -q -m "not network"`, then ai_log line (actor delphi-tooling, model claude-sonnet-5-5, effort high, kind code), then SubagentHandback (<=250 words).

## Orientation (done)
Read protocol (§4,5,6,8,9,10,11,12,13), agent template, both schemas + examples, stats.py, validator draft (scratchpad validate_delphi_schemas.py: 5 positive + 17 negative cases to port).
Real transcript format (Claude Code): rows type user (first row parentUuid null: message.content = prompt string), assistant rows message.model + message.content[tool_use{name,input}], user rows content[tool_result{tool_use_id,content,is_error}], agent-<id>.meta.json {agentType, model, effort}.

## Plan / order (TDD each)
1 panelist_guard.py  2 validate.py  3 build_instrument.py  4 build_prompts.py  5 feedback.py  6 record_round.py (manifest+immutability; protocol name for manifest handling)  7 analyze.py  8 audit_transcripts.py  9 report_tex.py stub (if time)
Shared helper: scripts/delphi/dcommon.py (sha256, load stats by path, seeds).

## Done
(nothing yet)

## In progress / next
start with panelist_guard test

## Findings / protocol notes

## Progress log
- [resumed after usage-limit reset] advisor consulted: reorder = guard, validate, build_prompts(+agent defs), audit_transcripts (S0 parts) FIRST; then build_instrument, record_round; feedback/analyze/report_tex last. validate.py: only §8.4 rules as hard failures (schema + coverage + ID match); extra strictness (float 4.0, dup keys, BOM) = warnings -> proposed A1 clarification. Prompts: LF, no BOM, no trailing newline. Audit: decide executed vs blocked by joining guard.log (agent_id) with transcript; canary scan includes attachment rows; leakage scan excludes prompt/env rows.
- test_delphi_guard.py written (synthesised hook fixtures: scripts/tests/fixtures/delphi/hook_*.json; NOT recorded from a real run). panelist_guard.py written; 2 failures fixed (trailing-space path, log round on unknown agent type).
- panelist_guard.py DONE: 109 tests green (test_delphi_guard.py). Findings: pathlib strips trailing space in test paths (use string concat); guard logs raw agent_type; unscoped log scripts -> materials/delphi/guard-unscoped.log.
- NEXT: test_delphi_validate.py + validate.py (port 22 cases + coverage + first-valid-attempt selection + warnings), then build_prompts, audit_transcripts, build_instrument, record_round, feedback, analyze, report_tex.
- validate.py + dcommon.py DONE: 48 tests green (test_delphi_validate.py: 22 ported schema cases + coverage + IDs + warnings + first-valid-attempt + CLI). NOTE: heredoc with big python source failed in Bash tool; use the Write tool for files.
- NEXT: build_prompts.py (golden §8.6 template, agent defs), then audit_transcripts, build_instrument, record_round, feedback, analyze, report_tex.
- build_prompts.py DONE: 24 tests green (test_delphi_prompts.py). Choices (report as findings): ROUND_LABEL S0/R0/R0-B -> "1"; parts listed one per line "частина k з n"; retry prompts prompts/<ID>.tryN.txt; prompts/index.json with sha256 + persona sha256; agent defs written to materials/delphi/agent/ (never .claude/agents). Windows write_text translates \n -> \r\n (use write_bytes in tests/scripts).
- NEXT: audit_transcripts.py (S0-critical), then build_instrument, record_round, feedback, analyze, report_tex.
- panelist_guard.check_access(tool, raw_path, root, round, pid) extracted (shared with audit). guard tests still 109 green.
- test_delphi_audit.py written (synthetic transcripts); audit_transcripts.py NOT yet written (red: module missing). API: parse_transcript, copy_transcripts, audit_attempt, audit_round, check_batch_git, summarize_guard, probe_denied, guard_norm, scan canaries/leakage.
- audit_transcripts.py DONE: 38 tests green (test_delphi_audit.py; synthetic transcripts; real-transcript parse smoke test auto-skips if none). Blocked vs executed decided by guard.log join (+ fallback on message text, noted). Batch git check needs `git status --porcelain -uall` snapshots. Canary scan covers whole raw transcript.
- NEXT: build_instrument.py (bank format defined by tooling; golden seed; split into parts; retest byte copy; warn on empty packet_refs for initial items), then record_round, feedback, analyze, report_tex.
- build_instrument.py DONE: 22 tests green (test_delphi_instrument.py, fixture bank_fixture.json). Bank format documented in module docstring (tooling-defined; freeze in A1). Golden shuffle pinned for TESTSEED/R1/P03 (P7,P5,P3 ...). Parts split at block boundaries; write refuses to overwrite differing files. Warns (N7/I6) on initial items with empty packet_refs (sentinels in fixture have none -> distinguishable).
- NEXT: record_round.py (+test_delphi_record_round.py, test_delphi_immutability.py), then feedback, analyze, report_tex stub.
- record_round.py DONE: 25 tests green (test_delphi_record_round.py 23 + test_delphi_immutability.py 1... see suite). packet_sha256 golden (code-point sort, raw bytes); verify_manifest returns [] when no manifest; AI-use line per spawn via scripts/logs/ai_log.append (actor delphi-panel).
- NEXT: feedback.py (+test_delphi_feedback.py): pool/dedupe/anonymize (incl. Cyrillic Р03), IDs after seeded shuffle, stats via stats.py, per-panelist shuffle, budget k rule (subset seed = sha256(f"{seed_int}|{list_id}")[:8]); then analyze.py, report_tex stub.
- feedback.py DONE: 20 tests green (test_delphi_feedback.py). Concrete formulas recorded in module docstring: pool seed int(sha256(f"{master}|{prev_round}|pool|{kind}|{key}")[:8],16); per-panelist list shuffle seed int(sha256(f"{panelist_seed}|{list_id}")[:8],16) with panelist_seed = §5.8 seed of (master, NEW round, panelist); budget k = largest uniform per-list cap. FINDING: anonymise-before-dedupe means comments differing only by a panelist ID merge (design choice; protocol order unspecified). Bank needs `parent_id` (internal) for revised items.
- NEXT: analyze.py (+test_delphi_analyze.py, hand-computed fixture), then report_tex stub, then full suite + ai_log + final report.
- analyze.py DONE: 31 tests green (test_delphi_analyze.py, hand-computed fixture in the test docstring). NOTE (honest): analyze.py was written BEFORE its tests (TDD slip); tests were then written from hand-computed values independent of the code, and the module was temporarily moved away to confirm they fail (collection error) before restoring. Not implemented: protocol 11.7 (c) tier/group descriptives and (d) position effect.
- NEXT: report_tex.py stub (+small test), full suite, ai_log, final report. Also double-check: README/usage notes in state file for main session (hook install).
- report_tex.py stub DONE (4 tests): writes my_thesis/generated/delphi_macros.tex (macros only; tables/figures T-D*/F-D* not generated).
- Fixed: guard test that touched the real materials/delphi (script-location fallback) now uses a copied script in tmp.
- Full suite: 515 passed, 5 deselected (-m "not network") before the final guard-test tweak; re-run at the end.
- NEXT: advisor review, AI-use log line, SubagentHandback.

## FINAL (DONE)
Advisor fixes applied (tests first): copy_transcripts/audit_round now skip foreign agents and other-round panel transcripts (reported under `ignored`); Track B inherits the Track A R1 flags (compute_flags); check_batch_git allows ACTIVE_ROUND.
Suite: python -m pytest scripts/tests -q -m "not network" -> all green (see final report for the count). AI-use line appended (docs/logs/ai-use/delphi-tooling.jsonl).
Per-module tests: guard 109, validate 48, prompts 24, audit 41, instrument 22, record_round+immutability 25, feedback 20, analyze 33, report_tex 4.
Not done (list for main session): build_packet.py (+--diff), build_p8_packet.py, lint_packet.py, report tables/figures T-D*/F-D*, analysis 11.7 c-d (tier/group descriptives, position effect), verify_all.sh wiring of `analyze.py --check`.
Findings: S0 packet needs X1.md (schema requires packet_file; reading_order unique) and smoke-only questions have no instrument field; guard allows <ID>.json/.try2/.try3 in every attempt (looser than 8.2, audit (d) catches); Mode B needs mirrored dir layout; ACTIVE_ROUND must be ASCII/UTF-8 (BOM ok); pass agent_definition_file in spawn records so manifest re-hashes agent defs; sentinels with empty packet_refs differ from anchored items (N7) -> recommend every sentinel cite an anchor; bank format + parent_id are tooling-defined (freeze in A1); warnings-not-errors rule (float 4.0, BOM, dup keys) needs A1 clarification; anonymise-then-dedupe; ROUND_LABEL S0/R0 -> "1"; unverified until S0: agent_type/agent_id in hook input, how blocked calls look in transcripts, omitClaudeMd. analyze.py was written before its tests (disclosed).
Main-session install: 1) python scripts/delphi/build_prompts.py --agents -> review materials/delphi/agent/*.md -> copy to .claude/agents/; 2) restart/confirm /agents, trusted workspace; 3) echo '{}' | python scripts/delphi/panelist_guard.py must exit 2; 4) write ACTIVE_ROUND before each batch (NONE after); 5) S0 confirms hook-input fields.
