# State: delphi-r2-revisions (subagent) — plan Task 9 (spec edits, R2 packet, changes.md)

Status: DONE (2026-12-01) — all 7 changes applied; lint 0 errors (6 856 words); diff mapped 10 / unmapped 0; AI-use line logged. Nothing committed (main session commits).

## Goal (as given)
Apply the author-approved R1→R2 changes CH-R1-01..07 (materials/delphi/revisions/R1-to-R2.csv, Gate A D29,
commit c9e55fa) to the specs (only per `affected`), build materials/delphi/R2/packet (copy of R1 packet + edits +
markers « [змінено після раунду 1]»), rewrite 00-instructions.md per plan Task 9, write changes.md.
Drafts: docs/state/delphi-r2-qual.md. Verify: lint (scratch bank only, never write R2/items-R2.json), build_packet
diff, git diff --stat docs/specs. Forbidden: packet-src, bank, R1/, R1-RT/, revisions records, agents, scripts/,
Project/, *private* files (pass path only), commits/git add. Log one AI-use line.

## Progress
- [ ] state file created
- [x] state file created; R1 packet copied to materials/delphi/R2/packet (cp -p)
- [x] CH-R1-02 spec: xai-design §5.7 new bullet «Replay uses the current configuration (T-3)…» after Replay (F3)
- [x] CH-R1-03 spec: xai-design §9.2 sentence after the P-1..P-5 table: limits = A-TXT-1, not tested with pupils
- CH-R1-07: xai-design §7.10 already matches Project/ai_tutor.py rule_reply/ask_tutor (checked) → no spec edit
- [x] CH-R1-04 spec: lesson-methodology §1.7 (grade-7 «Explanation work» cell: ПР-1 oral/choice), §3.3 ПР-1 row (only where chosen; 7 oral/choice, 8–9 written; writing-difficulty option), §6 M-4 (item = P6.3v2 text; risk updated)
- [x] CH-R1-05 spec: lesson-methodology §4.1–§4.3 «Без мережі (b)» → «Без мережі або електроенергії (b)» (3×); §1.9 not in `affected` → untouched
- [x] CH-R1-06 spec: software-spec SDD-0.2 last row «Why»: provided by the deployment; condition of school use (CH-R1-06)
- Spec edits DONE (xai-design, lesson-methodology, software-spec; topic-criteria untouched – no row names it)
- [x] Packet edits applied with markers (drafts verbatim): P1 §4 bullet 2 (CH-R1-02); P3 §5 bullet 2 (CH-R1-03); P5 [P5-§1.9] (CH-R1-07, marker at element end); P6 [P6-§1.4] + §5 bullet 3 (CH-R1-04); P6 [P6-§1.9] (CH-R1-05); P7 [P7-§1.7] (CH-R1-06)
- [x] 00-instructions.md CH-R1-01 applied (step 1, step 2 addition, step 4 trimmed, step 5 verbatim from plan – checked by script, old 5 → 6, sample R2-P05/R2)
- [x] changes.md written (drafts verbatim, CH-R1-01..07)
- [x] Scratch bank (qual.build_next_bank → scratchpad/items-R2-scratch.json; R2/items-R2.json NOT written)
- [x] lint --track A: errors 0, warnings 9 (uncited-anchor only; R1 had 11), total 6 856 words
- [x] build_packet diff: mapped hunks 10; unmapped 0; exit 0
- [x] Words / N2 (R2): P1 643, 70/88=0,795; P3 697, 51/76=0,671; P5 885, 60/74=0,811; P6 860, 54/75=0,720; P7 788, 55/78=0,705; 00-instructions 694 (lint count). changes.md: qual.changes_md_problems → none
- [x] git diff --stat docs/specs: lesson-methodology, software-spec, xai-design only
- [x] AI-use line: docs/logs/ai-use/delphi-r2-revisions.jsonl
- Adjustments vs drafts: none to packet texts or changes.md; spec wording is mine (drafts gave only intent); dropped an unsupported «reverse proxy» detail from SDD-0.2; §1.9 A-M-1 of lesson-methodology not edited (not in `affected`).
- [x] Fixed CRLF introduced by Path.write_text on Windows (all edited files back to LF; use newline='\n' / binary writes from now on)

## Neutrality fixes (coordinator request; review materials/delphi/reviews/R2-neutrality.md) — DONE
Scope: M-1, M-2, M-3, i-1..i-4. May edit R1-to-R2.csv, R1-to-R2-items.json, R2 packet, lesson-methodology. Not: R2/items-R2.json, packet-map-R2.csv, packet-hashes.json.
- [x] M-1 packet: P4-§1.6 last sentence + «за тих самих налаштувань системи» + marker
- [x] M-1 CSV: CH-R1-02 item «P4.6 -> P4.6v2», change text names P4-§1.6, affected + P4-§1.6
- [x] M-2 CSV: CH-R1-04 affected + docs/specs/lesson-methodology.md#4.1 (commit column left fe24020 – main updates after the new spec commit)
- [x] M-1 changes.md: CH-R1-02 entry names P4.md [P4-§1.6]
- [x] M-1 items JSON: P4.6v2 added (text = P4.6; change_note on replay condition)
- [x] M-3 P3.N2 reworded (review text); i-1 P6.3v2, i-2 P1.N2, i-3 P3.N1, i-4 P4.N1 reworded (review texts); P6.3v2 change_note unchanged (still accurate)
- [x] M-2 spec: lesson-methodology §4.1 stage 3 (oral/choice, not before every check) and formative line («прогнози (усно або вибором варіанта; …)»); stage 2 «на аркуші передбачають вивід» left (worked example, not named by coordinator) – flagged
- [x] i-1 spec: §6 M-4 sentence = new P6.3v2 text
- [x] Checks (scratch bank scratchpad/items-R2-scratch2.json; R2/items-R2.json untouched): lint errors 0, warnings 9, 6 865 words; diff mapped 11 / unmapped 0; qual check --stage changes OK; P4 779 words, N2 48/70=0,686 (unchanged); changes.md CH-R1-02 35 words, no problems
- [x] AI-use line 2 logged. CH-R1-04 commit column still fe24020: main must update it after committing the §4.1/M-4 spec edit. No commits.
