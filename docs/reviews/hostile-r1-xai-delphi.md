# Hostile review R1: XAI, student model, LLM tutor, simulated Delphi

Reviewer: hostile-r1-xai-delphi (claude-opus-5-5, xhigh), 2026-12-02. Read-only review of `my_thesis/build/main.pdf` (221 pp.) and its sources against `Project/`, `scripts/sim/`, `materials/delphi/`, `docs/specs/`.
Page numbers are PDF pages of the build reviewed. Line numbers are from the source at review time, and may drift while the author edits in parallel.

## Verdict

Defensible after corrections. **No blockers.**
The framing is unusually disciplined. Faithfulness is kept apart from validity. E3 is limited to «в межах моделі». E5 is called grounded and labelled, never faithful. The panel is never called human experts, and is never used as evidence of learning effects. All Delphi numbers I recomputed from the raw responses match.

The weak points are a few places where the text claims more than the code or the tests show:
- the F4 («вирішальні причини») evidence;
- a concrete pupil-facing counterexample to F4;
- clause (б) of the working assumption;
- how lightly the same-model self-preference of the panel is weighted;
- what «попередньо зареєстрований» can mean once the public repository is a single fresh commit.

Counts: **blocker 0, major 5, minor 10.**

## Findings (most severe first)

### XD-01 (major): The F4 evidence is near-tautological and incomplete, but is reported as «змінили рішення … у 100 %»

- **Where:**
  - p. 55, `chapters/ch2/s2-3.tex:68`: «Кожна така причина є вирішальною в межах правил: зміна лише цієї умови змінює рішення.»
  - p. 65, `chapters/ch2/s2-6.tex:32`: «Контрастні збурення F4 змінили рішення так, як сказано в поясненні, у 100,0 % випадків»;
  - p. 65, tab:sim-faithfulness and tab:sim-contrastive (`generated/sim_tables.tex`).
- **Evidence (a): what the check tests.** The check does not test whether the *decision* changes. It tests whether the *cited exclusion reason* stops being the reason (`scripts/sim/sim_metrics.py:153–199`):
  - `concept_mastered`: estimate set to θ/2, then `ok = reason != "concept_mastered"`;
  - `resolved_*`: status removed, then `ok = reason not in resolved_*`;
  - `not_current_concept`: current concept set to the task's concept, then `ok = reason != "not_current_concept"`.
  - `selector._exclusion_reason` (`Project/selector.py:328–367`) assigns the first true condition in a fixed priority list. Once that condition is made false, it can no longer be the reason. Most of the 438 437 «checks» are therefore true by construction of the code. They are useful regression tests, but they do not show that «зміна лише цієї умови змінює рішення».
- **Evidence (b): what the check leaves out.** Three observed reasons have no perturbation at all (`materials/data/sim/results.json` → `metrics.contrastive.by_reason`):
  - `another_in_progress`: 10 134 exclusions;
  - `later_in_concept`: 10 665;
  - `later_concept`: 3 227.
  - Together that is 24 026 of 462 463 exclusions seen (5.2 %). These reasons are exactly the «чому не інше завдання цієї теми?» cases a pupil meets most.
  - They are disclosed only in a LaTeX comment (`% Причини без визначеного збурення (не перевірялися): …`, end of `sim_tables.tex`), which is not visible in the PDF.
  - The table row «Контрастні збурення F4 для виключень рішень 100,0 % (438 437 з 438 437)» reads as complete coverage.
- **Recommendation:**
  - In 2.3 replace the sentence with: «Для причин із визначеним збуренням перевірено, що зміна лише названої умови усуває саме цю причину виключення (рішення щодо завдання може визначити інша причина).»
  - In 2.6 replace it with: «Для шести з дев’яти причин виключення збурення лише названої умови усунуло цю причину в 100,0 % перевірок; для причин another_in_progress, later_in_concept і later_concept (24 026 виключень, 5,2 %) збурень не визначено.»
  - Add that row, or a table note, to tab:sim-contrastive.
  - In s2-2 (F4, p. 48), qualify «змінює результат так, як сказано» to «усуває названу причину».

### XD-02 (major): Concrete counterexample to F4 in the pupil text: a lock with two prerequisites names only one

- **Where:**
  - p. 48, F4 definition (`s2-2.tex:51`);
  - the E2 pupil example on p. 51 (`s2-2.tex:99`) and fig:selector-decision (p. 56);
  - p. 55, `s2-3.tex:68`.
- **Evidence:**
  - `explain.reason_text` for `concept_locked` names only `d['missing'][0]` (`Project/explain.py:327–329`): «Спершу варто опанувати тему «X», бо «Y» спирається на неї.»
  - The curriculum's `list-filter-sum` has two prerequisites, `['list-iteration', 'accumulators']` (`Project/content/curriculum.json`).
  - **Reproduction** (scratch script `f4_multi.py`, calling `selector.select_next` and `explain.reason_text` directly):
    - Learner state: both prerequisites unmastered. The pupil text says «Спершу варто опанувати тему «Список і його елементи», бо «Відбір і підсумки» спирається на неї.»
    - After mastering only the named prerequisite, the task is still `concept_locked`, with `missing = ['accumulators']`.
  - The simulation counts this as «holds»: `sim_metrics.py:163–171` accepts a shrinking `missing` set. The teacher text lists all missing prerequisites.
  - So the pupil-facing contrastive reason is necessary but not sufficient. Under the thesis's own F4 («зміна лише цієї умови змінює результат так, як сказано»), it is not decisive.
- **Recommendation:**
  - **Code (preferred):** name all missing prerequisites in the pupil text, e.g. «Спершу варто опанувати теми «X» і «Z» …». There are at most two in the current content, so P-1/P-2 hold.
  - **Text (alternative):** state in 2.2/2.6 that for several missing prerequisites the pupil sees the first, and that F4 is checked as «бракуючих передумов стає менше».

### XD-03 (major): Clause (б) «відхилятиме» does not match the implementation, yet the conclusions say it held

- **Where:**
  - p. 15, `intro.tex:51`: «б) відповіді тьютора з посиланнями на відсутні в пакеті доказів дані система відхилятиме»;
  - p. 87, `conclusions.tex:34`: «Пункт (а) … справдився в тестах і симуляції, а пункт (б) – лише з імітованими відповідями».
- **Evidence:**
  - `Project/ai_tutor.py:416–430` replaces a reply only when **every** cited id is invalid (`data["used_evidence"] and not valid`).
  - A reply that mixes valid and invalid ids is shown to the pupil with flag `invalid_refs` and the label «Частину посилань тьютора не підтверджено» (`tests/test_ai_tutor.py:340–353`).
  - A reply with **no** references is shown with flag `no_refs` (`test_ai_tutor.py:406–409`).
  - The appendix table discloses this correctly (p. 140, tab:guards: «частина id не існує; список порожній → мітка для учня»), and so does 2.4 (p. 58: «відхилено або позначено»). The claims ledger's C4 also says «відхиляються або позначаються».
  - The framing spec's falsifier for (б) is only «a mocked reply with an invalid reference passes unmarked» (`docs/specs/thesis-framing.md:159`).
  - The printed clause and the conclusion therefore claim more than the tests confirm.
- **Recommendation:** whatever the heading becomes (Гіпотеза), reword (б) to: «відповіді тьютора, усі посилання яких відсутні в пакеті доказів, система відхилятиме, а відповіді з частково непідтвердженими або відсутніми посиланнями позначатиме». In ВИСНОВКИ keep «лише з імітованими відповідями».

### XD-04 (major): Same-model self-preference is named but not weighted: the materials' author model is half the panel and rates highest

- **Where:**
  - p. 76, `s3-2.tex:47` («Пропозиції готували й за допомогою моделей Claude …»);
  - p. 83, tab:limitations, row «Симульована панель» (`s3-3.tex:58`): no self-preference entry;
  - p. 197, CREDES item 5.
- **Evidence:**
  - The items and packets were drafted by `claude-opus-5-5` (`docs/logs/ai-use/delphi-items.jsonl`, `delphi-a1-fixes.jsonl`). So were the specs and the system they describe.
  - By DEV-01, Opus has **6 of 12** panelists, all running `claude-opus-5-5` (`materials/delphi/requested-panel.json`; run-log audits).
  - The Opus arms give the highest share of 4–5 ratings in R1: Opus 92.7 % and Opus (max) 96.7 %, against Haiku 86.2 % and Sonnet 89.4 % (tab:delphi-tiers, p. 211).
  - **My descriptive check** (scratch `tiers.py`; N = 6 is below the pre-registered minimum of 9, so this is description only, not a protocol result): applied to the six non-Opus panelists, the consensus rule holds for 33 of 41 R1 items; applied to the six Opus panelists, for 39 of 41 (whole panel: 38 of 41).
  - This is the threat the cited source describes (panickssery2024: self-recognition drives self-preference). Yet the limitations table, which the conclusions point readers to, omits it.
- **Recommendation:**
  - Add a row to tab:limitations, e.g. «Самоперевага: пакети й пункти готував агент на моделі claude-opus-5-5, а ця сама модель становить 6 із 12 учасників; варіанти Opus дали найвищу частку оцінок 4–5 (табл. Л.8); вплив на кількість консенсусних пунктів не оцінено (за N < 9 класифікація не передбачена)».
  - In 3.2 make the clause explicit: «пакети готував агент на тій самій моделі (Opus), що й половина учасників».

### XD-05 (major): «Попередньо зареєстрований» cannot be independently verified once the commit hashes go

- **Where:**
  - p. 76, `s3-2.tex:29` («Протокол зафіксовано в репозиторії 27.11.2026 (коміт 844da06) до запуску будь-якого учасника»);
  - the same term appears in the abstract (p. 3), clause (в) (p. 15), the novelty statement («попередня реєстрація протоколу»), tab:delphi-criteria, 3.3, and both sets of conclusions.
- **Evidence:**
  - The coordinator states that the public repository will be a fresh single commit, so the private commit hashes are being removed.
  - There is no third-party time-stamped registry (no OSF or similar record anywhere in `docs/specs/delphi-protocol.md` or `materials/delphi/`).
  - The ordering «protocol → A1 → R1» is then attested only by the author's own records (run-log timestamps, `R1-inputs.sha256`). Those cannot be checked by a reader.
  - In the methods literature, «pre-registered» normally implies an external, time-stamped record.
- **Recommendation:**
  - Keep the substance but label its verifiability, e.g. in 3.2: «Протокол і критерії зафіксовано до запуску будь-якого учасника в журналі змін приватного репозиторію автора (27.11.2026), а поправку A1 – до першого раунду (30.11.2026); незалежної позначки часу (реєстру) немає, тож послідовність засвідчують лише записи дослідження, оприлюднені разом з даними.»
  - Use «зафіксовані заздалегідь критерії» wherever «попередньо зареєстровані» would imply an external registry. At minimum, add the qualifier once in 3.2 and once in tab:limitations («Процедура»).
  - Optionally, deposit the protocol, A1 and the input hashes with a dated public service now. That would not be retroactive, but it timestamps the analysis files.

### XD-06 (minor): The E4 replay is not exact for outputs or errors over 2000 characters, so F3 for E4 is conditional

- **Where:**
  - p. 47, tab:explanation-model (E4: «F1–F3 для процедури»);
  - p. 49, `s2-2.tex:58–59` («Той самий шлях обслуговує перевірку розв’язку … і перегляд учителем рішення на момент будь-якої попередньої спроби»).
- **Evidence:**
  - `/api/check` diagnoses the untruncated browser results (up to `MAX_OUTPUT = 4000`; `Project/app.py:43, 690, 715–738`).
  - The stored attempt keeps 2000 characters per test (`db.py:477–492`), and the teacher's replay `attempt_diagnoses` (`app.py:429–437`) re-diagnoses the stored text.
  - **Reproduction** (scratch script `e4_trunc.py`, calling `misconceptions.diagnose` directly):
    - a 2484-character traceback gives `M-RUN-01 exception='RecursionError'` on the full text, but `exception=None` after truncation;
    - an off-by-one output of about 2300 characters gives `diff_class missing_lines, line 599` in full, but `line 528` after truncation.
  - So the teacher can see a different diagnosis from the one the pupil was shown.
- **Recommendation:** either store `MAX_OUTPUT` characters, or diagnose the truncated results in `/api/check` as well. Otherwise add to 2.2: «відтворення E4 точне для виводів до 2000 символів на тест».

### XD-07 (minor): The E1 pupil «чому не» drops the counterfactual's conditions and can contradict E3 on the same panel

- **Where:** p. 51, tab:audience-rules, row «Чому не» («Ще не «Опановано»: потрібно розв’язати ще 1 завдання.»); `Project/explain.py:229–235`.
- **Evidence:**
  - The E1 text omits «кожне — не більше ніж за 3 спроби». A task solved after three failed attempts is already an `obs_incorrect` (`student_model.py:205–211`), and E3 states this condition (`explain.py:300–301`).
  - When `pool_short` is true, E1 still says «потрібно розв’язати ще k завдань» while E3 on the same panel says «Завдань у цій темі може не вистачити». The thesis's own example (p. 84, tab:limitations: k = 3 with two tasks left) is such a case.
- **Recommendation:** reuse the E3 wording and the `pool_short` branch in the E1 `why_not` component, or state in 2.2 that the pupil's E1 «чому не» is a simplified form of E3.

### XD-08 (minor): The «рівень підказки» check verifies the model's self-declared level, not the content

- **Where:** p. 59, `s2-4.tex:48` («сервер перевіряє існування посилань, рівень підказки й запобіжник»); p. 140, tab:guards, row «рівень підказки».
- **Evidence:** `ai_tutor.py:425` compares `data["hint_level"]`, the integer the LLM reports about itself, with `guards.allowed_hint_level`. Nothing checks that the reply's content matches that ladder level. A level-4 plan labelled `hint_level: 1` passes, unless the code-length or solution guard happens to catch it.
- **Recommendation:** write «заявлений моделлю рівень підказки» in 2.4 and tab:guards. Add to tab:limitations («Тьютор і дані») that the hint level is self-reported.

### XD-09 (minor): Conformity indices are quoted without their bases, and the control is not like-for-like

- **Where:**
  - p. 85, `ch3/conclusions.tex:16`, and p. 88, `conclusions.tex:43`: «індекс … після зворотного зв’язку становив 1,00, а без нього – 0,00».
  - p. 81, `s3-3.tex:30`, gives no base for the 1,00 either.
- **Evidence:**
  - The 1,00 rests on **3 changed ratings out of 152** and the 0,00 on 15 out of 164 (p. 209, fig. Л.5; `analysis/track-A-summary.json → secondary`).
  - The change rate is lower *with* feedback (all panelists 4.2 %; retest panelists 2.0 %) than without it (9.1 %).
  - R1-RT is not only «без зворотного зв’язку». Unlike R2, it also does not show the panelist their own previous rating, which plausibly anchors R2.
  - The conclusion «слабший доказ» is conservative and acceptable. The numbers as quoted overstate their precision.
- **Recommendation:** in both conclusions write «… 1,00 (3 зміни з 152), без нього – 0,00 (15 із 164)». In 3.3 add one clause: «у R2 учасник бачив і власну попередню оцінку, тож порівняння з R1-RT описове».

### XD-10 (minor): Leakage channels are under-reported compared with the protocol

- **Where:** p. 79, `s3-2.tex:92`, and p. 83, tab:limitations (`s3-3.tex:60`): «Залишковий канал витоку – назва робочого каталогу».
- **Evidence:**
  - Protocol §8.8 (`docs/specs/delphi-protocol.md:748–760`) lists the git-status snapshot that custom subagents receive. It carries the branch, the git user name, changed file names and the five most recent commit subjects. The residual it names is «the git user name and file names are visible».
  - The run log records that the batches started at subjects such as «Delphi R1: inputs frozen» (`run-log.md:110, 135`), and the S0 leakage scan found «CLAUDE.md» from the git-status file list (`run-log.md:58`).
- **Recommendation:** «Залишкові канали витоку – назва робочого каталогу та знімок стану репозиторію (ім’я користувача git, назви файлів, теми п’яти останніх комітів, перевірені на відсутність результатів і пунктів)».

### XD-11 (minor): The abstracts report only the positive consensus counts

- **Where:** p. 3 (анотація) and p. 4 (abstract).
- **Evidence:** both give «38 із 41 … 47 із 49» but not that the student-model parameters and the mastery threshold (P4.2, P4.4) stayed «стабільна відсутність консенсусу», so P4 is not «підтримана». This is the one substantive negative result of the panel. The conclusions report it.
- **Recommendation:** add about eight words to each, e.g. «… крім апріорних параметрів моделі учня й порогу опанування (стабільна відсутність консенсусу)» / «… except the learner-model priors and mastery threshold (stable non-consensus)».

### XD-12 (minor): «Замінник якості пояснення» invites the Doshi-Velez & Kim objection

- **Where:** p. 63, `s2-6.tex:9` («використовує формальне означення як замінник якості пояснення»).
- **Evidence:**
  - Tab:xai-evaluation (p. 32, `s1-3.tex:85`) itself states the source's condition: functional evaluation is appropriate «коли клас моделей уже валідовано». That condition is not shown for pupil-facing BKT/selector explanations.
  - The thesis's real claim is narrower: F1–F4 operationalise *faithfulness*, which Jacovi & Goldberg say must be assessed without human judgement.
- **Recommendation:** «… використовує формальні властивості F1–F4 як означення вірності (а не якості пояснення для учня); умова джерела про валідований клас моделей для цих пояснень не виконана, тож висновки стосуються лише вірності».

### XD-13 (minor): The main text omits the magnitude of the simulation's coverage and policy results

- **Where:** pp. 64–66, `s2-6.tex:25–44`; numbers only in tab:sim-policies (p. 155).
- **Evidence:**
  - Only 945 of 2200 learner–concept pairs had any observation (`results.json → metrics.label_stability`).
  - In the policy comparison, 132 of 200 adaptive sessions end at R-3 without a review task. Per `selector.py:247–254` this happens only in a concept without prerequisites, i.e. the first concept.
  - 145 of 200 synthetic learners never leave the first concept, and 0.05 of topics are mastered by estimate, against 0.37 for the fixed order.
  - The text's reading («описує правила зупинки й розмір пулу завдань») is correct. But the reader of the main text cannot see that STUCK_N = 5 with G ≈ 0.2 stops most synthetic learners in the very first concept, or that the decision records over-represent early-curriculum states.
- **Recommendation:** add two sentences to 2.6 with these numbers, and add «R-3 у першій темі веде лише до вчителя» to tab:limitations («Модель учня» / «Тьютор і дані»).

### XD-14 (minor): The faithfulness guarantee for E3 and E4 is stated inconsistently

- **Where:** p. 47, tab:explanation-model (E3: «точне в межах моделі учня (умовне твердження)»; E4: «F1–F3 для процедури») against p. 52, `s2-2.tex:117` («точність пояснення»: властивості F1–F4 для E1–E4).
- **Recommendation:** write «F1–F4 для E1–E2, F1–F3 і умовна точність у межах моделі для E3, F1–F3 для процедури E4».

### XD-15 (minor): The sensitivity table hides an invalid grid value

- **Where:** p. 154, tab:sim-sensitivity, row P(L0) («0,20, 0,30, 0,40»).
- **Evidence:** the grid also contained P(L0) = 0,10, which is invalid because 0,10 < L* = 4/35 ≈ 0,114 (`results.json → extras.sensitivity.one_at_a_time`, `"valid": false`). Only the full-grid count «144 допустимих із 192» mentions invalid cells, and only in a comment.
- **Recommendation:** list 0,10 with «недопустиме (P(L0) ≤ L*)». This also shows readers that the C-4 invariant constrains plausible priors.

## Checks that passed (no finding)

**XAI framing**
- F1 holds structurally: `explain.py` imports only `json`, `re`, `dataclasses` and `typing` (lines 13–16).
- F2 holds structurally: `/api/check` builds E1, E2 and E3 from `build_state(user, attempt_id)`, the same call whose decision is returned (`app.py:731–743`).
- Nothing derived is stored.
- E5 is never called faithful.
- The E0 invariants are checked at startup (`app.py:34`, `BKTParams.validate`).

**Literature use**
- jacovi2020, rudin2019, turpin2023 and phillips2021 are used correctly.
- agarwal2024's contrary position is quoted honestly and rebutted as the author's opinion (p. 31).

**BKT**
- The equations (1)–(3) match `student_model.py:154–169`.
- The parameters are labelled as assumptions. The sources for G and θ check out; S = 0,10 is the source's upper bound.

**Delphi**
- The criteria in tab:delphi-criteria equal protocol §11.2–§11.6 (consensus, rejection, minimum N, stability ≤ 0,15, quadratic κ, the sentinel flag of 2 of 3 rated ≥ 4).
- The stop rules match §10.5.
- Clause (в) is judged on both R1 and the final round (§11.8), and 3.3, the chapter 3 conclusions and ВИСНОВКИ agree on it: not met for P4.2 and P4.4, P6.3 only «після зворотного зв’язку», P4 not «підтримана».
- DEV-01…DEV-11 are all in tab:delphi-deviations (pp. 190–192), with honest impact statements.
- Interpretations A-01…A-37 are listed (tab:delphi-interpretations).
- The post-hoc R2→R3 conformity index is labelled «не передбачено протоколом заздалегідь».
- No passage drifts into treating the panel as human experts or as evidence of learning effects.

**Verification runs**
- `python -m pytest -q` in `Project/`: 518 passed, 2 skipped, which matches `\TestsProjectPassed`/`\TestsProjectSkipped`.
- `simulate_learners.py --seed 42 --learners 200 --check`: «OK: файли збігаються з перегенерованими», exit 0.
- `analyze.py --track A --check`: exit 0.

## Numbers recomputed (all match)

| Quantity (page) | Thesis | Recomputed | Match |
|---|---|---|---|
| BKT worked example, s2-3 (p. 55) | 0,2000 → 0,5765 → 0,8737 → 0,5173; Δᵉᵛ = −0,4100; Δᵗʳ = 0,0536; k = 2; 0,9649 after two more | same, computed independently from equations (1)–(3) | yes |
| L* (p. 54) | 4/35 | 0,114286 = 4/35 | yes |
| E1 example, tab:audience-rules (p. 51) | P(L) = 0,87; Δ = +0,38 for the first solved task; k = 1 | 0,8737; +0,3765 (second step +0,2972); k = 1 | yes |
| k(P(L0)) and start of the «Майже вдається» band (p. 154) | 3; 0,79 | 3; 0,790698 | yes |
| Delphi R1 consensus and W (p. 81) | 38 of 41; W = 0,63; χ²(40) = 303,81 | 38/41; W = 0,6329; χ² = 303,81 (ties-corrected, from the raw `R1/responses/*.json`, sentinels P3.4, P5.2, P7.5 excluded) | yes |
| Delphi R2 and R3 | 47 of 49, W = 0,67; 13 of 13, W = 0,58 | 47/49, W = 0,6727, χ² = 387,49; 13/13, W = 0,5788, χ² = 83,35 | yes |
| P4.2, P4.4, P6.3 in R1 | no consensus | 4–5 share 0,33, 0,50, 0,67 | yes |
| Retest κ_w (p. 208) | 0,82 (0,69–1,00); exact 0,91; ±1 1,00 | pooled 0,8210; P01 0,6917, P06 1,0000, P08 0,7515, P11 0,8472; 0,909; 1,000 | yes |
| Stability R1→R2 (p. 81) | P2.6, P6.4 unstable | S = 0,1667 each (> 0,15); P4.2 S = 0,083, P4.4 S = 0 (stable) | yes |
| Conformity R1→R2 | 0,58 (19 of 456); control 0,00 (15 of 164) | (15 − 4)/19 = 0,579; (7 − 7)/15 = 0 | yes |

The recomputation scripts are in the reviewer's scratch directory (`recompute.py`, `tiers.py`, `f4_multi.py`, `e4_trunc.py`). They are not part of the repository.
