# delphi-a1-fixes — state

Status: DONE (2026-11-28; not committed — main session verifies and commits)

## Goal
Apply the fixes from `materials/delphi/reviews/R1-neutrality.md` (B1–B4, S1, M1–M9, m1–m18) per decision D23
(`docs/logs/decisions.md`): packet sources, bank, instructions (S0 appendix), validate.py (duplicate keys invalid,
integral floats warn, BOM warn; TDD), lesson-methodology §1.7 (8 → 10 min), A1 §5/§9/§10/§14/§15, rebuild packets,
lint, A1 table/hashes, full test suite, re-review note (§6 in R1-neutrality.md). No commits, no git index changes.
MASTER_SEED stays a placeholder. Sentinel key never in panelist-visible files.

## Plan
1. Read review, D23, A1, protocol, packet-src, bank, tooling.
2. B1–B4, S1(+m18), M1–M9, m1–m17.
3. validate.py TDD (D23 (3)).
4. lesson-methodology §1.7; A1 §5, §9, §10, §14 items 7–8, §15.
5. Rebuild packets, lint, a1-table, tests.
6. Re-review note §6; AI-use log; DONE.

## Done
1. D23(3) TDD done: tests `test_bom_is_a_warning_only`, `test_duplicate_json_keys_make_the_file_invalid_with_a_reason`,
   `test_non_integral_rating_is_invalid` (passed already: schema), `test_duplicate_key_attempt_is_schema_invalid_and_next_attempt_counts`
   (test_delphi_validate.py); pinned test renamed to `test_validate_rejects_duplicate_keys_and_warns_on_integral_float_and_bom`
   (test_delphi_packet.py). Seen failing (DID NOT RAISE), then `scripts/delphi/validate.py` load_json raises ValueError
   «повторюваний ключ JSON: …»; docstrings updated. 141 passed in those two files.
2. S1 + B1 TDD: tests `test_build_s0_appends_s0_appendix_to_real_instructions_and_uses_dummy_context`,
   `test_instructions_of_s0_and_r0_are_r1_plus_their_appendix_only` (renamed), `test_s0_appendix_sample_is_a_complete_valid_s0_response`,
   `test_instruction_sample_uses_ids_of_no_instrument` — seen failing; `build_packet.py` S0 = R1 + "\n" + S0/appendix.md;
   new `materials/delphi/packet-src/R1/S0/appendix.md`; `00-instructions.md` sample → P1.98/P1.99 + «умовні… довільні».
   Remaining 2 failures = packets not rebuilt yet (expected; rebuild at step 6).
3. Bank edited (`materials/delphi/bank/items.json`, via scratchpad script edit_bank.py keeping line format):
   texts P1.2 (m1), P1.4 (m2), P2.4 (m3), P2.5 (M8), P3.3 (M5), P3.4 («ймовірність», m11), P4.3 (B2), P4.5 (B3),
   P5.1 (M4), P5.4 (B4 option 1), P5.6 (m4), P6.4 (M6), P6.5 (m17), P7.5 (M7a); new P4.6 (m13, refs P4-§1.6, C2);
   sentinel refs P3.4→P3-§1.1, P5.2→P5-§1.3, P7.5→P7-§1.3. All items ≤ 25 words (max P5.4 = 25).
   `sentinels.private.json`: anchor_cited ×3 and P7.5 flaw prose updated; flaw kinds unchanged.
   Substantive count now 48 (cap) → no P8 split for m14.
4. Packet sources edited (materials/delphi/packet-src/R1): 01-context (M2 future tense + «ще не створено»; m6
   «Баєсівське»; m5 glossary +3: Апріорні параметри, Детермінована процедура, Формувальне оцінювання → 25 terms);
   P1 (M3 §1.1 + adv 1; M1 §1.2 status; m5 синтаксичне дерево paraphrase; m16; m7 adv 3; m11 «тренує»);
   P2 (m9 «зроблено»; m8 adv + risk); P3 (M1 status; m11 nested „…“ and «–» in example; m8 adv);
   P4 (m6 Баєса; m11 тренує, «ймовірність» ×4; m8 §2, §3); P5 (M1/m10 status; M4 §1.2 + pupil message; m5 еталонний
   paraphrase; m8 §2); P6 (M9 ×2; m11 „…“, «два-три»); P7 (M1/m10 status; §1.4 Стан line; m12 alt rewrite + new alt
   «узагальнені дані» + new risk).
5. `docs/specs/lesson-methodology.md` §1.7 grade-8 tutor segment «≈ 8 min» → «10 min (… D23 (5))».
   Note: grade 9 there says «≈ 10 min» vs adopted 10–12 min (not contradictory; left, reported).
6. Lint fix (pre-existing bug): S0 lint said X1-§1.1 missing → `lint_packet.py` collects X1.md anchors; test
   `test_s0_packet_lints_clean_with_s0_bank` (seen failing first). P7 N2 ratio was 0,59 after m12 → added pro
   «Дані учня бачать лише вчитель його класу й адміністратор.» (P7-§1.5) → 0,71.
7. WP7b landed at HEAD 79058c7 (coordinator msg; verified with git show HEAD: ai_tutor.py redact/rule_reply/student_view,
   explain.py E5 labels, _tutor_reply.html blocked reply for teacher, course.html PII reminder). Status lines re-derived:
   P3 «E1–E5, детектори, позначки реалізовано; E0 – ні»; P5 «… реалізовано; рядок «що далі» у відповіді на правилах і
   примітку для учня до пояснення від ШІ – ні»; P7 status + §1.1 «Стан: реалізовано…» + §1.4 «Стан: реалізовано…».
8. Rebuilt R1/R0/S0 (sha R1 78cf36ac…, R0 d11eb180…, S0 7c5caffb…); lint 0 errors all three (R1 11 uncited-anchor
   warnings); N2: P1 .77 P2 .91 P3 .73 P4 .69 P5 .81 P6 .82 P7 .71; words instr 485, context 752 (25 terms), proposals
   625/755/667/756/865/787/750, Track A total 6442; S0 instr 600. packet-map glossary row + lesson-methodology.
   Full suite (before the last status-line edit) 651 passed; delphi tests 144 passed after rebuild.
   A1 edited so far: §5 (M7b generic correction, anchors, limitation), §6 (D23 (6)), §7 (D23 (2)), §8 (m14), §10 (D23 (3)),
   §14 items 4, 6, 7, 8. Checkpoint commit 3930d90 by main includes partial edits (expected).
   NEXT: A1 header, §1 hashes, §3 counts, §4 table (a1-table), §9, §15; review §6 note; AI log; final suite.
9. A1 done: header (spec note), §1 hashes (bank bfa46c84…, key b15e7d52…, map adcb4533…, packets, tools incl.
   validate.py), §3 (P4 6, Track A 41+3, total 48), §4 regenerated via a1-table, §9 rewritten (counts, B1 sample,
   S0 appendix, m18 O4 checks, status re-derived at HEAD 9421883 + WP7b-dependent list), §14 item 8, §15 ticks.
   Removed a sentinel-ID leak from A1 §14 (now generic). MASTER_SEED placeholder kept.
   NEXT: review §6 note; AI log; final suite; DONE.
10. Review §6 appended to materials/delphi/reviews/R1-neutrality.md (sections 1–5 untouched). AI log: 4 lines in
    docs/logs/ai-use/delphi-a1-fixes.jsonl. Full suite: 651 passed, 5 deselected (was 618 before).
    Final advisor check, then report.

## In progress
Step 1 reading DONE (review, D23, A1, protocol §4–6, §8.4, §9.1, §10.8, packet-src P1–P7, bank, build_packet.py,
validate.py, tests). Code status at HEAD c617caf: explain.py E1–E4 committed (6342d46); E0 (/about-ai, WP8), chat
labels, chat wiring of guards (WP7b), AI notice, teacher override route: NOT in HEAD.

Plan details decided:
- S1: build_packet.py S0 = R1 00-instructions + "\n" + S0/appendix.md (TDD: change
  test_build_s0_uses_real_instructions_and_dummy_context and test_instructions_identical_across_s0_r0_r1).
- D23(3): load_json raises ValueError on duplicate keys (select_valid_attempts → schema_invalid with reason).
- Sentinel anchors: P5.2→P5-§1.3, P3.4→P3-§1.1, P7.5→P7-§1.3; also update anchor_cited in sentinels.private.json.

## Next steps
See plan.

## Findings / decisions
- WP7b-dependent status lines: (to fill)

## Final notes for the main session
- Status labels pinned to HEAD 9421883. Drift before freeze: WP8 (P3 status E0; P5 status «що далі»/pupil note; P7 status
  incl. §1.2, §1.3; P4 status override route); content (01-context §1 «ще не створено», P2 status, P1-§1.6 m16 clause).
- Decisions: S0 no longer byte-identical to R1 (A1 §14 item 4); total 48 and glossary 25 at caps; lesson-methodology §6
  M9 wording and §1.7 grade-9 «≈ 10 min» vs 10–12; P3.4 «наприклад ймовірність» (euphony favours «імовірність»; revert
  needs bank hash/a1-table regen).

## Follow-up (main-session decisions, 2026-11-28) — DONE
- lesson-methodology.md §1.7 grade 9 → «10–12 min»; §6 M-4/M-10 alternatives → adopted trade-off wording.
- Bank: «наприклад ймовірність» reverted to «імовірність» (sentinel spelling); items.json sha 10a0c370…; A1 §1 hash
  and §4 table regenerated (a1-table); A1 header and §14 item 7 updated; review §6 rows M7, M9, m11 updated.
- Packets rebuilt: unchanged hashes (R1 78cf36ac…, R0 d11eb180…, S0 7c5caffb…). Lint R1/R0/S0: 0 errors.
- Suite (ignoring test_checkers.py): 663 passed, 5 deselected. MASTER_SEED untouched; WP8 status lines untouched.
