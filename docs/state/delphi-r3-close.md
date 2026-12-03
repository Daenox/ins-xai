# delphi-r3-close — state

Status: **DONE** (2026-12-01) — records drafted, checks OK, digest written; pending the author's review at Gate C.

Agent: delphi-r3-close (claude-opus-5-5, high). Plan `docs/plans/2026-12-01-delphi-r3.md` Task 14.

## Goal (as given)
Draft the qualitative records of the final round R3 for the author's Gate C:
1. `materials/delphi/revisions/R3-dispositions.csv` (84 CHG): «прийнято частково» (thesis-only,
   rationale «Текст роботи: розділ …») or «не прийнято»; no «прийнято», no change_ids, reviewed_by empty.
2. `materials/delphi/revisions/R3-new-item-assignments.csv` (72 NEW): group ids G-P<k>-<nn>.
3. `qual.py groups --round R3` (declines only with reason), then `--finalize` (all candidates not_fielded).
4. `materials/delphi/analysis/R3-risk-codes.csv` (84 RISK) with R2 codebook; `R3-risk-codebook.csv`;
   `qual.py codebook-lot --round R3`.
5. `qual.py check --round R3 --stage records` (+ per proposal) → OK; `qual.py digest --round R3`.
AI-use line at end. No git add/commit. Never open *.private.*, responses/, transcripts/.
Approach per D36/D37: methodology suggestions = «напрям подальших досліджень»; F-P2-1 disclosed, not fixed.
Sentinel/remove requests: «Твердження не вилучають і не змінюють (процедура)».

## Steps
- [x] 0. Read plan, run log, D36/D37, R2 state (TT-2…TT-24), qual.py help, skeletons
- [x] P1 … P7 (dispositions + NEW groups + risk codes)
- [x] groups (61 groups: 7 candidates, 54 single) / declines (none) / finalize (7 not_fielded)
- [x] codebook (49 codes) + codebook-lot
- [x] checks (all OK) + digest (materials/delphi/reviews/R3-qual-review.md)
- [x] AI-use line (docs/logs/ai-use/delphi-r3-close.jsonl)

## Totals (84 CHG, 72 NEW, 84 RISK)
- Dispositions: «прийнято частково» 68, «не прийнято» 16 (R2: 63/21). Per proposal (partial/not):
  P1 12/0, P2 10/2, P3 8/4, P4 11/1, P5 6/6, P6 11/1, P7 10/2. change_ids and reviewed_by empty; longest
  rationale 295 chars. Changes vs R2 pattern: P3 +1 (05 via TT-9), P5 +1 (12 via new TT-25), P7 +3 (04, 05 via
  TT-21 «teacher chat rules», 02 via TT-24/TT-21).
- NEW groups: 61 (P1 6, P2 6, P3 7, P4 11, P5 11, P6 10, P7 10); candidates 7 → all `not_fielded`
  («наступного раунду немає (§10.5)»): G-P1-01 (3 panelists), G-P1-06 (3), G-P3-01 (3), G-P5-11 (2), G-P6-03 (4),
  G-P6-08 (2), G-P7-03 (2). Declines: none (each checked against R2/items-R2.json: related only — G-P1-01~P1.N1,
  G-P5-11~P5.N1, G-P6-03~P6.7, G-P7-03~P7.4; all in scope). G-P6-03 is the same idea the author kept in R2
  (R2 G-P6-08, D36 (4)).
- Risk codes: 84 rows, 49 codes used (all R2 codes except P3-K07), no new code; 76/84 (90 %) multi-code.
  R3-risk-codebook.csv: 49 rows, definitions byte-copied from R2-risk-codebook.csv, example_id by
  `codebook-lot --round R3`.
- Checks: `qual.py check --round R3 --stage records` OK; `--proposal P1…P7` all OK. Files UTF-8, no BOM, LF.
- Not mine in git status: scripts/tests/test_gen_macros.py, scripts/thesis/gen_macros.py,
  docs/state/thesis-fixes-1.md (another agent).

## Fidelity candidates
- None new. F-P2-1 (K5 «попередні») recurs in R3 entries; already decided at Gate A (D36 (2)).
- Checked, not candidates: NEW-R3-P4-03 / CHG-R3-P4-11 premise that pupils see the label «застряг» (pupil texts
  never use it; see P4 notes); RISK entries quoting 0,95 / 3 tries / k = 3 match P4-§1.2–§1.4.

## Open questions for Gate C
1. Generosity: 68/84 «прийнято частково» (R2 63/84, approved). Same rule as R2 (a request maps to a TT not
   already in the packet). Every partial row is a writer obligation (TT-2…TT-25; hand-off Task 16).
2. New TT-25 (tone of pupil texts and of the tutor) — accept as a 3.3 limitation? It makes CHG-R3-P5-12
   «прийнято частково» although R2's identical CHG-R2-P5-12 was «не прийнято». Recommendation: accept (evidence
   in explain.py check_student_text and ai_tutor.SYSTEM_PROMPT); alternative: drop TT-25, then P5-12 → «не
   прийнято» and the TT-25 clause is removed from CHG-R3-P1-09 (still partial via TT-4/TT-3).
3. CHG-R3-P7-10 mentions «резервні копії як рекомендація автора» (D36: backups are the author's recommendation,
   not a system feature) — confirm wording.
4. Grouping judgement calls: G-P3-01 {01,05,06} audio/simpler; G-P6-08 {09,11} ready lesson materials;
   G-P7-03 {03,09} teacher chat access log; G-P3-03 (single limit for all grades) kept apart from G-P3-01.
   Merging/splitting changes only candidate labels (nothing is fielded).
5. Risk coding: RISK-R3-P5-07 also names judgemental tutor remarks, which no P5 code covers; K05 fits the entry,
   so no new code (A-25 strict). Option: add P5-K09 «Оцінні судження тьютора» (would also suit TT-25).
6. Requests to remove/replace items are answered neutrally («Твердження не вилучають і не змінюють
   (процедура)»); no item is called a sentinel anywhere.


## Method notes (for resumption)
- Helper: scratchpad subfolder `r3close/upd.py` + `p<k>.json` patches ({"disp": {id: [disp, rationale]},
  "assign": {id: gid}, "risk": {id: codes}}); writes CSV with csv.writer, LF, UTF-8. NOTE: on first write I
  accidentally overwrote a pre-existing `upd.py` in the scratchpad root (the R2 agent's helper, recreatable); moved
  mine to `r3close/`; nothing else in the scratchpad was opened.
- R3 packet P1–P7 + 01-context are byte-identical to R2 (changes.md: only CH-R2-01 in 00-instructions.md), so the
  R2 agent's fact checks of the packet still hold.
- Final-mode `check --stage records --proposal Pk` also requires risk codes and finalized groups → per-proposal
  checks only after `groups --finalize`.
- Group ids restart per round (G-P<k>-<nn>, R3 file).

## TT mapping (R3)
Existing TT ids reused (see docs/state/delphi-r3-qual.md). New:
- TT-25 (3.3) tone of pupil texts is not a checkable requirement: `Project/explain.py` check_student_text
  (l.149–167) checks only P-1 sentences, P-2 ≤ 25 words, P-3 forbidden stems, P-4 decimals/percent, P-5 level codes;
  templates contain no peer comparison (grep «однокласник/інші учні» in explain.py, templates: none), but absence
  of ability judgements / presence of a next step are not checked, and tone was not tested with pupils.
  xai-design.md has no tone requirement (grep «тон»: none). Also the tutor: `Project/ai_tutor.py` SYSTEM_PROMPT
  (l.69–88) says only «доброзичливий ШІ-тьютор» and does not forbid judgemental remarks about the pupil or the
  task's difficulty; tutor tone not tested with pupils. Used by CHG-R3-P1-09 and CHG-R3-P5-12.
  NOTE: R2's CHG-R2-P5-12 (same request) was «не прийнято»; R3-P5-12 is «прийнято частково» because TT-25 is new
  → Gate C question.

## Progress
### P1 — drafted
- CHG: 12 × «прийнято частково» (01 TT-3; 02 TT-2+TT-4+TT-6; 03 TT-2+TT-4; 04 TT-4+TT-3; 05 TT-2+TT-4; 06 TT-2+TT-3;
  07 TT-4+TT-3; 08 TT-2+TT-4; 09 TT-4+TT-25+TT-3; 10 TT-3; 11 TT-2; 12 TT-4). Same pattern as R2 (12/0).
- NEW groups: G-P1-01 min hardware/browser/network incl. preload {01,02,09}; G-P1-02 teacher pre-lesson check
  scenario {03}; G-P1-03 config version + shown text in each decision {04}; G-P1-04 DPIA with roles before pilot
  {05}; G-P1-05 tone of pupil feedback {06}; G-P1-06 accessibility (WCAG, screen reader, zoom, audio) {07,08,10}.
  Duplicates of items: none (G-P1-01 related to P1.N1 caching; G-P1-03 related to P7-§1.3 config code).
- Risk codes: all existing P1-K01…K07; 10/12 multi-code.
- Fidelity: none.
### P2 — drafted
- CHG: 10 × «прийнято частково» (01, 05, 07, 08, 10, 12 TT-5 [K5]; 02 TT-4; 03, 11 TT-6; 09 TT-7);
  2 × «не прийнято» (04: re-rating with kappa = P2.N1, P2-§5; 06: re-rating P2.N1, K4 and three topics in P2-§5
  and 01-context). Same split as R2 (10/2).
- NEW groups (all single): G-P2-01 blind second rater + teacher among raters {01} (refines P2.N1, not a duplicate);
  G-P2-02 age-appropriate prerequisite tasks for grades 8–9 {02}; G-P2-03 agreement (kappa) reported before
  discussion {03} (refines P2.N1); G-P2-04 teacher correspondence table task → Standard → programme/grade {04};
  G-P2-05 contexts assessed for interest/feasibility with teachers and pupils {05}; G-P2-06 accessibility as
  admission condition {06}.
- Risk codes: P2-K01…K07, 10/12 multi-code.
- Fidelity: F-P2-1 recurs (R3 RISK/CHG again cite «значення K5 попередні»); already decided at Gate A (D36 (2):
  disclose in 2.1/3.3, no packet fix) — no new candidate.
### P3 — drafted
- CHG: 8 × «прийнято частково» (01 TT-9+TT-4; 03 TT-10; 05 TT-9; 06 TT-10+TT-4; 07 TT-9; 08 TT-10+TT-9;
  09 TT-9+TT-4+TT-10; 10 TT-4); 4 × «не прийнято» (02, 12: remove/replace item → «Твердження не вилучають і не
  змінюють (процедура)», neutral; 04: already in P3-§1.2/§5, 01-context, needs data; 11: automated text tests exist,
  P3.N1, new code). R2 was 7/5.
- NEW groups: G-P3-01 alternative pupil versions (audio and/or simpler, by choice) {01,05,06} (judgement call, as
  R2 G-P3-03); G-P3-02 «level is approximate, not a school grade» note {02}; G-P3-03 one short sentence limit for
  all grades + teacher-enabled simpler version {03} (counter-proposal to P3.N2, not a duplicate); G-P3-04 no word
  «оцінка» in pupil texts {04}; G-P3-05 teacher plain summary first, full calc separately {07}; G-P3-06 teacher
  flags a wrong diagnosis for developers {08}; G-P3-07 pupil sees level + «що далі», rest behind «Детальніше» {09}.
- Risk codes: P3-K01…K06 (K07 not used), 11/12 multi-code.
- Fidelity: none (packet unchanged; R2 checks of explain.py l.221 and labels l.539–543 hold).
### P4 — drafted
- CHG: 11 × «прийнято частково» (01 TT-15+TT-13; 02 TT-14+TT-12; 03 TT-14+TT-11+TT-13; 04 TT-14; 05 TT-11+TT-12;
  06 TT-14+TT-11+TT-15; 07 TT-14+TT-11; 09 TT-14+TT-11+TT-12; 10 TT-14+TT-11+TT-12; 11 TT-14; 12 TT-11);
  1 × «не прийнято» (08: formative/no ranking P6-§1.6, 01-context; DPIA and third parties = school; staleness
  flag = new code). Same split as R2 (11/1).
- Checked: 5 tasks per concept for all 11 concepts (Project/content/curriculum.json); pool_short flag app.py
  l.800–801; the pupil texts never use the word «застряг» (rule R-3 for pupils: selector.PUPIL_RULES l.39 «Якщо
  невдалих спроб поспіль у темі стає {stuck_n}…»; E2 pupil text explain.py l.388–394 «Останні n спроб … були
  невдалими. Повтори тему …»; no «застряг» in templates) — used in the CHG-R3-P4-11 rationale; NEW-R3-P4-03's
  premise («ярлик «застряг», який бачить … учень») is a panelist's reading, not a packet misdescription (P4-§1.5,
  §4 describe the rule, not a label text) → not a fidelity candidate.
- NEW groups (all single): G-P4-01 supportive message on level drop {01}; G-P4-02 teacher sees successes after
  hint 3–4 {02}; G-P4-03 supportive wording of return to prerequisite {03}; G-P4-04 log marks recommended task +
  filter {04}; G-P4-05 lower threshold for removing «Опановано» (hysteresis) {05}; G-P4-06 abandoned task counted
  as failure {06}; G-P4-07 reserve tasks per concept {07}; G-P4-08 teacher per-pupil tries/stuck limits {08};
  G-P4-09 sensitivity results shown to teacher in plain words {09} (related to P4.N1, not a duplicate);
  G-P4-10 prerequisite re-check at topic start next year {10}; G-P4-11 teacher sees model assumptions + date of
  level {11}.
- Risk codes: P4-K01…K07, 12/12 multi-code. Unreachable threshold (RISK-03) coded under P4-K07 (no new code).
### P5 — drafted
- CHG: 6 × «прийнято частково» (02 TT-15; 06 TT-16; 07 TT-16+TT-15; 09 TT-16; 11 TT-15+TT-4; 12 TT-25);
  6 × «не прийнято» (01, 03, 05, 08, 10: label always visible P3-§1.7/P5-§1.8 + «твердження не вилучають і не
  змінюють (процедура)», switch = P5.N1, quota P5-§5, provider terms = school, P5-§1.2 decision; 04: quota P5-§5,
  P6-§1.9, guide/courses future). R2 was 5/7 (difference: P5-12 via TT-25).
- Checked: CHAT_RATE (6, 60) app.py l.46; REQUEST_TIMEOUT_MS 15 000 ai_tutor.py l.24; P5 status «примітку для
  учня до пояснення від ШІ – ще не реалізовано»; SYSTEM_PROMPT l.69–88.
- NEW groups: G-P5-01 teacher caps max hint level {01}; G-P5-02 per-pupil/class rate limit + circuit breaker {02};
  G-P5-03 AI label with a check action {03}; G-P5-04 guide explains ladder and guard {04}; G-P5-05 pupil sees what
  unlocks next hint {05}; G-P5-06 written DPA with provider {06}; G-P5-07 note «only link existence checked» by
  the evidence list {07}; G-P5-08 prompt forbids judgemental remarks {08}; G-P5-09 overview flags fast hint 4 /
  blocked replies {09}; G-P5-10 per-pupil softer hint conditions {10}; G-P5-11 per-pupil exception to the class
  switch-off {11,12} (related to P5.N1, not a duplicate).
- Risk codes: P5-K01…K08, 11/12 multi-code. Uncoded aspect: RISK-R3-P5-07 also names judgemental tutor remarks
  («це просто»); no P5 code covers it, but K05 fits the entry, so per A-25 no new code (Gate C question: add
  P5-K09?).
### P6 — drafted
- CHG: 11 × «прийнято частково» (01 TT-17; 02 TT-18+TT-4; 04 TT-17; 05 TT-17+TT-18+TT-19; 06 TT-17+TT-18;
  07 TT-17; 08 TT-20+TT-17; 09 TT-20+TT-17+TT-19; 10 TT-17+TT-18; 11 TT-19; 12 TT-17); 1 × «не прийнято»
  (03: limits in P6-§1.6, §5, P4-§5; training and comparison need a pilot). Methodology refinements worded
  «напрям подальших досліджень» (D36 (3)). Same split as R2 (11/1).
- NEW groups: G-P6-01 SEN adaptation section {01}; G-P6-02 teacher memo «faithful but approximate» {02};
  G-P6-03 overview flag for pupils with no submissions {03,07,13} (03 has 2 authors → candidate); G-P6-04
  predictions deleted after lesson {04}; G-P6-05 frontal AI stage in grade 7 {05}; G-P6-06 pilot records checking
  AI by running {06}; G-P6-07 ready question list for discussion stage {08}; G-P6-08 ready lesson materials
  (short scenario + cards; plans per topic/grade) {09,11} (judgement call: same risk control, «відтворюватимуть
  фрагментарно»); G-P6-09 prepared/anonymised examples for frontal discussion {10}; G-P6-10 rule-based level-1
  hint during own attempt {12}. Duplicates: none (G-P6-03 = R2 G-P6-08 idea; G-P6-10 modifies P6-§1.3 rule).
- Risk codes: P6-K01…K07, 10/12 multi-code.
- Fidelity: none (P6 is spec-only).
