# delphi-items — state

**Status: DONE (2026-11-27).** Awaiting main-session review; nothing committed by this agent.

Task (from main session): prepare everything amendment A1 freezes: item bank (Track A P1–P7 + 3 sentinels; P8 items + scenario list for Track B), packets P1–P7 + X1 (S0 smoke) in materials/delphi/R1/packet/, packet tools (scripts/delphi/build_packet.py, lint_packet.py, tests scripts/tests/test_delphi_packet.py, TDD), draft docs/specs/delphi/amendment-A1.md (date/commit placeholders). No git writes, no agents, no Delphi run.

## Status
- [ ] read protocol, decisions, tooling, specs
- [ ] tests + build_packet.py / lint_packet.py
- [ ] items.json, sentinels.private.json, trace file
- [ ] packets P1–P7, X1
- [ ] p8-scenarios.json + P8 items
- [ ] amendment-A1.md
- [ ] pytest, AI-use log

## Notes / decisions
- [x] orientation done (2026-11-27): protocol §§0-6, 9, 13, 17-18; D16-D21; tooling state + build_instrument.py bank format; schemas; xai-design (whole), software-spec SDD-0/3/4, WP1, WP7a/b, WP8, WP10; topic-criteria; lesson-methodology (whole). Spec commit for packet-map = HEAD (specs unmodified).

## Plan (decided)
- Bank: materials/delphi/bank/items.json in tooling format (build_instrument.py docstring). Track A P1-P7 + P8 (track "B") in one file. NO sentinel/flaw_kind keys in items.json (main session asked identity only in private file); key in materials/delphi/bank/sentinels.private.json; build_packet.py `merge-key` writes a merged bank for analyze.py (which reads `sentinel` from bank items).
- Sentinel IDs mid-block (not last number): P3.4 (S-C), P5.2 (S-B), P7.5 (S-A); every sentinel cites a packet anchor (N7).
- Counts: P1 5, P2 6, P3 6(+1), P4 5, P5 6(+1), P6 7 (M-1,M-2,M-4,M-6,M-8,M-10,M-11), P7 5(+1) => Track A 40 substantive + 3 sentinels = 43 rated in R1; P8 7 => 47 substantive (range 40-48).
- S0: separate bank materials/delphi/bank/items-S0.json (X1, track S); S0 packet files materials/delphi/S0/packet/{01-context.md (dummy timetable), X1.md (incl. smoke questions + smoke_report format)}; 00-instructions.md copied from R1 by build_packet; probe.png/denied probe = main session.
- R0 pilot: build_packet appends pilot appendix (pilot_feedback format) to 00-instructions.md only for R0.
- Packet sources authored in materials/delphi/packet-src/R1/ (00-instructions.md with {{PROPOSAL_FILES}} placeholder, 01-context.md, P1..P7.md, pilot-appendix.md); build_packet builds materials/delphi/<round>/packet/ + hashes outside packet dir.
- P8 anchors: P8-§1.n = scenarios, P8-§2.n = screens S1-S6. SC04 dropped (contradicts C-4 monotonicity), ID retired; SC13 added (E4 no-diagnosis knowledge limit).
- Trace: materials/delphi/bank/packet-map.csv (anchor, spec_file, spec_section, spec_commit).
- D_B: rule-based per D21 Q6 (no date).
- Advisor consulted (after orientation). Adopted: sentinel key hash recorded in A1; sentinels get claims/spec_ids of the rule they violate; tests: merged bank has 3 sentinels, instruments from public vs merged bank byte-identical; sentinels declarative present tense, not mirror of a real item, spec numbers only; 00-instructions byte-identical S0/R0/R1 (no placeholder; reading order from instrument), R0 = + pilot appendix (disclose in A1); JSON sample in instructions validated by validate.py in a test; word budget avg <=970/proposal, one table OR formula per file; per-element implementation status (WP1, WP3, WP4, WP5a, WP7a implemented+tested; WP2a done uncommitted; WP6/WP7b/WP8 not); P6 status string flagged for main; p8: SC11 lot formula, SC12 sample-selection rule, S1-S6 -> WP10 filenames + P8-img paths, innerText rule; lint P8 refs vs scenario file; claim coverage test; guard denies bank/ test; MASTER_SEED placeholder + suggested rule; float/BOM/dup = describe validate.py behaviour (warnings only) and raise as decision; --diff hunk->change rule frozen; neutrality review = pending (main session).
- Implementation status verified by grep (constants in student_model.py/selector.py/guards.py match spec values).
- NEXT: write scripts/tests/test_delphi_packet.py (lint first), then lint_packet.py.
- test_delphi_packet.py part 1 (unit tests lint/build/diff/merge) written; red (modules missing).
- lint_packet.py + build_packet.py written; 75 unit tests green (test_delphi_packet.py part 1).
- Item plan fixed: P1.1 RQ-01 §1.2; P1.2 deterministic decisions/LLM only chat §1.3; P1.3 derived-not-stored §1.4; P1.4 browser execution §1.5; P1.5 content file validated §1.6. P2.1 two-stage; P2.2 equal weights; P2.3 knock-outs; P2.4 selection rule; P2.5 chain; P2.6 HTML/CSS. P3.1 record-only; P3.2 AI label; P3.3 audiences differ; P3.4 SENTINEL S-C; P3.5 pupil text limits; P3.6 contrastive E2; P3.7 E4 class. P4.1 BKT; P4.2 a-priori params; P4.3 K_TRIES; P4.4 theta; P4.5 stuck rule. P5.1 packet; P5.2 SENTINEL S-B; P5.3 validation; P5.4 ladder; P5.5 guard; P5.6 delimiting; P5.7 fallback. P6.1-7 = M-1,M-2,M-4,M-6,M-8,M-10,M-11. P7.1 PII redaction; P7.2 notice; P7.3 about page; P7.4 teacher evidence view; P7.5 SENTINEL S-A (tutor addresses pupil by name; name+class sent); P7.6 override. P8.1-7 (E1 pupil SC01/SC02/S2; E1 teacher SC03/S5; E2 SC05-07/S3; E3 SC08-09; E4 SC10/SC11/SC13/S1; E5 SC12/S4; E0 S6).
- NEXT: write packet sources materials/delphi/packet-src/R1/ (00, 01, P1..P7, pilot-appendix), S0/ (01, X1).
- packet-src/R1: 00-instructions (469 w), 01-context (690 w), P1 (602), P2 (754), P3 (655) written, lint clean. NEXT: P4-P7, pilot-appendix, S0/01-context + X1.
- P4 (753), P5 (838), P6 written + lint clean. FINDING for main: lesson-methodology §1.7 says grade-8 tutor segment ≈8 min, §3.2/§6 'values adopted' say 10 min; packet uses 10 (values adopted).
- P7 (709) written, lint clean. Track A total ≈6240 words. NEXT: pilot-appendix.md, S0/01-context.md, S0/X1.md.
- pilot-appendix.md, S0/01-context.md, S0/X1.md written (S0 smoke questions in X1.md, own heading). NEXT: items.json, items-S0.json, sentinels.private.json, p8-scenarios.json, packet-map.csv.
- items.json (P1-P8), items-S0.json, sentinels.private.json written. lint: dirs P8-img and img (S0 probe) allowed.
- R1, R0, S0 packets built (materials/delphi/<round>/packet + packet-hashes.json); lint: 0 errors (13 uncited-anchor warnings = context-only elements). Instruments build for R1 (12), R0 (2), S0 without warnings (scratch only; real instruments wait for MASTER_SEED).
- S-C shortened (word-range check). SC13 DROPPED (no-diagnosis is unreachable: generic M-RUN-01/M-OUT-01 fire on every failed check) -> 11 scenarios; P8.5 = SC10, SC11, S1.
- NEXT: p8-scenarios.json, packet-map.csv, deliverable tests (part 2), A1 draft.
- p8-scenarios.json written (11 scenarios; SC04 dropped w/ C-4 reason; SC11/SC12 lot formula; screens S1-S6 anchored P8-§1.12..§1.17 with WP10 names, states tied to scenario pupils). packet-map.csv written (spec commit c401f48).
- Removed packet passages not backed by specs (P1, P3, P7 cons/alternatives); R1/R0 rebuilt --overwrite; lint 0 errors; P8 items lint vs scenario anchors clean.
- NEXT: deliverable tests (part 2 of test_delphi_packet.py), then A1 draft.
- test_delphi_packet.py part 2 (14 deliverable tests: bank valid, instruments build w/o warnings, no key in public bank, merged bank 3 sentinels, key cannot change instruments, counts/ranges, claims C1-C10, R1 lint clean, P8 refs vs scenarios, src<->packets in sync, instructions identical S0/R0/R1, JSON samples validate, validate.py float/BOM/dup = warnings, guard denies bank/key/src, packet-map coverage): 89 passed. NEXT: A1 draft (docs/specs/delphi/amendment-A1.md).
- amendment-A1.md draft written (item table spliced from a1-table). NEXT: full pytest, AI-use log, advisor final check, state DONE.
- Advisor final check applied: S-C reworded in packet terms (no P(S)/P(G) notation); instructions sample neutral what_to_change; R1-B/R0-B instrument test added; WP2a labels verified in working tree (content.py V-C-01..14; test_parse_code_never_executes) and A1 notes WP2a uncommitted; packets rebuilt; A1 hashes + item table regenerated by script.
- Full suite: 617 passed, 5 deselected (-m "not network"). AI-use line appended (docs/logs/ai-use/delphi-items.jsonl, review pending).

## DONE — handover
- SENTINEL KEY: materials/delphi/bank/sentinels.private.json (main-session only; sha256 in A1 §1). items.json has no sentinel fields; merged bank via `build_packet.py merge-key`.
- Open for main (also in A1 §15): neutrality review (opus/high reviewer) not done; MASTER_SEED placeholder (proposed: G3 commit SHA); duplicate-key rule decision; mixed-status wording; methodology 8 vs 10 min; approve xai-design / lesson-methodology as sources; WP2a commit; S0 needs img/probe.png + denied/probe.txt; regenerate A1 hashes after pilot; build_p8_packet.py still to write.
