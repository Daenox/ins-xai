# delphi-r3-qual — state

Status: **DONE** (2026-12-01) — phase 1 and phase 2 complete; pending the author's review at Gate A. Phase 2 ran on merged tooling (commit 61a50ce; qual.py sha256 257bd174…).

Agent: delphi-r3-qual (claude-opus-5-5, xhigh). Started 2026-12-01.

## Goal (as given)
Task 6 of `docs/plans/2026-12-01-delphi-r3.md`, **phase 1** (per-proposal records):
for k = 1…7 read worksheet `materials/delphi/analysis/R2-worksheets/P<k>.md` (once each),
set `group_id` `G-P<k>-<nn>` on every `NEW-R2-P<k>-*` row of
`materials/delphi/revisions/R2-new-item-assignments.csv` (note duplicates of existing R2 item IDs),
give every `CHG-R2-P<k>-*` row of `materials/delphi/revisions/R2-dispositions.csv` a disposition +
Ukrainian rationale (≤ 300 chars; `reviewed_by` empty), record fidelity candidates (packet anchor,
what is misdescribed, evidence in `Project/` or `docs/specs/`), run
`PYTHONUTF8=1 python scripts/delphi/qual.py check --round R2 --next R3 --stage records --proposal P<k>`.
Stop after phase 1 (no `qual.py groups` / `--finalize`). Log one AI-use line at the end.

R3 change policy: no [design]/[wording]/[editorial] changes possible. Allowed dispositions:
«поза межами пропозиції», «не прийнято», «прийнято частково» (thesis-only; rationale starts
«Текст роботи: розділ …»). «прийнято» only with CH-R2-0n [fidelity] (added by main session at Gate A).
For a fidelity-candidate CHG row: enter the disposition recommended if the fix is NOT accepted.

Write only: the two CSVs, this file, the AI-use log line. Never commit / git add.

## Steps
- [x] 0. Read plan Task 6, R3-D1/D4/D12/D17, Global Constraints; run-log A-15…A-27 + R3 change policy; A-08, A-10; protocol §10.2–10.5, §12; amendment-A1; R1 precedent files; qual.py help
- [x] P1 (check OK)
- [x] P2 (check OK)
- [x] P3 (check OK)
- [x] P4 (check OK)
- [x] P5 (check OK)
- [x] P6 (check OK)
- [x] P7 (check OK); full records check (all proposals) OK
- [x] AI-use log line (docs/logs/ai-use/delphi-r3-qual.jsonl, ts 2026-12-01T11:41:22Z)
- [x] Final: PHASE 1 DONE — waiting for Task 4 merge

## Method notes (for resumption)
- CSVs: LF, UTF-8, csv.writer(lineterminator=LF), header orders: dispositions
  chg_id,proposal,disposition,rationale,change_ids,reviewed_by; assignments new_id,proposal,group_id.
  84 CHG rows (12 per proposal), 71 NEW rows (P1 9, P2 4, P3 9, P4 12, P5 13, P6 11, P7 13).
- Helper: scratchpad upd.py (key -> {col: value} JSON) — recreate if lost.
- R1 precedent: 60 не прийнято / 24 прийнято частково; no «Текст роботи» rationales in R1 (all partial had CH IDs).
  R1 declines: G-P6-03 declined_duplicate «дублює P6.3…», G-P6-05 declined_out_of_scope (switch = P5 feature).
- qual.py check: rationale one line ≤ 300 chars; «прийнято частково» without change_ids must start «Текст роботи».
- Thesis sections: my_thesis/specs/sections.yaml. NOTE: there is no 3.4 — «3.4 discussion and limitations»
  was MERGED into 3.3 (sections.yaml l.97), so all thesis-only rationales cite «розділ 3.3».
- qual.py check --round R2 --next R3 --stage records works already (P1: OK) — no tool gap so far.
- Disposition principle used (consistent across P1–P7):
  «прийнято частково» (thesis-only) = a major request of the CHG points to a gap/limitation NOT already stated
  in the packet, which 3.3 can state (limitation / future work); the rest of the rationale says why the other
  requests are not adopted. «не прийнято» = already stated in the packet (risk named, rule exists), conflicts
  with a decision, or needs new code / school data with no new limitation to state. Pilot-with-teachers/pupils
  requests alone → «не прийнято» (already stated: P1-§5 b1, 01-context §3; R1 precedent).
- Thesis statements (TT) implied by «прийнято частково» rows (hand-off to the 3.3 writer, Task 16):
  TT-2 hardware/browser/network minimum and Python-env load time on school computers not measured/defined;
  TT-3 decisions are recomputed under the CURRENT configuration and content; earlier versions are not kept
       (xai-design §5.7 «Replay uses the current configuration», §13 T-3) — future: versioning;
  TT-4 no accessibility requirement (screen reader, keyboard, zoom; WCAG) and none tested — future work.
  TT-5 (2.1) K5 of line «Алгоритми і програми» and topics T-a…T-d verified against stored sources (VER,
       topic-criteria.md legend + §6/§7, relabelled 2026-12-01); PROV only for part of the other lines.
  TT-6 (2.1 + app:curriculum) grade placement of each chosen topic in each of the six model programmes.
  TT-7 (3.3) prerequisite tasks are the same for all grades (no grade attribute on tasks in
       Project/content/curriculum.json); age-appropriate contexts for grade 9 not provided; interest and
       feasibility not assessed with teachers/pupils.
  TT-9 (3.3) the pupil level text (E1) uses «оцінка» («Найбільше оцінку підвищило завдання…»,
       Project/explain.py l.221); the reminder «Оцінка — це припущення системи, а не оцінка вчителя» is only
       on the pupil E0 page (explain.py l.817); whether pupils read the level as a school grade is untested;
       wording change = future work / spec revision after the study.
  TT-10 (3.3) the teacher view starts with P(L)/θ and the full trace (explain.py l.240 ff.); no plain-language
       summary or collapsed view; not checked with teachers — future work.
  TT-11 (3.3, discussion of P4.2/P4.4, no consensus in R2): priors equal for all concepts/pupils; P(G) = 0,20
       does not reflect «success within 3 tries with checker feedback»; «Опановано» reached after 3 successes
       may be read as confirmed knowledge; fragility after one failure; levels presented as approximate.
  TT-12 (3.3) no forgetting: a level from grade 7 persists into grade 9 along the topic chain; date of last
       observation / prerequisite re-check at topic start = future work (new code).
  TT-13 (3.3) 5 tasks per concept (Project/content/curriculum.json): a few counted failures can make the
       threshold unreachable within the concept (e.g. S,F,F → k = 3 with 2 tasks left, computed with
       Project/student_model.py defaults; writer must re-check); teacher sees flag pool_short (app.py l.800),
       pupil text «Завдань у цій темі може не вистачити…»; extra practice tasks = future work (content).
  TT-14 (2.6) sensitivity grid of k(P(L0)) and the «Майже вдається» band to the priors on synthetic learners
       (my_thesis/generated/sim_tables_extra.tex, tab:sim-sensitivity; 144 of 192 admissible combinations,
       k 2–4; P(G) only 0,10–0,25 because of constraint G < 0,3); recommendations are not part of the grid.
  TT-15 (3.3) no individual accommodations: hint-ladder conditions, try limit and «застряг» threshold are the
       same for every pupil (SEN/IEP pupils) — future work (new code).
  TT-16 (3.3) the answer guard (and ladder) was not evaluated on a labelled set of model replies or on
       adversarial requests; replacement/blocking rate not monitored — future work (pilot).
  TT-17 (3.3) lesson plan: no time reserve for login and Python loading; stage durations are design values not
       timed in lessons; no short variant for first lessons/technical delays — refinement after the study.
  TT-18 (3.3) «own first version before AI» gives no described help to pupils who cannot start (teacher help /
       worked example; SEN: extra time, support phrases) — refinement after the study; overview flag for pupils
       with no attempts = new code.
  TT-19 (3.3) frontal discussion of one explanation may expose a specific pupil's error; anonymised or
       prepared explanations — refinement after the study (no code).
  TT-20 (3.1 + app:lessons) ready lesson scenarios for the chosen topics are in the thesis appendix
       (sections.yaml app:lessons); teacher guide/course = future work.
  NOTE for Gate A: TT-17…TT-19 are phrased «уточнення методики – після дослідження» (a spec revision after the
  study, A-08 / R3 policy rule 3). If the author does not want to revise lesson-methodology.md after R3, they
  remain plain 3.3 limitations — the rationales stay true either way.
  TT-21 (3.3 / 3.1) rules for the teacher's use of pupils' chats (help and safety only; not quoted to the class;
       not used for grading) are not defined — methodology refinement after the study; showing them in
       «Твої дані» and an access log = new code.
  TT-22 (3.3) no procedure for disclosures of personal difficulties (bullying, safety) in the chat — future
       work together with the school.
  TT-23 (2.5) mandatory deployment conditions for a school (HTTPS, login-attempt limiting, secrets outside
       the code [.env]; CHG-P7-07 also names backups — NOT in software-spec, author to confirm) — from
       software-spec l.47 (CH-R1-06); the system itself does not check HTTPS.
  TT-24 (3.3) PII masking (guards.redact_pii: e-mail, phone, exact known names) not evaluated on realistic
       pupil messages (declensions, transliteration, nicknames); miss rate unknown — future work.

## Progress per proposal
### P1 — DONE (check OK)
- CHG: 12 × «прийнято частково» (TT-2: 01,02,04,07,10,12; TT-3: 01,03,04,05,06,08; TT-4: 07,09,11; 11 also
  «перерахунок після зміни налаштувань учням не пояснюють» under TT-3).
- NEW groups: G-P1-01 accessibility requirement {01,05}; G-P1-02 config/content version in decision records
  {02,04}; G-P1-03 readability rules in content check {03}; G-P1-04 minimum hardware/browser/network tested in
  schools {06,08}; G-P1-05 tone of pupil feedback {07}; G-P1-06 methodological support (guide, admin
  instruction) {09}. Duplicates of existing items: none (G-P1-04 is related to P1.N1 caching, not a duplicate).
- Fidelity: none. Checked P1-§1.6 «14 правил» = 14 codes V-C-01…V-C-14 in Project/content.py. «Бажана функція»
  = priority «should» (01-context glossary), not «not implemented», so P7-§1.3 config code is not a misdescription.
### P2 — DONE (check OK)
- CHG: 10 × «прийнято частково» (01 TT-7; 02 TT-4; 04, 06, 08, 09, 10, 11 TT-5 [K5 — see F-P2-1]; 05, 12 TT-6);
  2 × «не прийнято» (03, 07: independent re-rating = P2.N1 / P2-§5; K4 check and «only three topics» already in
  P2-§5 and 01-context).
- If F-P2-1 is accepted at Gate A: rows 04, 06, 08, 09, 10, 11 could carry CH-R2-02 (main session decides the
  disposition; the K5 part becomes a packet adoption).
- NEW groups: G-P2-01 age-appropriate grade-9 prerequisite tasks {01}; G-P2-02 grade/programme placement of
  topics and tasks {02,03}; G-P2-03 accessibility as admission condition {04}. Duplicates: none (G-P2-02 related
  to P2.5, not a duplicate).
### P3 — DONE (check OK)
- CHG: 7 × «прийнято частково» (02 TT-9; 03 TT-9+TT-10; 04 TT-10; 06 TT-9; 08 TT-10; 11 TT-4; 12 TT-10);
  5 × «не прийнято» (01, 07, 09: requests to remove/replace an item → «Твердження не вилучають і не змінюють
  (процедура)», stated neutrally (sentinel key never named); 05: already in P3-§1.2/§5, needs data;
  10: automated text-limit tests already exist, P3.N1, new code).
- NEW groups: G-P3-01 teacher two-layer view (plain summary + calc on demand) {01,06}; G-P3-02 total visible
  pupil text ≤ 4 sentences {02} (related to P3.5/P3.N2, not a duplicate); G-P3-03 alternative pupil versions
  (simpler and/or audio) for reading difficulties {03,04,05} (judgement call: 05 names both features; one
  accommodation group); G-P3-04 «level is approximate, not a school grade» note {07}; G-P3-05 no word «оцінка»
  in pupil texts {08}; G-P3-06 teacher flags a wrong diagnosis {09}. Duplicates: none.
- Fidelity: none. Checked: the P3 illustrative E1 text matches explain.py l.221 («Найбільше оцінку
  підвищило…»); labels P3-§1.7 = explain.py l.539–543; P3-§1.6 quotes both the system wording «Помилка під час
  виконання» and the Standard's «помилки часу виконання», so CHG-12's naming point is not a misdescription.
### P4 — DONE (check OK)
- CHG: 10 × «прийнято частково» (01 TT-14+TT-12; 02 TT-13; 03 TT-14+TT-11; 04 TT-14+TT-11; 05 TT-11;
  06 TT-14+TT-12; 07 TT-14+TT-11+TT-12; 08 TT-14; 11 TT-14+TT-12; 12 TT-14); 2 × «не прийнято» (09: formative
  use/no ranking already P6-§1.6, 01-context; DPIA = school; 10: needs data / new code, risk in P4-§5).
- No [wording] for P4.2/P4.4 (R3 policy; comments are design/validation concerns) → TT-11 in 3.3.
- NEW groups: G-P4-01 supportive text on level drop {01}; G-P4-02 teacher per-pupil tries/stuck limits {02,05};
  G-P4-03 «Опановано» = system estimate note {03}; G-P4-04 levels/stuck flags kept out of school reports and
  third parties {04} (related to P6.5, not a duplicate); G-P4-05 teacher sees successes after hint 3–4 {06};
  G-P4-06 date of last counted task per concept for teacher {07,09}; G-P4-07 prerequisite re-check at topic
  start in next grade {08}; G-P4-08 celebrate solve after counted failure {10}; G-P4-09 abandoned task counted
  as failure {11}; G-P4-10 extra practice tasks when threshold unreachable {12}. Duplicates: none.
- Fidelity: none. Checked BKT constraints P4-§1.2 = student_model.py l.25–40 (C-1…C-4); tie-break; pool_short
  flag implemented (app.py l.800) though the packet does not list it in P6-§1.8 (omission, not a
  misdescription; P6.7 closed) — not a candidate.
- Revised after P5 for TT-15 consistency: CHG-R2-P4-02 rationale (adds equal limits), CHG-R2-P4-10
  «не прийнято» → «прийнято частково» (TT-15). P4 now: 11 partial, 1 not adopted (09). Check OK.
### P5 — DONE (check OK)
- CHG: 5 × «прийнято частково» (05 TT-15; 06 TT-16; 09 TT-16+TT-15; 10 TT-16; 11 TT-15+TT-4);
  7 × «не прийнято» (01, 02, 03, 04, 07, 08, 12: label is always visible and independent of the self-rating
  (P3-§1.7, P5-§1.8) + «твердження не вилучають і не змінюють (процедура)», stated neutrally; switch = P5.N1
  (none exists, P6-§1.3); class quota unknown already in P5-§5; per-user chat rate limit (CHAT_RATE 6/60 s,
  app.py l.46) and request timeout (ai_tutor.py l.24, 15 s) already exist; provider terms = school (01-context);
  shorter packet conflicts with P5-§1.2; new UI/prompt = new code).
- NEW groups: G-P5-01 prompt forbids judgemental remarks {01}; G-P5-02 teacher caps max hint level {02};
  G-P5-03 teacher sees count of replaced replies (+ pilot tracking) {03}; G-P5-04 written DPA with provider {04};
  G-P5-05 per-pupil hint-unlock conditions (IEP) {05,08,10}; G-P5-06 class-of-30 quota check {06};
  G-P5-07 neutral «коротко й простими словами» setting {07}; G-P5-08 per-pupil/class rate limit + circuit
  breaker {09}; G-P5-09 hint-assisted solves weighted less in the student model {11} (a P4 feature named under
  P5 — possible declined_out_of_scope only if it were a candidate; it is single); G-P5-10 pupil sees what
  unlocks next hint level {12}; G-P5-11 service labels with a concrete check action {13}. Duplicates: none
  (G-P5-02 related to P5.N1; G-P5-08 partly implemented: per-user CHAT_RATE).
- Fidelity: none. Checked P5-§1.9 vs ai_tutor.rule_reply l.314–360 and fallback reasons (incl. internal_error);
  P5-§1.2 history: the model gets ≤ 6 exchanges with rule-based replies filtered out (ai_tutor._sent_history
  l.205–215) — the packet's «останні 6 обмінів» is a harmless simplification (P5.1 closed), not a candidate;
  P5 status «примітку … до пояснення від ШІ – ще не реалізовано» matches code (note only on /about-ai,
  explain.py l.722, xai-design §7.8).
### P6 — DONE (check OK)
- CHG: 11 × «прийнято частково» (01 TT-17+TT-18; 02 TT-17+TT-18+TT-19; 03 TT-17; 04 TT-18+TT-4; 05 TT-18+TT-17;
  06 TT-17; 07 TT-20+TT-17; 08 TT-17; 09 TT-20+TT-17+TT-19; 11 TT-19; 12 TT-17); 1 × «не прийнято» (10: limits
  of levels/flags already in P6-§1.6, P6-§5, P4-§5; teacher training and comparison need a pilot).
  Switch requests everywhere → «Вимикач оцінює P5.N1» (no switch: P6-§1.3; verified no route in app.py).
- NEW groups: G-P6-01 short 3-stage scenario for first lessons {01}; G-P6-02 accessible formats of paper
  fallback {02}; G-P6-03 help before the first version (teacher/worked example or rule-based hints) {03,08}
  (judgement call: same risk control, different means); G-P6-04 written predictions not stored/destroyed {04};
  G-P6-05 3–5 min reserve {05}; G-P6-06 anonymised/prepared explanations for frontal discussion {06};
  G-P6-07 pilot measures checking AI by running and decision change {07}; G-P6-08 overview flag for pupils with
  no attempts {09,10}; G-P6-09 timing in pilot + teacher may shorten stage 2 or 4 {11} (kept apart from
  G-P6-05: different feature). Duplicates: none (G-P6-03 modifies the rule of P6.2; G-P6-06 relates to P6.1).
- Fidelity: none (P6 is spec-only; «вимикача немає» verified: no such route in Project/app.py).
- Correction made during P6: CHG-R2-P2-10 rationale said class transfer is a new function — wrong: route
  /teacher/students/<id>/class (app.py l.918) moves a pupil between classes and attempts are keyed by user_id
  (db.py l.93); rationale fixed, P2 check OK.
### P7 — DONE (check OK)
- CHG: 7 × «прийнято частково» (01 TT-21+TT-24; 06 TT-23; 07 TT-23; 08 TT-21; 09 TT-24; 10 TT-21+TT-22;
  12 TT-4); 5 × «не прийнято» (02, 03, 04, 05, 11: retention/deletion/legal/terms already in P7-§1.7, §1.8,
  §5; changing teacher access would change P7-§1.4; name/class not sent (P7-§1.1, tested) + «твердження не
  змінюють (процедура)»; school-wide AI off already possible: without key/models only the rules tutor
  answers (P5-§1.9); pupil who left: data deleted with the account (ON DELETE CASCADE, db.py l.84 ff.)).
- NEW groups: G-P7-01 admin switch for whole school {01} (partly exists via configuration); G-P7-02 retention
  period and deletion of pupil data {02,03,05,12,13} (judgement call: one storage-limitation group; 12/13 are
  chat-specific variants); G-P7-03 supportive reply + teacher flag on personal difficulties {04}; G-P7-04
  «Твої дані» explains teacher's purposes for reading chats {06}; G-P7-05 teacher's chat views logged, visible
  to pupil {07}; G-P7-06 teacher-assistant role {08}; G-P7-07 pupil/legal representative access + contest {09};
  G-P7-08 easy-read + audio AI notice {10} (related to P7.2, not a duplicate); G-P7-09 deployment instruction
  with HTTPS and password protection {11}. Duplicates: none.
- Fidelity: none. Checked «Учитель теж бачить цю підказку» (explain.py l.393); no separate deletion route
  (only /admin/users/<id>/delete with cascade) = status «ще не реалізовано»; P7-§1.3 config code implemented
  (app.config_hash, about_ai.html l.36; «бажана функція» = priority) — P7-§1.3 is also a sentinel's passage,
  so it could never change anyway.

## Totals after phase 1 (84 CHG, 71 NEW)
- Dispositions overall: «прийнято частково» 63, «не прийнято» 21, «поза межами пропозиції» 0, «прийнято» 0.
  P1 12/0; P2 10/2; P3 7/5; P4 11/1; P5 5/7; P6 11/1; P7 7/5 (partial / not adopted). change_ids and
  reviewed_by empty everywhere. Longest rationale 280 chars.
- NEW groups: 54 (P1 6, P2 3, P3 6, P4 10, P5 11, P6 9, P7 9); 12 multi-member groups (G-P1-01, G-P1-02,
  G-P1-04, G-P2-02, G-P3-01, G-P3-03, G-P4-02, G-P4-06, G-P5-05, G-P6-03, G-P6-08, G-P7-02). Duplicates of
  existing items: none found. Candidate status (≥ 2 distinct panelists) is computed by `qual.py groups`
  (phase 2); no decline is foreseen (no group duplicates an item; G-P5-09 is a P4 feature but single).

## Fidelity candidates
### F-P2-1 — P2-§1.8 (last sentence) and P2-§5 bullet 3: «Значення K5 попередні…»
- Packet text (R2): P2-§1.8 «Значення K5 попередні: їх ще має підтвердити перевірка літератури.»; P2-§5 b3
  «Значення K5 попередні, а K4 ґрунтується на шести текстах модельних програм 2023 року з дзеркальних сайтів.»
- What is misdescribed: the evidence status of K5. Spec `docs/specs/topic-criteria.md` (legend «VER», l.22–23;
  K5 status l.126; §6 L5 rationale l.240; §7 T-d l.317; summary l.351): K5 of the programming line L5 and of
  topics T-a…T-d (the chosen chain) are VER (re-checked 2026-12-01 against stored, verified sources), and the
  web line K5 = 1 is verified; PROV remains only for L1–L4, L6–L10, L12, T-e, T-f. The relabelling is commit
  c896e4d (2026-12-01 00:47Z), i.e. BEFORE the R2 freeze (2f9e5cf, 07:17Z) — the R2 packet (pinned) did not
  carry it. K4 sentence is accurate (curriculum-survey l.8, topic-criteria l.352).
- Panel impact: 6 of 12 CHG (04, 06, 08, 09, 10, 11) ask to «підтвердити K5»; most RISK entries cite «значення
  K5 попередні».
- Items: P2-§1.8 is cited by P2.5 (closed after R2, not in R3); P2-§5 by no item; no R3 item (P2.6 → P2-§1.9,
  P2.N1 → P2-§1.3) cites either passage. P2-§1.9 («K5 = 1» for web) is accurate.
- Materiality: it misstates the status of evidence behind a design decision, not the software's behaviour; the
  choice is robust without K5 (P2-§1.4 variant «без K5»; topic-criteria §6.3). A fix in P2-§1.8 would touch the
  passage of closed P2.5 (would need a version that R3 never rates).
- Recommendation: do NOT fix in the R3 packet (no R3 item cites the passages; low materiality for R3; avoids a
  version of a closed item); disclose in the thesis instead: 2.1 states K5 VER for the chosen line/topics (TT-5),
  and 3.3 notes that the R1/R2 packet described K5 as preliminary for all lines. Dispositions drafted on that
  basis (rows 04, 06, 08, 09, 10, 11 «прийнято частково», «Текст роботи: розділ 2.1 …»). If the author prefers
  the fix: CH-R2-02 [fidelity], affected «docs/specs/topic-criteria.md#5; P2-§1.8; P2-§5» (anchor format to be
  checked by the main session), and decide what happens to P2.5.

## Open questions for Gate A
1. Generosity of «прийнято частково» (63/84 vs R1 24/84 with CH IDs): rule used = a request in the CHG maps to
   a thesis statement TT-n not already in the packet. Stricter alternative: only when the CHG's MAIN request
   maps to a TT; borderline rows then → «не прийнято» (e.g. CHG-R2-P4-08 [sensitivity is secondary],
   P6-03, P6-08, P1-12, P2-05/12 [table already planned in app:curriculum]). Every partial row creates a
   writer obligation (TT-2…TT-24 above) — hand-off to 3.3 / 2.1 / 2.5 / 2.6 / 3.1 writers (plan Task 16).
2. F-P2-1 (K5 status): recommendation = no packet fix, disclose in 2.1/3.3. If the author wants the fix:
   CH-R2-02 [fidelity] on P2-§1.8 (+ P2-§5), which touches closed P2.5 (version question); rows P2-04, 06, 08,
   09, 10, 11 would then carry CH-R2-02.
3. TT-17…TT-19, TT-21 are worded «уточнення методики – після дослідження» = a post-study revision of
   lesson-methodology.md (A-08 «spec revision after the study»). Author: adopt as post-study refinements
   (disclosed in 3.3) or keep as limitations only.
4. No section 3.4 exists (merged into 3.3, sections.yaml l.97): all thesis-only rationales cite 3.3 (or 2.1,
   2.5, 2.6, 3.1 + appendices where the content lives).
5. Grouping judgement calls: G-P3-03 {03,04,05}, G-P6-03 {03,08}, G-P7-02 {02,03,05,12,13}; G-P6-05 and
   G-P6-09 kept apart.
6. Requests to remove/replace items (incl. any sentinel) are answered neutrally («Твердження не вилучають і
   не змінюють (процедура)»; labels always visible; name/class not sent) — no sentinel named anywhere.
7. TT-13 example (S,F,F → k = 3 with 2 tasks left) was computed by this agent from Project/student_model.py
   defaults; writers must recompute before quoting numbers.
8. CHG-R2-P7-07 rationale lists «резервні копії» as a deployment condition, which software-spec does not
   state — confirm or drop.
9. (phase 2) No declines drafted; the author may decline G-P6-08 as out of scope of P6 by the R1 precedent
   (label-only effect: all 12 candidates are not_fielded).

## qual.py check results
- `PYTHONUTF8=1 python scripts/delphi/qual.py check --round R2 --next R3 --stage records --proposal P<k>`:
  P1 OK, P2 OK (re-run after the P2-10 fix: OK), P3 OK, P4 OK (re-run after TT-15 revision: OK), P5 OK, P6 OK,
  P7 OK; without --proposal: OK. No tool gap hit. NOTE: qual.py in the working tree was being modified by the
  tooling agent (plan Task 1) during this run; the checks ran against that in-progress version — rerun after
  the Task 4 merge.

## Phase 2 — DONE (2026-12-01)
- `qual.py groups --round R2` → 54 groups {candidate 12, not_candidate_single 42}. Candidates (distinct
  panelists): G-P1-01 (2), G-P1-02 (2), G-P1-04 (2), G-P2-02 (2), G-P3-01 (2), G-P3-03 (2: three entries from
  two panelists), G-P4-02 (2), G-P4-06 (2), G-P5-05 (3), G-P6-03 (2), G-P6-08 (2), G-P7-02 (5).
- Declines: NONE. Each candidate re-checked against R2/items-R2.json: none duplicates an item (related only:
  G-P1-04~P1.N1, G-P2-02~P2.5, G-P3-01~P3.3, G-P6-03~P6.2), all within their proposal's scope.
  Borderline (left to the author): G-P6-08 (a new class-overview flag = a software feature; the R1 precedent
  declined the P6 switch group G-P6-05 as out of scope of P6), kept because it refines the teacher's use of
  the overview in P6-§1.8. Declining would change only the label (nothing is fielded either way).
- `qual.py groups --round R2 --finalize` → {not_fielded 12, not_candidate_single 42}; reason of not_fielded
  rows «у раунді 3 нових тверджень немає (§10.5; A-10)»; no resulting_item_id. Re-run: idempotent.
  `R2-new-item-groups.csv` sha256 53a7338c…51d1fe (untracked, LF).
- `check --round R2 --next R3 --stage records`: OK; per proposal P1–P7: all OK. `--stage changes` (read-only,
  informational): OK. No change rows, R2-to-R3-items.json or reviewed_by written (main session / Gate A).
- AI-use line 2 logged (kind delphi-qualitative, outputs R2-new-item-groups.csv).

## Phase 2 instructions (as planned; kept for reference)
1. `PYTHONUTF8=1 python scripts/delphi/qual.py groups --round R2`; read the candidates.
2. Declines (candidates only; `declined_duplicate` «дублює P<k>.<n>» or `declined_out_of_scope` + reason) —
   none foreseen; re-check each candidate against items-R2.json.
3. `qual.py groups --round R2 --finalize` → expect only not_fielded / not_candidate_single / declined_*.
4. `qual.py check --round R2 --next R3 --stage records` → OK.
5. AI-use line(s) for phase 2; update this file; report.
