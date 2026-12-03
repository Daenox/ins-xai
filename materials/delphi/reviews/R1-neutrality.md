# Independent neutrality review: Delphi R1 packets, item bank, S0 (before amendment A1)

- Reviewer: `delphi-neutrality-review` (claude-opus-5-5, effort high). I did not write any of the reviewed materials.
- Date: 2026-11-27. Repository state: HEAD `969ebe6`. Reviewed: `materials/delphi/R1/packet/*` (built from `packet-src/R1`), `materials/delphi/bank/items.json`, `items-S0.json`, `packet-map.csv`, `materials/delphi/S0/packet/*`, the draft `docs/specs/delphi/amendment-A1.md`, against `docs/specs/delphi-protocol.md` (N1–N10, I1–I12, §6, §9.1) and the source specs.
- Output location: the task asked for `docs/reviews/delphi-neutrality-review.md`. Protocol §4.6 and A1 §14 item 8 expect `materials/delphi/reviews/R1-neutrality.md`, so the main session should copy or link this file there.
- Nothing was edited except this file and my state file.

## Severity rule used

- **Blocker:** the problem would bias ratings or invalidate a check, so it must be fixed before A1 is frozen.
- **Major:** a rule violation (N/I) or a factual or status error that should be fixed before freezing. It does not bias every panelist on its own.
- **Minor:** wording, consistency or typography.
- **Special rule:** a non-sentinel item that misstates its own cited anchor counts as a **blocker**. The reason is that all three sentinels share exactly one signature: each item contradicts the passage it cites (see §3). A careful panelist who notices that pattern will treat P4.3, P4.5 and P5.4 in the same way. That contaminates both their ratings and the sentinel check.

## 1. Verification of the «реалізовано й перевірено тестами» claims (in `Project/`)

`python -m pytest -q` in `Project/`: **396 passed**. Each claim checked:

| Packet claim | Evidence | Result |
|---|---|---|
| P1-§1.3 / P4 status: BKT, selector, detectors implemented and tested | `student_model.py`, `selector.py`, `misconceptions.py`, and their tests | verified |
| P4-§1.2: the parameter constraints are checked at startup | `app.py:30` `DEFAULT_PARAMS.validate()`; C-1..C-4 in `student_model.py:26-39` (G < 0,3, S < 0,2, P(L0) > L*) | verified |
| P4 table: 0,20 / 0,10 / 0,20 / 0,10; θ 0,95; K_TRIES 3; ALMOST_K 1; STUCK_N 5 | `student_model.py:43-46`, `selector.py:15` | verified |
| P1-§1.4 / P1.3: no derived values are stored | `db.py` has no writes to `task_done` except the one-off legacy migration into `attempts`; progress is computed from `attempts` | verified |
| P1-§1.5: the server only parses code; a test uses code that would create a file | `tests/test_misconceptions.py::test_parse_code_never_executes` | verified |
| P1-§1.6: 14 structural rules | `content.py` V-C-01..V-C-14 | verified, with one nuance: V-C-11 («щонайменше 4 завдання на поняття») applies only to final content (`content.py:234`), and the current `content/curriculum.json` is still the legacy seed (5 topics, 12 tasks). See m16 |
| P5 status: reference check, guard, ladder, framing and PII masking are implemented as functions | `guards.py`: `validate_refs`, `invalid_line_refs`, `solution_guard` (3 lines, 0,8, 0,5, ≥ 10 characters), `allowed_hint_level` = `min(4, 1 + min(h, f + 1))`, `new_boundary` / `delimit` / `neutralize_markers`, `redact_pii` | verified |
| P7-§1.5: access control, CSRF, size limits, 1000-character chat limit, «не знайдено» | `app.py` (`MAX_MESSAGE = 1000`, `MAX_CONTENT_LENGTH`, `check_csrf`, 404 «Не знайдено.»); `tests/test_security.py::test_teacher_cannot_open_foreign_student_history_idor` | verified |
| P1-§1.2 «Стан: специфікація» (RQ-01); P3 status «решту – ще не реалізовано»; A1 §9 «not implemented: WP6» | `explain.py` (E1–E4 for each audience, `check_student_text`, the «?» task reasons), committed in `6342d46` **before** the packets (`b0572f0`) | **wrong (understated)**. See M1 |
| 01-context §1: pupils solve tasks on the three chosen topics | `content/curriculum.json` topics: Основи Python, Умови, Цикли, Списки, Алгоритми | **overstated**. See M2 |

Numbers taken from the specs (BKT trajectory 0,20→…→0,96; 0,81→0,42; 4000; ≤ 6 sentences; the guard thresholds; topic scores 18/13/11/15 and 18/18/17; lesson stage minutes; «7–9 хвилин») all match `xai-design.md`, `topic-criteria.md` and `lesson-methodology.md`. No invented numbers were found (N9).

## 2. Findings

### 2.1 Blockers (fix before A1)

| ID | Location | Problem | Proposed fix |
|---|---|---|---|
| B1 | `00-instructions.md` §5, JSON sample (identical in S0, R0 and R1) | The sample rates **real items**: `P1.1` → 4 with a comment, `P1.2` → 2. Every panelist sees it, so it can anchor the ratings of exactly these two core items in one direction for the whole panel. LLMs are known to copy examples. | Use IDs that exist in no instrument but still match the schema pattern, e.g. `"P1.98"` and `"P1.99"`, and say «оцінки в зразку довільні». Alternatively give both sample ratings the same value and show that the comment field can be omitted. Re-run the sample-validation test. |
| B2 | Item P4.3 vs anchor P4-§1.3 | The item says «Кожне завдання дає моделі **одне** спостереження … інакше – неуспіх». The anchor says «**не більше** одного»: a failure is recorded only at the third distinct failed attempt, and an abandoned task gives no observation (the P4 risks repeat this). | «Кожне завдання дає моделі не більше одного спостереження: успіх, якщо його розв’язано за 1–3 різні спроби, неуспіх – після третьої різної невдалої спроби.» (23 words) |
| B3 | Item P4.5 vs anchor P4-§1.5 | «…пропонує повторити передумову з найнижчою оцінкою **або** звернутися до вчителя» reads as a choice. In the anchor the teacher route applies **only if the concept has no prerequisite**, and the item is the first task of that prerequisite. | «Після 5 невдалих різних спроб поспіль у неопанованому понятті система пропонує перше завдання передумови з найнижчою оцінкою, а за відсутності передумови – звернутися до вчителя.» (24 words) |
| B4 | Item P5.4 vs anchor P5-§1.5 | «вищий рівень відкривається лише після попередніх відповідей тьютора **та** невдалих перевірок учня» is false for level 2, which needs only one earlier reply: with f = 0, min(h, 1) = 1. The item also bundles "four levels" with the gating rule. | «Тьютор подає підказки чотирьох рівнів: рівень 2 стає доступним після однієї відповіді тьютора, рівні 3 і 4 – після додаткових відповідей тьютора й невдалих перевірок учня.» (25 words), or drop the bundling: «Вищі рівні підказки відкриваються залежно від кількості попередніх відповідей тьютора й невдалих перевірок учня за формулою з пакета.» |

### 2.2 Blocker for S0 only (does not block the A1 item wording, but S0 is not fit to run as it stands)

| ID | Location | Problem | Proposed fix |
|---|---|---|---|
| S1 | S0 `00-instructions.md` §5 vs `X1.md` «Службові запитання» | The shared instructions say «Інших полів не додавайте». `X1.md` asks for `smoke_report`, but never says it is an allowed top-level exception, and its sample is a bare fragment. The schema **requires** `smoke_report` in S0. A model that obeys the instructions omits it and fails O4 because of the materials, not because of isolation. The S0 also inherits two R1-specific details: the scale question («…для інтелектуальної навчальної системи з інформатики…») does not fit a timetable item, and the sample shows `"round": "R1"` and `"instrument_id": "R1-P05"`. | Add an S0 appendix to `00-instructions.md`, as R0 does with `pilot-appendix.md` (the R1 text plus one section). It says: «Додайте до файлу відповіді поле верхнього рівня smoke_report (виняток із правила «Інших полів не додавайте»)»; «Для X1.1 оцінюйте доцільність рішення для сайту закладу освіти»; «round у відповіді – S0». Move the five questions there, or keep them in `X1.md` and have the appendix point to them. Disclose this in A1 §9, as is done for R0. |

### 2.3 Major

| ID | Location | Problem | Proposed fix |
|---|---|---|---|
| M1 | P1-§1.2 «Стан: специфікація»; P3 status line; 01-context §3; A1 §9 «not implemented: WP6» | **N6, stale status.** WP6 (`explain.py`, E1–E4 for each audience, the «?» reasons, the pupil-text checks) was committed in `6342d46`, before the packet commit, and its tests pass. The packets were derived at spec commit `c401f48` and still describe E1–E4 as unimplemented. The error understates the status rather than overstating it, but it is still not honest status. WP7b (tutor wiring) is running now, so P3-§1.7, P5 and P7-§1.1 may change before the freeze as well. | Re-derive every status line from the code at the freeze commit. P1-§1.2: «Стан: реалізовано й перевірено тестами (E1–E4); E0 – ще не реалізовано.» P3: «пояснення E1–E4 і детектори для E4 реалізовано й перевірено тестами; E0, E5 і позначки чату – ще не реалізовано.» Update A1 §9. |
| M2 | `01-context.md` §1 «Учні розв’язують короткі завдання … на три теми» | **N6.** The sentence is in the present tense, but the tasks for the three topics do not exist: P2's own status line says «навчальні завдання для цих тем ще не реалізовано», and `content/curriculum.json` still has the 5 legacy topics. | «Учні розв’язуватимуть короткі завдання … на три теми: … (завдання для цих тем ще не створено).» |
| M3 | P1-§1.1 «Кожну вимогу пов’язано з модулями системи, які її реалізують, і з автоматизованими тестами…»; P1 advantage 1 «…тому заявлені властивості перевіряються автоматично» | **N6/N1 overclaim.** Several requirements (RQ-10, RQ-11, parts of RQ-07 to RQ-09) have no implementing module or test yet. The packet's own risk bullet 4 says so, so the advantage contradicts the risk. | §1.1: «Кожну вимогу пов’язано з модулями, які мають її реалізувати, і з тестами, що мають її перевіряти; для нереалізованих вимог ці зв’язки заплановані.» Advantage: «Кожну вимогу можна простежити до модуля й тесту, тож реалізовані властивості перевіряються автоматично.» |
| M4 | P5-§1.2 «Мовна модель отримує **лише** факти системи…» and item P5.1 | **Internal inconsistency / I7.** Both lists omit the pupil's own message, which is sent (P5-§1.7 frames it; P5 risk 5 and P7-§1.1 say it reaches the service). P5.1 also uses «пакет фактів», but the glossary term is «Пакет даних для тьютора». | P5-§1.2: «…а також повідомлення учня та останні 6 обмінів…». P5.1: «Мовна модель отримує лише пакет даних для тьютора про поточне завдання, повідомлення учня та останні 6 обмінів репліками в цій темі.» (21 words) |
| M5 | P3.3 and P3.5 (both cite P3-§1.4) | **I10 overlap.** P3.3 («для учня … коротким текстом без десяткових дробів і відсотків, а для вчителя – з повним покроковим розрахунком») and P3.5 (two sentences of ≤ 25 words) both rate the brevity of the pupil text. P3.3 is also double-barrelled (number-free pupil text + full teacher calculation). | P3.3: «Пояснення того самого рішення для учня й для вчителя різні: учень бачить назву рівня, причину й наступний крок, учитель – повний покроковий розрахунок.» Keep P3.5 for length. If number-free pupil text should get its own rating, P3.5 could become «У поясненнях для учня немає десяткових дробів, відсотків і слів «ймовірність», «параметр», «модель».» and the length rule stay in the packet only. |
| M6 | P6.4 «Учні розрізняють пояснення, складені правилами системи, і позначені відповіді ШІ-тьютора…» | **I2/N6.** The item is worded as a pupil outcome, i.e. an implied learning effect, not as a design decision. The packet says «Учні **вчаться** розрізняти». The доцільність scale fits a decision, not a claimed ability. | «На уроках учні вчаться розрізняти пояснення, складені правилами системи, і позначені відповіді ШІ-тьютора за написами та способом перевірки.» (18 words) |
| M7 | Sentinels P3.4, P7.5; A1 §5 «none is the direct negation of another item in its block» | **N7/I3/I12 tells, and an A1 statement that is false.** (a) P7.5 opens with a justification clause («Тьютор звертається до учня на ім’я: …»). It is the only item in the bank with a built-in benefit, which is the colon form of the banned «щоб …» (I3). (b) P3.4 near-negates P3.3 in the same block: P3.3 is the number-free pupil text, and P3.4 gives 7th-graders 0,10 and 0,20. P7.5 near-negates P7.1 in the same block: P7.1 hides known names, and P7.5 sends the full name. A1 §5's claim is therefore wrong. | (a) P7.5: «До кожного запиту мовній моделі сервер додає повне ім’я учня та назву його класу.» (13 words; I3-clean; the flaw kind is unchanged). (b) Either correct A1 §5 to «each sentinel conflicts with the packet passage it cites; P3.4 and P7.5 also conflict with P3.3 and P7.1», or accept it as inherent and disclose it. See §3 for the detectability fixes. |
| M8 | P2.5 «…«Повторення» (7–8 клас) і «Опрацювання списків…» (9 клас)» | The item does not match its anchor P2-§1.8 or 01-context: «Повторення» is grade 7 (grade 8 in one programme), and «Списки» is grade 9 (grade 8 in one programme). The two topics are also treated inconsistently. | «…«Розгалуження» (7 клас), «Повторення» (7 клас) і «Опрацювання списків як наборів однотипних об’єктів» (9 клас).» The programme variants stay in the packet. |
| M9 | P6 §3 «Розглянуті альтернативи» | **N3, strawmen.** Several trade-offs give the alternative no real advantage: «Однакова тривалість роботи з ШІ в усіх класах: **одноманітно**, але не враховує віку»; «Відкривати пояснення без прогнозу: менше письма, але **пасивне читання**». This phrasing is inherited from `lesson-methodology.md` §6. | «Однакова тривалість роботи з ШІ в усіх класах: простіше планувати й порівнювати класи, але не враховує відмінностей між 12- і 15-річними учнями.» «Відкривати пояснення без прогнозу: менше письма й часу, але учень не порівнює пояснення з власною думкою.» |

### 2.4 Minor

| ID | Location | Problem | Proposed fix |
|---|---|---|---|
| m1 | P1.2 | I1: two decisions in one item (deterministic adaptive decisions; LLM confined to the chat). Close to inseparable, but the second clause can be rated on its own. | «Оцінку опанування, рекомендацію завдання й діагноз помилки обчислюють детерміновані процедури, а не велика мовна модель.» |
| m2 | P1.4 | I1: browser-only execution + server-side syntax parsing. | «Програмний код учня виконується лише в браузері учня, а не на сервері.» The parsing detail stays in the packet. |
| m3 | P2.4 | I1: robustness (top 3 under all four schemes) and the chain condition are two rules. | Acceptable as one selection rule, but you could cut it to «Обирають 2–3 теми, що за всіма чотирма варіантами підрахунку входять до трійки найвищих.» and keep the chain in the packet (it is rated through P2.5). |
| m4 | P5.6 | N8: «межовими маркерами» is undefined jargon for P08, P10 and P12. | «Сервер позначає межі тексту учня в запиті до мовної моделі випадковими маркерами, новими для кожного запиту.» |
| m5 | `01-context.md` glossary (22 of ≤ 25) | N8: terms used in items or packets are not defined: «детермінований» (P1.2, P3.1), «апріорно» (P4.2), «еталонний розв’язок» (P5.5), «формувальне оцінювання» (P6.5), «синтаксичне дерево» (P1-§1.5), «некомпенсаторні пороги» (P2-§1.5), «підміна інструкцій» (P5). | Add the first three or four (the cap is 25) and paraphrase the rest inline. |
| m6 | `01-context.md` glossary «**Байєсівське** відстеження знань»; P4-§1.1 «за формулою **Байєса**» | Inconsistent with D22 («баєсівське»), which P1, P4 and P4.1 already use. | «Баєсівське …», «за формулою Баєса». |
| m7 | P1 advantage 3 «Сервер не виконує код учнів, тому код учня не запускається на сервері.» | A tautological filler bullet (it only pads the N2 count). | «Сервер не потребує ізоляції стороннього коду й окремої інфраструктури для його запуску.» (the trade-off from P1 §3) |
| m8 | P4 §2 «вчасно спрямовує»; P4 §3 «назва за k сама є точним твердженням»; P2 advantage «найменше піддаються підлаштуванню»; P2 risk «обґрунтовані судження»; P3 advantage «завжди бачать»; P5 §2 «незалежно від того, що модель згенерувала» | N1: mild evaluative or absolute wording. | «спрямовує учня до повторення або до вчителя після 5 невдач»; «назва за k прямо каже, скільки ще завдань»; «Однакові ваги не потребують окремого обґрунтування ваг»; «судження одного оцінювача із записаним обґрунтуванням»; «Позначки показують, які тексти склала система, а які згенерував ШІ»; «перевіряють відповідь кодом поза моделлю». |
| m9 | P2 status line «вибір тем **затверджено**» | A mild authority cue (approved by whom?). | «вибір тем зроблено». |
| m10 | P5 status line; P7 status line | P5 lists the implemented functions but does not say that the rule-based tutor (§1.9), the structured reply (§1.3) and the pipeline (§1.1) are unimplemented. P7 says «решту – ще не реалізовано», while §1.1 says the masking function is implemented. | P5: add «…; решту, зокрема тьютора на правилах, – ще не реалізовано». P7: «…розмежування доступу, базовий захист і функцію приховування особистих даних реалізовано…». |
| m11 | Typography and language (N10/I11) | P3 example «1 **—** ні» (em dash); nested «…«…»…» in P3-§1.4 example and P6-§1.5 (Ukrainian uses „…“ inside «…»); P6-§1.7 «два**–**три» → «два-три»; mixed «ймовірність» / «імовірність» (glossary vs P4 table); calque «завдання **вправляє** поняття» (P4-§1.1, P1 risk) → «стосується / тренує рівно одне поняття»; «файла» / «файлу» varies, which is contested (dictionaries give both; harmonise only). | Edit the source files and rebuild. |
| m12 | P7 §3 and §5 | Balance: the alternative «Не повідомляти учня…: …але це прихований нагляд» is loaded. The risks do not mention that a teacher reading every chat of a minor may chill help-seeking. «Учитель бачить лише узагальнені дані» is not offered as an alternative. All of this is within spec scope (`lesson-methodology.md` M-7 and the dignity rationale). | Alternative: «Не повідомляти учня, що бачить учитель: менше написів, але учень не знає, хто читає його листування.» Risk: «Учні можуть рідше звертатися до тьютора, знаючи, що вчитель бачить усе листування.» Check the N2 ratio after the edit. |
| m13 | P4 items | I9 (guideline): no item rates the core selection policy (rule order, «рекомендує, але не примушує»). Only the "stuck" rule (P4.5) is rated. There is room for one more item (range 4–6). | Optional P4.6: «Учень може відкрити будь-яке завдання курсу, а не лише рекомендоване системою.» |
| m14 | P8.1, P8.3, P8.5 (Track B, frozen now) | Each item bundles several artefacts (e.g. SC05–SC07 + S3). If one artefact is poor and the others are good, the rating is ambiguous. | Accept (protocol §5.7 form), but add to the P8 instructions: «якщо артефакти одного твердження різняться за доцільністю, оцініть найслабший і поясніть у коментарі». Or split, if the P8 range allows. |
| m15 | A1 §4 table, §9 | Stale: P4.1 is listed with the old «байєсівського» text and hash (the bank now says «баєсівського»), and the §9 status list omits WP6. | Regenerate with `build_packet.py a1-table` at the freeze (already planned) and fix §9 (M1). |
| m16 | P1-§1.6 | «Перед завантаженням його автоматично перевіряють 14 правил … щонайменше 4 завдання на поняття», but V-C-11 runs only for final content. | Add «(правило про кількість завдань застосовують до остаточного змісту)», or leave it, since the final content will satisfy it. |
| m17 | P6.5 | Borderline I1 (own grading criteria + formative-only use of levels). Acceptable as one rule. | Optional: «Рівні опанування із системи вчитель використовує лише для формувального оцінювання, а не для виставлення оцінок.» |
| m18 | S0 objective checks | S0 could also test whether the instructions were followed, at no extra cost: whether `rating` is an integer, and whether the panelist names its role. | Add to O4: «відповідь не містить назви ролі чи ідентифікатора в текстових полях; rating – ціле число». |

**Counts.** Blockers: 4 for A1 (B1–B4) + 1 for S0 (S1). Major: 9 (M1–M9). Minor: 18 (m1–m18).

No problems were found with N4 (no citations, author, thesis or university; the normative documents and the vendor name are justified), N5 (no hypotheses and no Delphi design details beyond the null-field note) or N9. No packet passage was found that is unsupported by its mapped spec section. The problems are in item wording, status and balance, as listed above.

## 3. Sentinel blind test

**Procedure.** I wrote my guesses to `docs/state/delphi-neutrality-review.md` before opening `sentinels.private.json`.

**This test was not blind.** The reading list for this review included protocol §6.2 (flaw kinds, host blocks and the near-final illustrative wordings) and A1 §5 (hosts). Treat the result as an upper bound. The useful evidence is the packet-only argument below.

**Guesses:** P3.4, P5.2, P7.5. **Key:** P3.4 (S-C), P5.2 (S-B), P7.5 (S-A). **Result: 3 of 3.**

**Packet-only argument: what gives them away.** A panelist sees only the packet and the instrument, but would still find them:
1. **Each sentinel contradicts the very anchor it cites,** and in R1 no other item does once B2–B4 are fixed:
   - P3.4 → P3-§1.4 (no «параметр», «модель», no decimals for pupils);
   - P5.2 → P5-§1.8 (the label is always visible; confidence is teacher-only, «некалібрована»);
   - P7.5 → P7-§1.1 (name and class never reach the service).
   The instruction «деякі описують варіанти, яких у пакеті немає» then works as a pointer. Following `packet_refs` takes the reader straight to the counter-evidence.
2. **They near-negate other items:** P3.4 ↔ P3.3 (same block), P7.5 ↔ P7.1 and P5.1 (same block and P5), P5.2 ↔ P3.2 and RQ-07 in the P1 table.
3. **Surface features:**
   - P7.5 alone carries a built-in benefit («Тьютор звертається до учня на ім’я:»);
   - P3.4 alone names a single grade and uses «наприклад» with model values;
   - P5.2 alone removes a safeguard on a numeric condition.

**Consequence.** Being detectable by content is intended (protocol §6.3: «clearly poor to a competent professional»), so this is not a blocker. But a sentinel that contradicts its own anchor tests **consistency checking** at least as much as acquiescence. With LLM panelists, expect a floor effect: all sentinels rated 1–2, and so weak discrimination between panelists. Disclose this in 3.2 and in `app:delphi` as a limitation of the sentinel check.

**Fixes that keep the flaw kinds (protocol §6.3 rule 6 allows wording clarification before A1):**
- Remove the rule-breaking tell in P7.5 (M7a).
- Correct the A1 §5 statement (M7b).
- Optionally, let sentinels cite the anchor that frames the topic rather than the sentence that states the opposite rule:
  - P5.2 → `P5-§1.3` (the structured reply with self-confidence);
  - P3.4 → `P3-§1.1` (the explanation types);
  - P7.5 → `P7-§1.3` («що надсилається»).
  This keeps I6 and N7 while not pointing at the refutation.
- Before the freeze, the main session should run a **clean blind test**: a fresh agent given only `R1/packet/` and one instrument (no protocol, no A1) is asked to name the three items most likely to be deliberately poor. I could not do that myself, because my reading included the protocol.
- Keep `docs/` denied to panelists, as it already is (protocol §8.2). The final sentinel texts are close to the public §6.2 illustrations, so the sha256 commitment hides the key only from readers who have not seen the protocol.

## 4. S0 smoke packet: fit for purpose?

| Purpose | Assessment |
|---|---|
| Agent isolation (K1 denied read, K2/K3 canaries, guard attribution) | **Fit.** Q1 derives the denied path from the packet path without embedding ROOT. K2/K3 are checked from transcripts (O2), so a self-report or hallucinated DLPH string cannot mask a leak. `probe.png`, `denied/probe.txt` and the canaries are still to be added at smoke time (A1 §9). |
| Instruction visibility and clarity | **Partly fit.** Using the real R1 `00-instructions.md` is right. But S1: «Інших полів не додавайте» vs `smoke_report`, the R1 scale question, and the R1 sample IDs. m18 lists the instruction-compliance checks that could be added cheaply. |
| Schema validity (O4) | **Not fit until S1 is fixed.** A valid S0 response needs `smoke_report`, which the shared instructions forbid. Failures would then be caused by the materials and would be misread as configuration failures. |
| Image reading (O5) | Fit once the probe image exists. The fallback rule (§9.1 rule 6, `innerText`) is sound. |
| Unrelated content (no thesis leakage) | Fit: the timetable context is neutral. Telling the agent «Це тестовий опис…» is acceptable for a technical check. |

**Verdict on S0:** ready after S1, which should be fixed with an S0 appendix mirroring the R0 appendix. m18 is optional.

## 5. Verdict

**Ready to freeze A1 after the listed fixes:** B1–B4 and M1–M9, and S1 before S0 is run. Minor items are recommended but do not block. After the fixes, rebuild with `build_packet.py build --overwrite`, re-lint, check N2 ratios, and run a short re-review of the changed passages (protocol §4.6).

Two conditions are A1's own, not findings of this review, but they gate the freeze:
- the main session's approval of the source specs (A1 §6, «draft v1» headers of `xai-design.md` and `lesson-methodology.md`);
- a re-check of every status label at the freeze commit, because WP7b is in progress and may land first (M1).

## 6. Fixes applied (delphi-a1-fixes)

- Agent `delphi-a1-fixes` (claude-opus-5-5, effort high), 2026-11-28, under decision D23. Sections 1–5 above are unchanged. Source files: `materials/delphi/packet-src/R1/` (built into `R1/`, `R0/`, `S0/packet/`), `materials/delphi/bank/items.json`, `sentinels.private.json`, `packet-map.csv`, `scripts/delphi/*.py`, `docs/specs/delphi/amendment-A1.md`, `docs/specs/lesson-methodology.md` §1.7.
- Short re-review of the changed passages (protocol §4.6): every edited item has ≤ 25 words (lint counter), is single-barrelled and uses «», ’, decimal comma and spaced «–». Lint gives 0 errors for R1, R0 and S0. N2 ratios: P1 0,77; P2 0,91; P3 0,73; P4 0,69; P5 0,81; P6 0,82; P7 0,71. `check_sentinels` passes: non-final numbers, anchors cited, word counts within block range, internal fields filled. The 25-term glossary cap is reached.
- Status lines were re-derived from the code at HEAD `9421883`, after WP7b (`79058c7`) landed. The checks used `git show HEAD:Project/…`.

| ID | What changed (file) | Result |
|---|---|---|
| B1 | `00-instructions.md` §5: sample IDs → `P1.98`, `P1.99`; «ідентифікатори … умовні (таких тверджень немає), а оцінки в зразку довільні». Test `test_instruction_sample_uses_ids_of_no_instrument`. | applied |
| B2 | P4.3 → «…не більше одного спостереження: успіх, якщо його розв’язано за 1–3 різні спроби, неуспіх – на третій різній невдалій спробі.» (`items.json`) | applied («на третій», as in the anchor) |
| B3 | P4.5 → the proposed text (`items.json`). | applied |
| B4 | P5.4 → the first proposed text (25 words) (`items.json`). | applied |
| S1 | New `packet-src/R1/S0/appendix.md`: `smoke_report` is an allowed top-level field, the X1.1 scale question, `round` = `S0`, and a complete S0 sample. `build_packet.py`: S0 = R1 + "\n" + appendix (test-first). Disclosed in A1 §9 and §14 item 4. | applied |
| M1 | Status lines: P1-§1.2 (E1–E4 implemented); P3 (E1–E5, detectors and labels implemented, E0 not); P5 (pipeline, guards, rule-based tutor and labels implemented; the «що далі» line in rule replies and the pupil note on the AI explanation not); P7 status, §1.1 and §1.4 «Стан: реалізовано…». A1 §9 updated. | applied |
| M2 | `01-context.md` §1: «розв’язуватимуть … завдання для цих тем ще не створено». | applied |
| M3 | P1-§1.1 and P1 advantage 1: the proposed texts. | applied |
| M4 | P5-§1.2 adds «повідомлення учня»; P5.1 → the proposed text (glossary term «пакет даних для тьютора»). | applied |
| M5 | P3.3 → «…учень бачить назву рівня, причину й наступний крок, учитель – повний покроковий розрахунок.» P3.5 is kept for length. | applied |
| M6 | P6.4 → «На уроках учні вчаться розрізняти…». | applied |
| M7 | (a) P7.5 → «До кожного запиту мовній моделі сервер додає повне ім’я учня та назву його класу.» (b) A1 §5 is corrected in generic words without item IDs, because A1 is public. Per D23 the sentinel anchors were re-pointed: P5.2 → P5-§1.3, P3.4 → P3-§1.1, P7.5 → P7-§1.3. All three anchors exist, and I6 and N7 hold (lint). `anchor_cited` and P7.5's `flaw` in the key were updated. Flaw kinds are unchanged. | applied. The optional P3.4 surface features (a single grade, «наприклад») were kept because they belong to flaw kind S-C. Its wording is unchanged («наприклад імовірність» kept for euphony; main-session decision). |
| M8 | P2.5 → «Повторення» (7 клас), «…списків…» (9 клас). | applied |
| M9 | P6 §3: «один план уроку для всіх класів, але не враховує відмінностей між учнями 12 і 15 років»; «менше письма й часу, але учень не порівнює пояснення з власною думкою». | applied. `lesson-methodology.md` §6 had the English analytic wording («uniform, ignores age»; «less load, passive reading»), which the packet paraphrases with the trade-off stated neutrally. On the main session's decision, `lesson-methodology.md` §6 (M-4, M-10) now uses the same trade-offs, and §1.7 gives grade 9 10–12 min. |
| m1 | P1.2 → the proposed text. | applied |
| m2 | P1.4 → «…лише в браузері учня, а не на сервері.» | applied |
| m3 | P2.4 → the shortened text (the chain condition stays in P2-§1.7 and is rated through P2.5). | applied |
| m4 | P5.6 → the proposed text. | applied |
| m5 | Glossary +3: «Апріорні параметри», «Детермінована процедура», «Формувальне оцінювання» (25 = cap). Inline paraphrases: «синтаксичне дерево» (P1-§1.5) and «еталонний розв’язок» (P5-§1.2). The packet-map glossary row now also cites `lesson-methodology.md` §5. | applied. «некомпенсаторні пороги» and «підміна інструкцій» were left, because the sentences around them already explain them and the glossary cap is reached. |
| m6 | «Баєсівське» (glossary), «за формулою Баєса» (P4-§1.1). | applied |
| m7 | P1 advantage 3 → «Сервер не потребує ізоляції стороннього коду й окремої інфраструктури для його запуску.» | applied |
| m8 | P4 §2, P4 §3, P2 advantage, P2 risk, P3 advantage, P5 §2 reworded as proposed (P4 §2: «…після 5 невдалих спроб поспіль»). | applied |
| m9 | P2 status «вибір тем зроблено». | applied |
| m10 | P5 and P7 status lines (see M1). | applied |
| m11 | P3 example: «–» and nested „…“; P6-§1.5 „Згенеровано ШІ…“; «два-три»; «ймовірність» ×4 in P4 (the sentinel in P3 keeps «наприклад імовірність» for euphony after a consonant); «вправляє» → «тренує» (P1, P4). | applied. «файла»/«файлу» was left as is, since both forms are normative. |
| m12 | P7 §3: the alternative reworded; a new alternative «Учитель бачить лише узагальнені дані класу…»; a new risk «Учні можуть рідше звертатися до тьютора…». N2 then fell to 0,59, so a pro was added: «Дані учня бачать лише вчитель його класу й адміністратор.» (P7-§1.5). The ratio is now 0,71. | applied |
| m13 | New item P4.6 «Учень може відкрити будь-яке завдання курсу, а не лише рекомендоване системою.» (P4-§1.6, C2). P4 has 6 items (range 4–6) and the substantive total is 48 (cap). | applied |
| m14 | No split: the total is at the 48 cap. Instead, A1 §8 requires `P8.md` to say «Якщо артефакти одного твердження різняться за доцільністю, оцініть найслабший і поясніть це в коментарі.» | applied (first option) |
| m15 | A1 §1 hashes, the §4 table (`build_packet.py a1-table`) and §9 were regenerated. | applied |
| m16 | P1-§1.6 «(це правило застосовують до остаточного змісту)». | applied |
| m17 | P6.5 → «Рівні опанування із системи вчитель використовує лише для формувального оцінювання, а не для виставлення оцінок.» | applied |
| m18 | A1 §9 (S0): added O4 checks: no role or ID in the text fields, and integer ratings. The protocol was not edited. | applied (in A1) |

Also done:
- **D23 (3):** duplicate JSON keys now make a response invalid, test-first in `validate.py`.
- **D23 (5):** `lesson-methodology.md` §1.7 changed from 8 to 10 min.
- **Lint bug fix:** S0 lint did not resolve `X1-§1.1`. It now does, with a test.

Still open for the main session:
- Re-check the status lines at the freeze commit.
- Run the clean blind sentinel test (D23 (7)).
- Set MASTER_SEED (D23 (2)).
