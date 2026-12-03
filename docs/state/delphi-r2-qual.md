# State: delphi-r2-qual (subagent) — Delphi R1 qualitative records (plan Tasks 5, 6, 7)

Status: DONE (2026-12-01) — records, groups, change set (CH-R1-01..07) and item edits (P5.7v2, P6.3v2, 8 N)
written; `qual.py check` records OK, changes OK. Gate A approved (D29); F-1 entered as CH-R1-07 [fidelity].
reviewed_by left empty (main session runs mark-reviewed).

## Goal (as given)
Prepare the qualitative records of round R1 for the author's review (Gate A): plan
`docs/plans/2026-11-30-delphi-r2.md` Task 5 (D3 new-item groups, D4 dispositions), Task 6 (D5 declines,
D6 cap via `qual.py groups --finalize`), Task 7 (D7 R1-to-R2.csv, D8 versions, D9 R1-to-R2-items.json +
changes.md drafts). Binding: run-log entry «2026-11-30T19:20Z — R1→R2 pre-specification» (minimal-change
policy, lots A-09, reporting A-11), protocol §10.2–10.5, amendment A1.

Write only: revisions/R1-new-item-assignments.csv, revisions/R1-dispositions.csv (reviewed_by empty),
groups CSV via qual.py, revisions/R1-to-R2.csv, revisions/R1-to-R2-items.json, changes.md drafts (here).
No commits, no git add, no batch, no edits to packet-src/specs/tools. Never open raw responses, full pool,
transcripts, *private* files. Worksheets read one at a time, once each.

Guardrails: ≤3 vN; ≤8 included N (≤2/proposal); no change to Project/explain.py or templates; proposal
files ≤1000 words; no new glossary terms; change_note ≤80 words, no rating reason; item texts ≤30 words.

## Progress
- [x] Read plan, run-log, protocol §10.2–10.5, A1, qual.py --help
- [x] P1 … P7 (D3 + D4 + candidates + check records) — all OK
- [x] Task 6 groups / declines / finalize / check records (all) — OK
- [x] Task 7 R1-to-R2.csv (CH-R1-01..06), items JSON (1 vN + 8 N), changes.md drafts, check changes — OK
- [x] AI-use log lines: Task 5, Task 6, Task 7 (docs/logs/ai-use/delphi-r2-qual.jsonl)
- Scratchpad simulation (not in repo): R2 packet with all edits + changes.md draft + bank from
  build_next_bank → lint 0 errors (total 6 647 words), diff mapped 6 / unmapped 0, changes.md OK, stimulus
  rule: only P6.3 needs a version (versioned); N2: P1 0,795; P3 0,671; P6 0,720; P7 0,705.

## Pre-identified fidelity candidates (from docs/state/delphi-r2.md, main session, before open answers)
- F-1 P5-§1.9: rule-based reply always appends E3 «що далі» line (id `level`) when packet has level data;
  general advice only when neither diagnosis nor hint (Project/ai_tutor.py rule_reply l.314–340). Spec xai-design §7.10.
- F-2 P5-§1.9 fallback list lacks internal-error case (editorial; only if F-1 changes the same bullet).

## Per-proposal notes
Helpers (scratchpad, recreate if lost): upd.py (CSV row updater, key→cols JSON), n2.py (N2 ratio via
lint_packet). Baseline R1 N2 (pros/cons words): P1 61/88=0,693; P2 68/75=0,907; P3 51/70=0,729;
P4 48/70=0,686; P5 60/74=0,811; P6 54/70=0,771; P7 55/78=0,705. Words: P1 634, P2 757, P3 691, P4 770,
P5 865, P6 791, P7 775. => adding risk words to P1/P4/P7 breaks N2 quickly (P1 can take ≤ +4 cons words).
Note: each CHG within a proposal comes from a distinct panelist (one «що змінити» per panelist/proposal).
Before choosing a passage to change, verify in the bank that no item outside the worksheets cites it
(do not record which); the freeze check enforces it.

### P1 — DONE (records check OK)
- D3 groups: G-P1-01 appeal {01}; G-P1-02 accessibility {02,15}; G-P1-03 min hardware {03,06};
  G-P1-04 data controller/processors {04}; G-P1-05 teacher methodological support {05};
  G-P1-06 Python env loading/caching {07,14}; G-P1-07 user evaluation of explanations {08,10};
  G-P1-08 content readability check {09}; G-P1-09 no loss of code on outage {11};
  G-P1-10 log of shown explanations + config code {12} (conflicts with P1.3 / RQ-05);
  G-P1-11 flag suspicious run results {13}. No duplicates of existing items.
- D4: «прийнято частково» 02, 04, 10, 12 (via candidate C-P1-a); «не прийнято» the rest (future work /
  new code / already in P1-§5 or P6-§1.6).

### P2 — DONE (records check OK)
- D3: G-P2-01 per-task outcome/grade mapping per model programme {01}; G-P2-02 independent second rater(s)
  for K1–K7 {02,03,04}; G-P2-03 sources/dates of editions for K4/K5 {05}; G-P2-04 accessibility as admission
  condition {06}; G-P2-05 age-appropriate contexts for grade-9 prerequisite tasks {07}. No duplicates.
- D4: all 12 «не прийнято» (independent re-rating / K5 confirmation = future work, risk already in P2-§5;
  one-language and programming-only limits already in P2-§5, P2-§1.1, P2-§1.8). No candidate change.

### P3 — DONE (records check OK)
- D3: G-P3-01 verification action next to AI label {01}; G-P3-02 right to request decision record {02};
  G-P3-03 grade-7 sentence limit 15 words {03,14}; G-P3-04 terms as in State Standard {04};
  G-P3-05 «Що це означає?» for error class {05}; G-P3-06 teacher flags wrong diagnosis {06};
  G-P3-07 «level is approximate» phrase {07}; G-P3-08 screen-reader text equivalents {08};
  G-P3-09 comprehension check of pupil texts with pupils {09,11,16}; G-P3-10 automated template tests {10}
  (already implemented: xai-design §9.2 test_student_texts_respect_limits); G-P3-11 avoid «оцінка» {12};
  G-P3-12 «простіше/детальніше» switch {13}; G-P3-13 teacher plain summary first {15}.
  G-P3-03 is a variant of P3.5's limit (not a duplicate: different rule) — flag for author.
- D4: all 12 «не прийнято»: pupil-text/template changes forbidden by policy rule 2 (explain.py/templates);
  user testing = future work; parameters/decimals already excluded (P3-§1.4); removal of an R1 item is not
  a revision (all R1 items carried, §10.5) – stated neutrally. No candidate change (P3 N2 0,729: cons can
  grow ≤ 6 words). Pupil-testing absence: check whether P7-§1.8 already discloses it.

### P4 — DONE (records check OK)
- D3: G-P4-01 celebrate solve after counted failure {01}; G-P4-02 sensitivity analysis of parameters
  (+fit after data) {02,16}; G-P4-03 date of last counted task for teacher {03}; G-P4-04 DPIA {04};
  G-P4-05 teacher sees tasks solved after hint 3–4 {05}; G-P4-06 teacher confirms/cancels mastery {06};
  G-P4-07 syntax-error runs not counted {07}; G-P4-08 supportive message after level drop {08};
  G-P4-09 forgetting/decay {09}; G-P4-10 prerequisite re-check at start of topic from previous grade {10,17};
  G-P4-11 pilot: levels vs independent test {11}; G-P4-12 prerequisite return framed as support {12};
  G-P4-13 extra practice tasks {13}; G-P4-14 code normalisation before «different try» {14};
  G-P4-15 abandoned task counted as failure {15}. No duplicates.
- D4: all 12 «не прийнято» (template changes forbidden; new code; pilot data = future work; already in
  P4-§1.1/§1.2/§5, P6-§1.6, P7-§1.3).
- Rule (a) for P4.2 / P4.4 (no consensus): comments point to design/validation concerns (no recalibration
  plan, same parameters for all, guess vs three-tries rule; 0,95 reached after 3 successes, fragility,
  «Опановано» read as confirmed knowledge) – not to an ambiguity of the item wording; rewording cannot fix
  them without a design change (new values have no basis without data, P4-§3). => no [wording] row
  proposed. Gate A judgement call. N2 for P4 0,686: no room for a risk bullet.
- Gate A note: WP9 simulation has a sensitivity grid over A-BKT ranges (software-spec l.1088,
  my_thesis/generated/sim_tables_extra.tex); author may prefer A-08 «прийнято частково» («Текст роботи:
  розділ …») for CHG-R1-P4-03/-06 if the thesis reports it.

### P5 — DONE (records check OK)
- D3: G-P5-01 prompt forbids judgemental remarks {01}; G-P5-02 circuit breaker after failures {02};
  G-P5-03 per-pupil request limit {03} (per-minute limit exists: S-20 CHAT_RATE 6/60 s, not in packet);
  G-P5-04 teacher switch to disable AI tutor for class/lesson {04,05,12,17}; G-P5-05 teacher flag for
  hint-4/blocked {06}; G-P5-06 teacher caps max hint level {07}; G-P5-07 go-to-line link {08};
  G-P5-08 rule tutor offers topic list {09}; G-P5-09 pupil sees what unlocks next hint level {10,14};
  G-P5-10 teacher softens unlock for individual pupil {11}; G-P5-11 hint-assisted solve not counted {13};
  G-P5-12 DPA with provider {15}; G-P5-13 «коротко й простими словами» setting {16};
  G-P5-14 whole-class load test {18}. No duplicates.
- D4: all 12 «не прийнято» (label already always visible – P3-§1.7/P5-§1.8; R1 items carried unchanged;
  switch/limits/flags = new code; class quota test = future work, risk in P5-§5).
- F-1 CONFIRMED (Project/ai_tutor.py rule_reply l.314–353: E3 line appended whenever packet has `level`;
  generic line only when neither diagnosis nor hint; xai-design §7.10 as-built 2026-12-01 already says so).
  P5-§1.9 is cited by P5.7 → material change forces P5.7 -> P5.7v2. BLOCKED BY TOOL: F-1 has no panel
  trigger → must be [implementation] (protocol §10.2 step 4), but qual.py `_check_changes` forbids item
  mappings on [implementation] rows («зміна [implementation] не створює нову версію»), while the edits↔CSV
  check requires every vN mapped in some row and [design]/[wording] rows require triggers. No honest
  trigger exists (no panel entry about the «що далі» composition). => F-1 NOT entered in R1-to-R2.csv;
  draft kept below for the main session; reported as a tool issue. F-2 (internal_error) follows F-1.

### P6 — DONE (records check OK)
- D3: G-P6-01 help for pupils without first version {01}; G-P6-02 IEP adaptation {02};
  G-P6-03 prediction by choice/oral {03,04,16,17} → D5 declined_duplicate «дублює P6.3» (absorbed by
  P6.3v2); G-P6-04 bank of ready explanations {05}; G-P6-05 teacher switch for AI tutor {06,07,08,12,13}
  → D5 declined_out_of_scope (a software feature; P6 rates how lessons use features, lesson-methodology §6
  l.288; the same feature is the P5 candidate G-P5-04); G-P6-06 anonymised explanation for frontal
  discussion {09}; G-P6-07 «немає спроб» flag {10}; G-P6-08 teacher training {11}; G-P6-09 paper fallback
  without electricity {14}; G-P6-10 minimal scenario for beginners {15}; G-P6-11 chat opens after first run
  {18}; G-P6-12 written notice to parents {19}; G-P6-13 3–5 min reserve {20}.
- D4: «прийнято частково» 01, 02, 03, 08, 09, 11, 12 (via C-P6-a / C-P6-b); «не прийнято» 04, 05, 06, 07, 10.
- Considered, not proposed (vN cap, minimal change): help before the first version in P6-§1.3 (→ P6.2v2;
  triggers CHG-01, CHG-09, RISK-02, RISK-03); anonymised examples in P6-§1.2 (→ P6.1v2). Gate A call.

### P7 — DONE (records check OK)
- D3: G-P7-01 assistant-teacher role {01}; G-P7-02 survey on notice comprehension {02}; G-P7-03 supportive
  reply on personal difficulties {03}; G-P7-04 log of teacher access to chat/records {04,06}; G-P7-05 light
  about-ai page for phones {05}; G-P7-06 easy-read + audio {07}; G-P7-07 separate notice to parents
  {08,12,13}; G-P7-08 written retention period + deletion {09,15}; G-P7-09 assign task to whole class {10};
  G-P7-10 rules of teacher's use of chat {11}; G-P7-11 admin switch for whole school {14};
  G-P7-12 HTTPS + login limit as deployment condition {16}. No duplicates.
- D4: «прийнято частково» 01, 03, 06, 09 (via C-P7-b); «не прийнято» 02, 04, 05, 07, 08, 10, 11, 12.
- Retention (xai-design §16 Q4 refers it to P7): NOT changed in the packet (needs a justified period / legal
  decision, P7-§3); the NEW group G-P7-08 may carry it to R2 as a new item. Gate A call.

### P3 revisited — C-P3-a adopted; CHG-01, 02, 04, 06, 07, 08, 10, 11, 12 → «прийнято частково» (records OK).

### N2 finding (important)
The marker « [змінено після раунду 1]» counts as 4 words in lint N2 (lint_packet.count_words; only anchors
and fences are stripped). Simulated in scratchpad/sim: P3 bullet + marker must stay ≤ 76 cons words.

### Task 6 — DONE (records check OK)
- `qual.py groups`: 83 groups, 16 candidates, 67 single. D5 declines: G-P6-03 declined_duplicate (P6.3 →
  P6.3v2), G-P6-05 declined_out_of_scope (switch = P5 feature). `--finalize` → included 8:
  P1.N1 = G-P1-06 (Python env loading/caching), P1.N2 = G-P1-07 (user evaluation of explanations),
  P2.N1 = G-P2-02 (independent raters), P3.N1 = G-P3-09 (pupil comprehension check), P3.N2 = G-P3-03
  (grade-7 15-word sentences), P4.N1 = G-P4-02 (sensitivity analysis), P5.N1 = G-P5-04 (teacher switch),
  P7.N1 = G-P7-07 (separate notice to parents). not_selected_cap: G-P1-02, G-P1-03 (per-proposal cap),
  G-P4-10, G-P5-09, G-P7-04, G-P7-08 (round cap 8).
- Wording caution: P1.N2 and P3.N1 overlap (both test explanations with users) → word P1.N2 at requirement
  level (indicators: comprehension, trust, effect on actions) and P3.N1 as a pre-use retelling check.

## Candidate changes
- C-P1-a [design-clarification, fidelity] P1-§4 advantage bullet 2 «Рішення та їхні пояснення
  відтворюються з журналу спроб у будь-який момент.» overclaims: replay uses the current configuration
  (xai-design §13 T-3; §5.7 replay F3). Change to «…відтворюються з журналу спроб за тих самих налаштувань
  системи.» (§4 is cited by no item → no vN; N2 rises, OK). Spec: xai-design §5.7 add «replay uses the
  current decision configuration; after a change a replayed record may differ from the one shown (T-3)».
  Triggers: CHG-R1-P1-02, -04, -10, -12; RISK-R1-P1-01, -08. affected: docs/specs/xai-design.md#5.7; P1-§4.
  (A §5 risk bullet would break N2: P1 cons can grow by ≤ 4 words.)
- C-P6-a [wording] P6.3 -> P6.3v2 (rule a: P6.3 status none; comments of many panelists on the written form
  in grade 7 / every time / writing barrier). P6-§1.4 new text: «Перед відкриттям пояснення учень фіксує
  власний прогноз вердикту перевірки або типу помилки й після перевірки порівнює його з результатом. Це прийом
  «передбачити вердикт перевірки» з P6-§1.2, тож прогноз роблять на уроках, де обрано цей прийом, а не перед
  кожним поясненням. У 7 класі прогноз роблять усно або вибором із 2–3 варіантів, у 8–9 класах – письмово;
  учень, якому важко писати, може в будь-якому класі обрати усну форму або вибір варіанта.» P6-§5 bullet 3 →
  «Письмовий прогноз у 8–9 класах забирає час, а прогноз вибором із варіантів може перетворитися на
  вгадування.» (N2 54/76 = 0,71 OK). Item P6.3v2: «Перед відкриттям пояснення учень фіксує власний прогноз
  вердикту перевірки або типу помилки; у 7 класі – усно або вибором із варіантів.» Spec: lesson-methodology
  §3.3 ПР-1, §6 M-4, §1.7 (grade-7 row). Triggers: C-R1-P6.3-01..05, -07..-12; CHG-R1-P6-01, -02, -08, -09,
  -11, -12.
- C-P6-b [design, clarification (c)] P6-§1.9 «якщо немає мережі, урок проводять на папері» → «якщо немає
  мережі або електроенергії, …» (§1.9 cited by no item → no vN). Spec lesson-methodology §4.1–§4.3
  «Без мережі (b)» → «Без мережі або електроенергії (b)»; §1.9 A-M-1. Triggers: CHG-R1-P6-03, RISK-R1-P6-08.
  P6-§5 bullet 3 final (shorter, N2 margin): «Письмовий прогноз забирає час, а вибір із варіантів може
  звестися до вгадування.» (+marker).
- C-P3-a [design, honest status (c)] P3-§5 bullet 2 → «Спрощений текст для учня, не перевірений з учнями,
  пропускає частину інформації, і учень може зробити неточний висновок.» (+marker; cons 76 → 0,671 ≥ 0,67).
  Spec: xai-design §9.2 (A-TXT-1 is an untested assumption, §14). Triggers: CHG-R1-P3-01, -02, -04, -06,
  -07, -08, -10, -11, -12; RISK-R1-P3-02, -05, -11. (P7-§5 already says this for the notice/E0 texts only.)
- C-P7-b [design, 1(b)] P7-§1.7 «…прототип не має: це питання розгортання.» → «…прототип не має: їх
  забезпечують засоби розгортання, і без них систему в школі не використовують.» (§1.7 cited by no item).
  Spec: software-spec SDD-0.2 last row (deployment condition). Triggers: CHG-R1-P7-01, -03, -06, -09;
  RISK-R1-P7-03, -04.

## Open questions for the author (Gate A)
(filled as work proceeds)

## Next steps
Read protocol/A1 sections and qual.py help; then P1 worksheet.

## Task 7 — change set (written to materials/delphi/revisions/R1-to-R2.csv; commit column empty except CH-R1-01)
- CH-R1-01 [implementation] 00-instructions.md (R2 section, §10.3; Task 9 text), commit inputs-freeze.
- CH-R1-02 [design] P1-§4 (C-P1-a). CH-R1-03 [design] P3-§5 (C-P3-a). CH-R1-04 [wording] P6.3 -> P6.3v2,
  P6-§1.4 + P6-§5 (C-P6-a). CH-R1-05 [design] P6-§1.9 (C-P6-b). CH-R1-06 [design] P7-§1.7 (C-P7-b).
- vN: P6.3 -> P6.3v2 only. N: P1.N1, P1.N2, P2.N1, P3.N1, P3.N2, P4.N1, P5.N1, P7.N1.
- Dispositions: 24 «прийнято частково» (all with change_ids), 60 «не прийнято»; reviewed_by empty.

## Task 7 drafts for Task 9 (exact packet texts; marker « [змінено після раунду 1]» at line end)
- P1-§4 bullet 2: «Рішення та їхні пояснення відтворюються з журналу спроб у будь-який момент за тих самих
  налаштувань системи.»
- P3-§5 bullet 2: «Спрощений текст для учня, не перевірений з учнями, пропускає частину інформації, і учень може
  зробити неточний висновок.» (N2 0,671 – do not lengthen.)
- P6-§1.4: «Перед відкриттям пояснення учень фіксує власний прогноз вердикту перевірки або типу помилки й після
  перевірки порівнює його з результатом. Це прийом «передбачити вердикт перевірки» з P6-§1.2, тож прогноз роблять
  на уроках, де обрано цей прийом, а не перед кожним поясненням. У 7 класі прогноз роблять усно або вибором із 2–3
  варіантів, у 8–9 класах – письмово; учень, якому важко писати, може в будь-якому класі обрати усну форму або
  вибір варіанта.»
- P6-§1.9: «… якщо немає мережі або електроенергії, урок проводять на папері (…).»
- P6-§5 bullet 3: «Письмовий прогноз забирає час, а вибір із варіантів може звестися до вгадування.»
- P7-§1.7: «… Захисту від підбору паролів і шифрованого з’єднання прототип не має: їх забезпечують засоби
  розгортання, і без них систему в школі не використовують. Демонстраційні дані синтетичні.»
- Spec edits (smallest): xai-design §5.7 (replay uses the current decision configuration; a replayed record
  may differ from one shown before a change, T-3); xai-design §9.2 (A-TXT-1 limits not tested with pupils);
  lesson-methodology §3.3 ПР-1, §6 M-4 (item text = P6.3v2), §1.7 grade-7 row; lesson-methodology §4.1–§4.3
  «Без мережі (b)» → «Без мережі або електроенергії (b)»; software-spec SDD-0.2 last row (HTTPS + login
  limiting = condition of school deployment, provided by the deployment). Brief writer-s3-1 (lesson-methodology).
- changes.md entries (checked ≤ 80 words by qual changes_md_problems in the simulation):
  - CH-R1-01 – 00-instructions.md, розділ 2: додано пункт 5 про відомості з попереднього раунду, згадку про файл
    changes.md і частини інструмента; у зразку відповіді оновлено умовні ідентифікатори.
  - CH-R1-02 – P1.md, розділ 4: у перевазі про відтворення рішень і пояснень з журналу спроб додано умову «за тих
    самих налаштувань системи».
  - CH-R1-03 – P3.md, розділ 5: у ризику про спрощений текст для учня зазначено, що ці тексти з учнями не
    перевіряли.
  - CH-R1-04 – P6.md, [P6-§1.4] і розділ 5: прогноз перед відкриттям пояснення – один із прийомів обговорення,
    його виконують не перед кожним поясненням; у 7 класі прогноз роблять усно або вибором із 2–3 варіантів, у 8–9
    класах – письмово; учень, якому важко писати, може обрати усну форму чи вибір варіанта. У розділі 5 уточнено
    ризик, пов’язаний із прогнозом.
  - CH-R1-05 – P6.md, [P6-§1.9]: паперовий запасний варіант уроку застосовують і тоді, коли немає електроенергії.
  - CH-R1-06 – P7.md, [P7-§1.7]: шифроване з’єднання й захист від підбору паролів забезпечують засоби
    розгортання; без них систему в школі не використовують.

## F-1 draft (NOT in the CSV: blocked by qual.py rule; for the main session)
- Row: CH-R1-07, item «P5.7 -> P5.7v2», no triggers, «[implementation] P5-§1.9: склад відповіді тьютора на
  правилах приведено у відповідність до коду – рядок «що далі» додається щоразу, коли є дані про рівень; загальна
  порада – лише без діагнозу й підказки; додано випадок внутрішньої помилки», affected
  «docs/specs/xai-design.md#7.10; P5-§1.9». Needs qual.py to accept item mappings on [implementation] rows.
- P5-§1.9 new: «… Відповідь складається з діагнозу останньої перевірки та заздалегідь написаної підказки
  дозволеного рівня; якщо їх немає – із загальної поради запустити програму й натиснути «Перевірити». Якщо пакет
  містить дані про рівень учня, до відповіді щоразу додається рядок «що далі». … Він відповідає, коли ключа або
  моделей не налаштовано, коли всі моделі не відповіли, коли відповідь некоректна, відхилена перевіркою або
  заблокована сторожем, а також після внутрішньої помилки сервера.»
- P5.7v2 text = P5.7 text unchanged; change_note: «У пакеті уточнено склад відповіді тьютора на правилах: рядок
  «що далі» додається щоразу, коли є дані про рівень учня, а загальна порада – лише коли немає ні діагнозу, ні
  підказки; до випадків, коли відповідає тьютор на правилах, додано внутрішню помилку сервера. Формулювання
  твердження не змінилося.»
- changes.md: «CH-R1-07 – P5.md, [P5-§1.9]: рядок «що далі» додається до відповіді тьютора на правилах щоразу,
  коли є дані про рівень учня; загальна порада – лише коли немає ні діагнозу, ні підказки; серед випадків, коли
  відповідає тьютор на правилах, названо внутрішню помилку сервера.»

## Open questions for the author (Gate A) — look at these first
1. F-1 blocked by the tool (no honest trigger; [implementation] rows cannot carry P5.7 -> P5.7v2).
2. Declines: G-P6-03 as duplicate of P6.3 (absorbed by P6.3v2); G-P6-05 (switch, 5 panelists) out of scope of
   P6 (feature rated in P5; P5.N1 included).
3. No rule-(a) wording revision for P4.2 / P4.4 (comments raise design/validation issues, not item ambiguity).
4. P6.3v2 is a design change of the methodology as well as wording (tagged [wording] so rule (a) is checked).
5. P1.N2 vs P3.N1 overlap (I10 risk) – worded at different levels; neutrality reviewer to check.
6. New items describe features not in the system (P5.N1 switch contradicts P6-§1.3 «вимикача немає»; P3.N2 would
   need grade-aware pupil texts) – allowed for N items, but worth a look.
7. Not proposed (vN cap/minimal change): P6-§1.3 help before first version (→ P6.2v2); retention period in
   P7-§1.7 (xai-design §16 Q4; G-P7-08 not selected by cap); per-pupil chat limit (S-20) absent from packet.
8. CHG-R1-P4-03/-06: possible A-08 «Текст роботи: розділ …» if the thesis reports the WP9 sensitivity grid.
9. Spec as-built notes dated 2026-12-01 exist (e.g. xai-design §7.10, §9.2, software-spec S-20) — the plan's
   «no packet-source spec changed since the R1 freeze» predates them; only F-1 affects a cited passage as far as
   checked here.

## Next steps (for the main session)
Gate A (Task 8): digest, author approval, mark-reviewed. Resolve F-1 (tool decision) before Task 9.

## Follow-up after Gate A (D29, docs/logs/decisions.md) — DONE
Coordinator: author approved records as drafted, both declines, and F-1 via new kind `[fidelity]` (qual.py
commit 6563f8f; rules in run-log «2026-12-01T07:20Z»). Tasks: add CH-R1-07 [fidelity] «P5.7 -> P5.7v2»
(affected docs/specs/xai-design.md#7.10; Project/ai_tutor.py; P5-§1.9; rationale names evidence; commit
empty); add P5.7v2 to items JSON; add CH-R1-07 to changes.md draft; check P5 ≤ 1000 words and N2 via scratch
simulation; run check records + changes; no mark-reviewed; AI-use line; report.
- Done: CH-R1-07 appended to R1-to-R2.csv: item «P5.7 -> P5.7v2», no triggers, [fidelity], affected
  «docs/specs/xai-design.md#7.10; Project/ai_tutor.py; P5-§1.9», rationale names ai_tutor.py and xai-design,
  commit empty. P5.7v2 added to R1-to-R2-items.json: text = P5.7 text unchanged (20 words); change_note 44 words
  (= the F-1 draft above). F-2 (internal error) is in the same §1.9 element and included.
- P5-§1.9 final passage (Task 9): «… якщо їх немає – із загальної поради запустити програму й натиснути
  «Перевірити». Якщо пакет містить дані про рівень учня, до відповіді щоразу додається рядок «що далі». … відхилена
  перевіркою або заблокована сторожем, а також після внутрішньої помилки сервера. [змінено після раунду 1]»
- changes.md draft: add the CH-R1-07 entry exactly as in «F-1 draft» above (≤ 80 words; checked).
- Scratch simulation (all 7 rows): lint 0 errors; diff mapped 7 / unmapped 0; changes.md OK; versions needed
  exactly P5.7 and P6.3 (both versioned); P5 885 words (≤ 1 000), N2 P5 0,811 (unchanged).
- Checks: records OK; changes OK. vN = 2 (P5.7v2, P6.3v2) ≤ 3. No mark-reviewed run.
