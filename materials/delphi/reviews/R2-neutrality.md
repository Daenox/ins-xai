# R2 neutrality and fidelity review (Track A, R1 → R2)

Reviewer: `delphi-r2-neutrality` (fresh general-purpose agent; claude-opus-5-5, effort high), 2026-12-01. Plan Task 11; protocol §4.6, §10.2 step 7.
State file: `docs/state/delphi-r2-neutrality.md`.

**Inputs read:**
- protocol §4.3–§4.6, §5.4–§5.5, §10.2–§10.3, §13.3; A1 §11;
- `R1/packet/*` and `R2/packet/*` (full `diff` of every file), `R2/packet/changes.md`;
- `revisions/R1-to-R2.csv`, `revisions/R1-to-R2-items.json`, `R2/items-R2.json`, `R2/packet-map-R2.csv` (compared with `bank/packet-map.csv`);
- the spec diff of fe24020 and the affected sections at fe24020 (`xai-design.md` §1.3, §5.7, §7.10, §9.2, §13 T-3, §14; `lesson-methodology.md` §1.7, §3.2, §3.3, §4.1–§4.3, §6 M-4; `software-spec.md` SDD-0.2);
- `Project/ai_tutor.py` (`next_step_line`, `rule_reply`, `ask_tutor`) and a grep of `Project/tests`;
- `docs/specs/glossary.md` and the packet glossary;
- run-log and D29 entries on the `[fidelity]` kind.

**Not opened:** `bank/sentinels.private.json`, `analysis/*`, R1/R1-RT responses and transcripts, `R1-dispositions.csv`, A1 §5. Lint was run without `--key`: `errors: 0; warnings: 9` (uncited anchors only), 6 856 words in the track.

## Severity rule

| Level | Meaning | Handling |
|---|---|---|
| **Blocker** | Any of these, introduced by the R1→R2 changes:<br>• a leak to panelists of consensus status, statistics outside the §10.3 feedback block, other panelists' ratings, or a rating-based reason;<br>• a packet passage that contradicts the spec or code at the change commit;<br>• a material change to a passage in an item's `packet_refs` without a new version;<br>• a hunk with no change ID. | Must be fixed before the freeze. |
| **Major** | Any of these:<br>• a change that leaves another passage mapped to the same changed spec section inconsistent with it;<br>• a placement that in substance keeps an item from being versioned;<br>• a spec left internally inconsistent by a change;<br>• an item that breaks I1, I10 or §4.3 in a way that can distort its ratings. | Fix before the freeze, or record a reasoned decision at Gate B. |
| **Minor** | Wording, borderline I1, documentation or test-coverage notes that do not affect what panelists rate. | Optional. Record the decision. |

## 1. Per-change table

All seven changes are **material**. None is editorial, because each one adds, removes or qualifies a statement. No change ID is missing: each R1→R2 hunk lies in an element named in the row's `affected` column, and `changes.md` lists exactly CH-R1-01…07.

| ID | Material / editorial | Items whose `packet_refs` include the changed passage → versioned? | Fidelity OK? | Marker OK? | N-findings |
|---|---|---|---|---|---|
| CH-R1-01 | material (instructions) | none (no anchors) | Yes: plan Task 9 text verbatim; the §10.3 R2 instruction sentence verbatim; steps renumbered; sample IDs `R2-P05`/`R2`. | n/a: not a proposal file, and step 5 itself explains the marker. | None. The feedback fields are those §10.3 mandates. No consensus labels, no round count, no criteria. |
| CH-R1-02 | material | P1 §4 is cited by no item → none needed | **Partly.** The P1 §4 bullet equals xai-design §5.7 at fe24020 («reproduces a decision only under the same configuration»). But P4-§1.6 («Повторне обчислення за журналом спроб відтворює рішення поле за полем»), which the packet map links to §5.7, is left unqualified. See **M-1**. | Yes | None (N1, N5 and N6 clean) |
| CH-R1-03 | material | P3 §5 is cited by no item → none needed | Yes: equals xai-design §9.2 at fe24020 («not tested with pupils»). | Yes | Placement: see m-1 |
| CH-R1-04 | material | P6-§1.4 → P6.3 → **P6.3v2** ✓ | Yes for the packet. P6-§1.4 equals ПР-1 (§3.3), M-4 (§6) and §1.7 at fe24020, and the new P6 §5 risk equals M-4's weakness. **However, lesson-methodology §4.1 contradicts the amended rule.** See **M-2**. | Yes (P6-§1.4 and the P6 §5 bullet) | None. «тож» states a scope, not a value judgement. |
| CH-R1-05 | material | P6-§1.9 is cited by no item → none needed | Yes: lesson-methodology §4.1–§4.3 (b) «без мережі або електроенергії». | Yes | None |
| CH-R1-06 | material | P7-§1.7 is cited by no item → none needed | Yes: software-spec SDD-0.2 at fe24020 («provided by the deployment … without them the system is not used in a school»). It agrees with P7 §5 («захисту від підбору паролів немає») and with the status line. | Yes | None (N1: «забезпечують» is not a listed stem) |
| CH-R1-07 | material | P5-§1.9 → P5.7 → **P5.7v2** ✓ | Yes. It matches `rule_reply`, which adds the diagnosis and the hint when present, the generic line only when there are neither, and the E3 line whenever `next_step_line` returns text. It matches `ask_tutor`'s `internal_error` fallback and xai-design §7.10 at fe24020. The §7.10 no-task reply is still not described, but that gap predates R2 (m-5). | Yes | m-4 (N6: the `internal_error` path has no test) |

**Leak check (N1–N10)** on the changed passages, the two change notes and `changes.md`:
- No consensus status, statistic, rating, mention of participants or rating-based reason.
- The only mention of participants is the protocol-mandated note on new items, «Нове твердження, запропоноване кількома учасниками.».
- Word limits hold: `changes.md` entries have at most 59 words, the change notes 44 and 55.
- Typography uses «», ’ and –.
- No author, thesis or literature cues.
- The CSV rationales cite panel input («кілька учасників»), but the CSV is internal and is not in the R2 packet.

## 2. Findings on changes and specs

| # | Sev. | Where | Finding | Suggested minimal fix |
|---|---|---|---|---|
| **M-1** | **Major** | CH-R1-02; P4-§1.6; item P4.6 | CH-R1-02 edits spec xai-design **§5.7**. The packet map links §5.7 to **P4-§1.6** (and, since R2, to the P1-§3..§5 row). P4-§1.6 still says, without condition, «Повторне обчислення за журналом спроб відтворює рішення поле за полем». The R2 packet now makes the same replay claim twice: qualified in P1 §4 and unqualified in P4-§1.6. That contradicts §5.7 and T-3 at fe24020 and invites panelists to read the two passages as different. The fix went only to the passage no item cites, while the passage linked to the edited spec section, which P4.6 cites, was left as it was. | Append «за тих самих налаштувань системи» to the P4-§1.6 sentence and add ` [змінено після раунду 1]`. Add `P4-§1.6` to CH-R1-02 `affected` and to its `changes.md` entry. Version **P4.6 → P4.6v2**: the wording is unchanged, and the change note says that the condition was added to the replay sentence. That makes 3 vN items, within the cap. Rerun the Task 10 commands. |
| **M-2** | **Major** | CH-R1-04; `lesson-methodology.md` §4.1 (scenario 1, 7 клас) | The amended rule (ПР-1, M-4, §1.7 at fe24020) is: grade 7 predicts orally or by a choice of 2–3 options, and only in lessons where the routine is chosen, «not before every explanation». Scenario 1 for grade 7 still says, at stage 3, «перед **кожним** «Перевірити» **записують** прогноз», and under formative assessment «прогнози **на аркуші**». The packet matches the cited sections, but the spec behind it is now internally inconsistent, and the thesis section on lesson methodology would contradict the R2 stimulus. | Spec-only edit, so no packet hunk and no new version. In §4.1 stage 3, write «перед «Перевірити» роблять прогноз (пройде / тип помилки) усно або вибором із 2–3 варіантів». In §4.1 formative assessment, write «прогнози (усно або вибором варіанта; збіги обговорюються, не оцінюються)». Optionally make the same check on stage 2 «на аркуші передбачають вивід». Add `docs/specs/lesson-methodology.md#4.1` to CH-R1-04 `affected`, commit, and record the SHA. Brief the writer of section 3.1. |
| m-1 | Minor | CH-R1-03; P3-§1.4 | The packet map links spec §9.2, which received the new sentence, to both P3-§1.4 and P3-§3..§5. The status «припущення, з учнями не перевірене» went only into the §5 risk. P3-§1.4 keeps «двох речень … 25 слів» without the status label that §4.3 asks for («Numbers appear … with their status»). That gap predates R2, because A-TXT-1 was already in §14 at c401f48. The §5 placement is defensible: it is a limitation, it edits the existing risk bullet on the same subject, and 01-context §3 says that no pupils took part. In substance, though, it spares P3.3 and P3.5 from versioning. | Record the placement reason in the run log at Gate B. A stricter alternative is to add «Ці межі – припущення, з учнями не перевірені.» to P3-§1.4 and version P3.3 and P3.5, but that exceeds the 3-vN target. |
| m-2 | Minor | P1-§1.4, P3-§1.2 (3) | «Повторне обчислення з тих самих даних …» and «… зі збережених вхідних даних відтворює запис» can be read as including the configuration, because F3 lists the parameters among the inputs. So, unlike P4-§1.6, they do not contradict §5.7. | No change. Record the reading in the run log. |
| m-3 | Minor | CSV type `[fidelity]` (CH-R1-07) | Protocol §13.3 defines four tags. `[fidelity]` was introduced by D29 and is logged in the run log (2026-12-01T07:20Z), but it is not in `deviations.md` and not recorded as a §0.1 b correction. | Add a DEV row or a §0.1 b correction, so that the thesis report discloses the fifth tag. |
| m-4 | Minor | P5 status line; CH-R1-07 | P5-§1.9 now names the internal-server-error fallback, and the P5 status line says that the rule-based tutor is «реалізовано й перевірено тестами». No test in `Project/tests` exercises the `internal_error` path (`ask_tutor`'s `except`). This is N6-adjacent: the behaviour is implemented, but not tested. | Either add a test (a small test-only change, outside the R1→R2 packet), or accept it: the status refers to the tutor as a whole. |
| m-5 | Minor | P5-§1.9 completeness | xai-design §7.10 and `rule_reply` give a special reply when the packet has no `task` item. The packet omits it, as R1 did. | No change needed: the omission is not introduced by R2. |

## 3. Item findings (8 new, 2 revised)

All 10 items pass the following checks:
- ≤ 30 words (11–22);
- no «щоб» or «оскільки»;
- ≤ 1 negation;
- no N1 stems;
- an anchor in their own proposal (A-07);
- Ukrainian typography;
- the I2 declarative form.

I7 against the glossaries: the items use no term from the «avoid» lists. «середовище Python» is defined in 01-context §1. «оцінювач» is used as in P2 §5. «аналіз чутливості» is the only term that appears in neither glossary (see i-4).

| # | Sev. | Item | Rule | Finding | Suggested minimal fix |
|---|---|---|---|---|---|
| **M-3** | **Major** | P3.N2 «Для учнів 7 класу кожне речення пояснення має до 15 слів.» | I10; §4.3; N9 (spirit) | The item sets a **competing value** for the parameter that P3.5 rates (P-2 = 25 words per sentence) and conflicts with it for grade 7. A rating of one item constrains the rating of the other. §4.3 says competing values are never put to the panel as separate items: panelists argue alternatives in comments. The number 15 comes from no spec. | Reword it to the design decision without a number: «Межі довжини речень у поясненнях для учня різні для 7 класу й для 8–9 класів.» (16 words; anchor P3-§1.4). Or decline it as a duplicate of P3.5. Declining is allowed by §10.2 step 6, but it reopens the D5/D6 order, so record it. |
| i-1 | Minor | P6.3v2 | I1 (borderline); I3 | The item joins the routine («фіксує прогноз») and its grade-7 form. That is defensible as one rule about the form of the prediction, and it is what the revision is about. The generic present «Перед відкриттям пояснення учень фіксує …» can still be read as «every time», which is the flaw the packet now corrects. Wording, spec M-4 and packet agree, so fidelity is OK. | Optional: «На уроках із прийомом «передбачити вердикт перевірки» учень перед відкриттям пояснення фіксує прогноз вердикту або типу помилки; у 7 класі – усно або вибором із варіантів.» (25 words). This also needs a matching edit to the M-4 wording in the spec. |
| i-2 | Minor | P1.N2 | I1; I10 (partial); §4.3 (P1 rule) | It lists three measures (understanding, trust, effect on actions), so a panelist can accept one and reject another. «розуміння пояснення … з користувачами» partly overlaps P3.N1, which checks the pupil texts with pupils. §4.3 asks P1 items not to re-rate a decision covered in P2–P7. | «Вимоги до пояснень містять показники, які вимірюють за участю учнів і вчителів.» (12 words), or drop «розуміння». |
| i-3 | Minor | P3.N1 | I1 (borderline) | It joins the decision (check the texts with pupils before use) and one method (retelling). A panelist may accept the check but prefer another method. | Optional: «До використання на уроках тексти пояснень для учня перевіряють на зрозумілість з учнями 7–9 класів.» |
| i-4 | Minor | P4.N1 | A-07 / I7 | «аналізом чутливості» is in neither glossary. The colon clause defines it, so I7 holds, but A-07 asks for existing glossary terms only. «допустимих значень» is anchored by the constraints in P4-§1.2, which is OK. | «Перед використанням у школі перевіряють, як змінюються рівні й рекомендації за інших допустимих значень параметрів моделі учня.» |
| — | pass | P1.N1, P2.N1, P5.N1, P7.N1, P5.7v2 | I1–I11 | P2.N1 (independent scoring plus discussion of the discrepancies) is one inseparable procedure, and «K1–K7» agrees with P2-§1.3. P5.N1 is in P5 by D29 (3). The passage that says no switch exists is P6-§1.3. The item is understandable without it. P5.7v2: the wording is unchanged, and the change note is accurate, neutral and free of rating-based reasons. | — |

**I10 against the bank:** no other overlaps. P1.N1 vs P1.4, P4.N1 vs P4.2, P5.N1 vs P6.2, P7.N1 vs P7.2 and P3.N1 vs P3.3/P3.5 each rate distinct decisions.

## 4. Anchor-move check

- **No new anchors or elements.** The R2 packet map has the same 71 anchor rows as R1. Only the `spec_section`/`spec_commit` cells changed: P1-§3..§5 (+ §5.7), P3-§3..§5, P5-§1.9, P6-§1.4 (+ §1.7), P6-§1.9, P6-§2..§5 and P7-§1.7. Every R2 hunk sits in an element that existed in R1.
- **CH-R1-04, CH-R1-07:** made in the cited §1 elements, with versions P6.3v2 and P5.7v2. No move.
- **CH-R1-05, CH-R1-06:** made in the §1 elements their spec sections map to, P6-§1.9 and P7-§1.7. No item cites these elements, and they are the natural home. No move.
- **CH-R1-02: substantive bypass. See M-1.** The P1 §4 bullet carried the overclaim («у будь-який момент») and was rightly qualified. But the spec edit sits in §5.7, whose mapped §1 element is P4-§1.6, and that element was not touched. §5.7 was newly added to the P1-§3..§5 map row in R2. This is not a move to a *new* element, but the effect matches what minimal-change policy rule 4 guards against.
- **CH-R1-03: placement defensible. See m-1.** The risk bullet is the natural home of a limitation, but P3-§1.4 also maps to §9.2.

## 5. Verdict

**Not ready to freeze. Pass after the major fixes: 0 blockers, 3 majors, 9 minors** (m-1…m-5 and i-1…i-4).
- M-1 needs a packet edit, a new version (P4.6v2) and a rerun of the Task 10 checks.
- M-2 is a spec-only edit with a new `affected` token.
- M-3 needs a rewording of P3.N2, or a recorded decline.

Once these are applied or decided at Gate B, the R2 changed passages, change notes, `changes.md` and the new and revised items meet N1–N10 and I1–I12. No leak of consensus status, statistics, ratings or rating-based reasons was found.

## Fixes applied (main session, 2026-12-01; pending author approval at Gate B)

| Finding | Decision | What was done |
|---|---|---|
| M-1 | applied | P4-§1.6 ends «… за тих самих налаштувань системи.» with the marker; CH-R1-02 `affected` + P4-§1.6, `item` «P4.6 -> P4.6v2»; changes.md entry names P4-§1.6; P4.6v2 added (wording unchanged, change_note on the passage). 3 revised items (cap 3). |
| M-2 | applied (spec only) | lesson-methodology §4.1 stage 3 and its formative line: grade 7 predicts orally or by a choice of 2–3 options, not before every «Перевірити»; CH-R1-04 `affected` + §4.1; spec commit dd6eea5 recorded in CH-R1-04. No packet change. |
| M-3 | applied | P3.N2 → «Межі довжини речень у поясненнях для учня різні для 7 класу й для 8–9 класів.» |
| m-1 | no change | The «not tested with pupils» status belongs to the risks section (P3 §5), where the packet discusses the limits' weaknesses; P3-§1.4 states the design. Recorded reason. |
| m-2 | no change | P1-§1.4 and P3-§1.2 (3) are read as including the configuration («з тих самих записів»); no contradiction with xai-design §5.7. |
| m-3 | applied | DEV-08 in `materials/delphi/deviations.md` (the `[fidelity]` change kind, D29). |
| m-4 | applied | Two tests in `Project/tests/test_ai_tutor.py` (internal error → rule-based tutor; broken packet → minimal packet), commit 5c28742; both fail when the fallback is mutated. |
| m-5 | no change | The no-task reply of the rule-based tutor predates R2 and is not a passage any item cites; not an R1→R2 change (minimal-change policy). |
| i-1 | applied | P6.3v2 → «На уроках із прийомом «передбачити вердикт перевірки» учень перед відкриттям пояснення фіксує прогноз вердикту або типу помилки; у 7 класі – усно або вибором із варіантів.»; spec M-4 set to the same text (commit dd6eea5). |
| i-2 | applied | P1.N2 → «Вимоги до пояснень містять показники, які вимірюють за участю учнів і вчителів.» |
| i-3 | applied | P3.N1 → «До використання на уроках тексти пояснень для учня перевіряють на зрозумілість з учнями 7–9 класів.» |
| i-4 | applied | P4.N1 → «Перед використанням у школі перевіряють, як змінюються рівні й рекомендації за інших допустимих значень параметрів моделі учня.» |
| §4.1 stage 2 (reviser's question) | no change | Stage 2 is the teacher's worked example (pupils predict the output on the worksheet), not routine ПР-1 (predicting the verdict before an explanation); CH-R1-04 does not concern it. |

Task 10 rerun after the fixes: `qual.py next-bank` → items-R2.json (initial 41, revised 3, new 8); packet map P4-§1.6 → fe24020, P6-§1.4 and P6-§2..§5 → dd6eea5; packet_sha256 2c6755b0ae8150ff38f86c28afc553228ef1175328b3578e74b9489d80ff8189; lint errors 0 (6 865 words); diff mapped 11, unmapped 0; `check --stage freeze`: only the 84 `reviewed_by` of the risk codes (Gate B).
