# spec-asbuilt-fixes (state)

Status: IN PROGRESS (started 2026-12-01)

## Goal
Bring docs/specs (xai-design.md, software-spec.md, thesis-framing.md, topic-criteria.md) in line with the code as built
(Project/). Code is the source of truth; never edit Project/, scripts/, delphi docs, traceability.csv, claims-ledger.md,
my_thesis/, materials/. No commit, no git add.

## Fixes done
(none yet)

## Open
(none yet)

## Next steps
1. Verify and fix items 1-6 of the brief; run check_claims + pytest subset; ai_log line; mark DONE.

## Progress log (updated as work proceeds)
- [x] Item 1 (xai-design §7.1 steps 6-10, §7.3 stored record, §7.4 V-2, §7.6 scope, §7.8 evidence names + teacher note case, §7.10 reply parts + internal_error, §9.4): done. Evidence: ai_tutor.py _sanitize/_ask/rule_reply/ask_tutor, explain.py LABEL_*/teacher notes. Label case in spec already equals code (the mismatch is in sections.yaml, not the spec); only «Самооцінка ШІ (некалібрована): N.» case fixed.
- [x] Item 2 (xai-design §6.3 M-IDXVAL-01 32 -> 85; §5.4 resolved_correct/resolved_incorrect/stuck_review texts; §5.5 R-3 plural): done. Evidence: curriculum.json priority 85, explain.reason_text.
- [x] Item 3 (xai-design §9.2 check_student_text not runtime): done. Evidence: grep shows only tests + scripts/sim + scripts/examples.
- [x] Item 4 (software-spec SDD-2.1 overrides cols + watermarks note, SDD-2.2 rows, S-20 detail (CHAT_RATE=(6,60) confirmed; reserve_chat atomic pending row), WP8 CSV export as built (spec never said "levels only"; SDD-9 Q4 closed by D20 p.4), SDD-1.1 architecture-test scope). Evidence: db.py SCHEMA/_add_column/override_as_of/reserve_chat, app.py export_csv/CHAT_RATE, tests/test_architecture.py.
- [x] Item 5a (TOPIC-TBD in xai-design 13/355/492-507/826/1081, software-spec 12/226-232/468, thesis-framing 3/21/143/211/370 -> D18 topics). Real topic titles in curriculum.json: python-basics, conditions, loops, lists («Опрацювання списків» shortened in the UI vs D18 full wording).
- [ ] Item 5b topic-criteria.md relabel + K5 PROV values: in progress
- [x] Item 5b topic-criteria.md: status DRAFT -> approved at G1 (D18); §6/§7 headings -> final per D18; §7.1 heading; K5: L5 (3), T-a (3), T-b (3), T-c (3), T-d (2) PROV -> VER (evidence: docs/state/lit-novice.md D-K5 + stored verified qian2017 sorva2013 duboulay1986 radakovic2024 kohn2019 ettles2018 ...); values unchanged. STILL PROV (open): L1-L4, L6-L10, L12, T-e, T-f (no sources stored for panko1998, taipalus2018 etc.).
- [x] Item 6 extra fixes: xai-design §7.2 `level` item extra fields (tries_per_task, pool_short); §7.11 check_gemini_models.py does not exist (nor its test).
- Commands: check_claims.py OK; pytest -k "claims or spec or checker": 127 passed, 2 skipped.

## Open (not fixed; report)
- sections.yaml (my_thesis) quotes label with lowercase «згенеровано…» (code: «Згенеровано ШІ, може бути неточним»): outside remit.
- §5.4 teacher texts are English paraphrases, not verbatim UI strings (the code uses Ukrainian teacher texts); only resolved_* teacher texts were quoted exactly.
- K5 PROV remains for L1-L4, L6-L10, L12, T-e, T-f (no stored sources).
- UI topic title «Опрацювання списків» is shorter than D18 wording «…як наборів однотипних об’єктів».
- thesis-framing.md line 6 still says «Status: DRAFT for G1» (not in brief; G1 outcome note on line 3 supersedes).
- scripts/check_gemini_models.py and its test do not exist.

STATUS: DONE (2026-12-01)
