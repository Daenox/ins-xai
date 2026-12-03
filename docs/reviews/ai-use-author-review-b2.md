# AI-use log: review guide for the 29 open entries (Sitting B2, 2026-12-03)

Prepared by the agent ai-review-guide-b2 (claude-opus-5-5, high) for Харченко О. Є., at the main session's request,
after T9 (chapter edits), the R1 code lane and T10 (citation locators). The guide only helps you check the entries; it
approves nothing. Approvals are recorded only by the main session, only from your own answers, with
`python scripts/logs/author_review.py approve --package <ID> | --entry <ID> … --basis "«<your answer>», <date>"`.

**State when written:** 357 entries in the log, 328 approved, **29 open**
(`PYTHONUTF8=1 python scripts/logs/author_review.py status`). This guide covers all 29. Two more lines will be open
when you sit: this guide's own line (`ai-review-guide-b2:1`, §6) and the T11 layout line of the agent layout-qa-t11,
which is still running. Main adds the T11 line when that agent finishes.

**What an approval means** (as in Sittings A and B1): the log line says correctly what the AI produced and from which
inputs; you checked the artefact as described below; you take responsibility for it as it is used in the thesis (KDPU
AI policy п. 1.7, 6.6). An approval is tied to the sha256 of the log line, not to the current file. A later change gets
its own new line, so this approval stays valid.

**Verdicts:** **Ready**: nothing open. **Your look at …**: one point only you can judge. You may still approve.

**How the text entries are grouped.** Fourteen of the open entries are drafts from 2026-12-02 morning (writers and
main's review fixes) that Sitting A held back «until T9». T9 has now rewritten those passages, and the T9 lines are
open too. So each theme lists **all** entries that produced a part of the thesis. The «Wordings to read» list then
gives the passages of the **final** text (HEAD `a072a13`) that you must read and own. You do not need to reread whole
chapters. Line numbers are those of `a072a13`; the T11 layout pass may move floats, but it does not reword text.
To see a diff: `git show <sha> -- <file>`.

**Commit field.** All 29 lines have an empty `commit` field (the commit did not exist when the line was written). The
commits below were found with `git blame` on the log files and checked against `git log`.

---

## 1. Вступ, анотація/abstract, ВИСНОВКИ and the chapter conclusions (7 entries)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `writer-conclusions:1` (text, opus/xhigh; 4e2522e) | First draft of ВИСНОВКИ (`chapters/conclusions.tex`): one item per research task, numbers only from macros. | Reviewed by review-final-summaries (findings F1–F11, approved in Sitting A); fixes applied as `main:90`, `main:91`; rewritten in T9a. | Ready |
| `writer-abstracts:1` (text, opus/high; a25a970) | First drafts of the анотація and the abstract (`front/abstract-uk.tex`, `abstract-en.tex`). | Same review (F1–F11); `main:90`, `main:91`; rewritten in T9a. | Ready |
| `writer-ch3-concl:1` (text, opus/high; 938584e) | First draft of «Висновки до розділу 3». | Main corrected it (`main:87`); rewritten in T9a. | Ready |
| `main:87` (text, main; 938584e) | Chapter 3 conclusions: the conformity-index sentence reworded so the index reads as panel-wide (3.3 l.31), not as belonging to one item. | Main checked it against 3.3. | Ready |
| `main:90` (text, main; a25a970) | анотація methods line «аналіз джерел»; ВИСНОВКИ item 8: the P4.N1 wording aligned with 3.3. | Main checked it against 3.3 and D49. | Ready |
| `main:91` (text, main; d710183) | English title `\thesistitleen` (your answer D50); title macro in the abstract; «учням» in chapter 1 conclusions (F9); replacements F1–F10 applied. | From the review report F1–F10 and your answer D50. | Ready |
| `writer-summaries:1` (text, opus/xhigh; 07d4e19 first pass, 07f3719) | T9a: Вступ, ВИСНОВКИ, the three chapter conclusions, анотація and abstract revised for your items 4–8 («Гіпотеза дослідження», new intro components, «Внесок інших осіб» deleted, own-contribution paragraph), Gate R1 answers D54 (1)–(5), (7), and R1-001, -002, -004, -005, -006, -008, -013, -014, -015, -017, -024, -029, -040. Second pass: the real Gemini run 2 through the `\LlmRun…` macros. | Five scratch builds (анотація and abstract each 1 page); `check_thesis --section` exit 0 for all 7 sections; the `\cite` commands and `% src` markers of the Вступ are unchanged (17 of 17); word diffs against 7fd8f17 (`docs/state/writer-summaries.md`). Main read the report and committed 07f3719. | **Your look at** clause (б), the main-text length and two wordings (§7, points 1, 2, 6, 7). |

**Wordings to read (theme 1).** These are the claims you must own. Numbers are macros and print in the PDF.

1. **Гіпотеза дослідження**, `my_thesis/chapters/intro.tex:50–56`. Read the whole block. The clause (б) is at l.53:
   «б)~відповіді тьютора, усі посилання яких відсутні в пакеті доказів, система відхилятиме, а відповіді з частково
   непідтвердженими посиланнями позначатиме;». See §7 point 2. The status sentence at l.55 is
   «Пункти (а) і (б) є властивостями програмного забезпечення: їх перевіряють автоматизовані тести, пункт (а)~– ще й
   симуляція синтетичних учнів, а пункт (б)~– прогін тьютора зі справжньою LLM; пункт (в) є оцінкою симульованої панелі.»
   See §7 point 3.
2. **Methods line** with the qualifier you chose in D54 (3), `intro.tex:63`: «попередньо зареєстрована (внутрішня
   реєстрація, без зовнішнього реєстру) симульована дельфійська експертиза, яка не є опитуванням людей».
3. **Наукова новизна**, `intro.tex:65–66` (R1-005, D54 (5)): «обґрунтовано методику використання ІНС з пояснюваними
   рішеннями …, у якій пояснення рішень системи є об’єктами навчання …; дістала подальшого розвитку модель пояснень
   рішень ІНС …, яку доповнено виміром гарантії вірності пояснення …; обґрунтовано критерії вибору тем …». The
   writer's report asks for your explicit approval of this novelty claim.
4. **Практичне значення**, `intro.tex:68` (R1-004): «… прототип …, який після забезпечення умов розгортання (обмеження
   спроб входу, HTTPS) і пілотної перевірки можуть використовувати вчителі інформатики …». The Delphi toolkit is now
   named here, not under novelty.
5. **Repository sentence**, `intro.tex:69`: «Програмний код системи, скрипти, дані й матеріали дослідження
   оприлюднено у відкритому репозиторії \thesisrepo.» See §7 point 6.
6. **Особистий внесок здобувача**, `intro.tex:76–80` (R1-001, your four clauses of D54 (1)). Only you can confirm
   these facts about your own work: «постановка проблеми, мети й завдань дослідження; ухвалення ключових проєктних і
   методологічних рішень …; перевірка кожного створеного з допомогою ШІ результату …; остаточна редакція тексту»,
   and «Моделі Claude використано як інструмент для генерування чернеток тексту, коду й специфікацій під контролем
   автора».
7. **ВИСНОВКИ**, `my_thesis/chapters/conclusions.tex`:
   - l.31, item 5 repeats clause (б): «відповіді, усі посилання яких відсутні в пакеті, відхиляє, а з частково
     непідтвердженими посиланнями~– позначає; кожну відповідь марковано як згенеровану ШІ» (§7 point 2);
   - l.37: «Пункти (а) і (б) гіпотези як властивості програмного забезпечення справдилися: пункт (а)~– у тестах і
     симуляції, пункт (б)~– у тестах з імітованими відповідями моделі.»;
   - l.38–39, the real-model run: \LlmRunShown{} = 22 of 24 shown with the AI label, 1 with an extra label
     («через посилання поза пакетом доказів»), 1 replaced («через заявлений моделлю завищений рівень підказки»),
     «прогалини, які виявили прогони, усунуто посиленням перевірок»; «Прогін малий і лише описовий, а заземлена
     відповідь не гарантує вірності пояснення»;
   - l.46–48, clause (в) with the qualifier «(внутрішньо, без зовнішнього реєстру)», the P4 non-consensus and the
     conformity indices with their counts (0,58: 19 of 456; control 0,00: 15 of 164);
   - l.53–58: limitations and further work, including «керований учителем вимикач LLM-тьютора для класу» (R1-024,
     D54 (7)).
8. **Chapter conclusions:** `ch2/conclusions.tex:16` (clause (б) a third time, plus «а відхилену відповідь замінює
   тьютор на правилах»); `ch3/conclusions.tex:13` (qualifier) and `:17` (conformity counts).
9. **анотація** `front/abstract-uk.tex:19`: «Прототип «ІНС з XAI» для вчителів інформатики пройшов \TestsProjectPassed{}
   із \TestCount{} тестів» prints «552 із 556». The 4 not passed are **skipped** live-LLM tests, not failures; the
   abstract does not say so, while the English abstract (l.20) does: «(4 skipped, 0 failed)». See §7 point 7.
   Also l.21, novelty: «обґрунтовано методику з поясненнями як об’єктами навчання й критерії вибору тем, розвинуто
   модель пояснень».

## 2. Chapter 3 and the Delphi appendices К, Л (6 entries)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `writer-s3-3:1` (text, opus/xhigh; 3ced949) | First draft of 3.3: results of the simulated Delphi, discussion, `tab:limitations`. Every statistic is a macro or a generated table. | Reviewed by review-final-sections (16 findings; approved in Sitting A); fixes in `main:84`; rewritten in T9b. | Ready |
| `writer-ch3-fixes:1` (text, opus/high; a0830c8) | Delphi stub sentences closed in 3.1 (P6 paragraph) and 3.2 (proposals, P8 «не оцінювалася», Track B not run, model IDs); fig. `delphi-design`; TT-20 marker in app-lessons. | Same review; rewritten in T9b. | Ready |
| `writer-app-delphi:1` (text, opus/high; a0830c8) | Text of appendices К (`app-delphi.tex`) and Л (`app-delphi-results.tex`) around the generated tables and figures. | Same review; fixes in `main:84`; T9b edits. | Ready |
| `main:84` (text, main; 938584e) | Review fixes F-01…F-16: 3.3 (clause (в), TT-2/TT-7 facts, DEV-08 wording, nobrega2025 wording, Kendall W, two redundancies); К (A-36 row, range A-01…A-36, «симульованої експертизи»); Л (TT-14/A-36, sentinel sentence, retest panels); 2.1 (Bondarenko lists); 2.3 (P4 R1 count). | Each fix follows a finding of review-final-sections. | Ready |
| `writer-ch3-t9b:1` (text, opus/high; 7c3e0de) | T9b: 3.1, 3.2, 3.3, К and app-lessons revised for item 17 (no commit references), item 7 («гіпотеза»), R1-003, -005, -008, -011, -016, -022, -024, -028, -040, -041, -042; A-38 disclosed in К (check C15); the 163 pt overfull path in К fixed. Л unchanged. | Build 225 pp. with 0 overfull boxes; draft checks C01, C05, C15, C17 pass (`docs/state/writer-ch3.md`). Main read the diff and verified: «синтетичні учні» per the llm-samples README; packets made by claude-opus-5-5 per the delphi-items and delphi-a1-fixes logs; N_valid ≥ 9 per protocol §11; the Opus tiers have the highest share of 4–5 in td10 (`docs/state/author-revisions.md`). | **Your look at** two wordings (below) and §7 point 8. |
| `main:103` (text-edit, main; 71bf24c) | CREDES row 5 in К (`app-delphi.tex:199`): the self-preference of evaluators on `claude-opus-5-5`, the model that prepared the packets (was «одного постачальника»). | Main checked the model against the AI-use logs `delphi-items.jsonl`, `delphi-a1-fixes.jsonl`. | Ready |

**Wordings to read (theme 2).**

1. `ch3/s3-1.tex:9`, new sentence (R1-003): «Режим LLM-тьютора запущено й зі справжньою моделлю \LlmRunModels{} …;
   цей прогін описовий і не оцінює навчання». `s3-1.tex:118` (R1-016): the P6 results are no longer given in 3.1,
   only a forward reference to 3.3.
2. `ch3/s3-2.tex:16` (R1-005): «… і протокол роботи виконує ці стандартні вимоги». The Delphi is no longer claimed as
   novel.
3. `s3-2.tex:29` (D54 (3), item 17): «Протокол зафіксовано 27.11.2026, до запуску будь-якого учасника (попередня
   реєстрація внутрішня, без зовнішнього реєстру) …». The commit hash 844da06 was removed.
4. `s3-2.tex:47` (R1-011): «Пакети й пункти готував агент на тій самій моделі \texttt{claude-opus-5-5}, на якій працює
   половина учасників (шість учасників із варіантами Opus), тож самоперевага оцінювачів є обмеженням …»; the same
   point appears as the new row «Самоперевага» of `tab:limitations` (`s3-3.tex:64`): «варіанти Opus дали найвищу
   частку оцінок 4–5 …; вплив на кількість пунктів із консенсусом не оцінено …».
5. `s3-2.tex:97` (R1-028): «Залишкові канали витоку~– назва робочого каталогу …, і знімок стану файлів проєкту
   (зокрема перелік змінених файлів), який середовище агента автоматично додає до контексту учасника.» The same
   sentence is in the row «Процедура» (`s3-3.tex:66`). This new admission is about the Delphi procedure. It should be
   true to your knowledge of how the panel ran.
6. `s3-3.tex:41–44` (clause (в), item 7): «консенсусу доцільності за попередньо зареєстрованими критеріями досягнуто
   щодо більшості пунктів і в першому, і в останньому раунді»; «для них пункт (в) не справдився, а пропозиція P4 не є
   «підтриманою»».
7. `s3-3.tex:48`: «Не є незалежними й \delphiRecordsPanelSize{} оцінок учасників: коли та сама модель створює й
   оцінює тексти, нейтральність оцінювача сумнівна …».
8. К: `app-delphi.tex:179` (A-38 row, format-only changes) and `:199` (CREDES row 5, `main:103`).

## 3. Chapters 1–2 and their appendices, including the real Gemini example in appendix Д (5 entries)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `editor-ch2-final:1` (text, opus/high; c2e187a) | Delphi statements and TT markers in 2.1, 2.3, 2.5, 2.6 and a TT-6 marker in Б. | Reviewed by review-final-sections (approved in Sitting A). T9c then replaced the Delphi results in 2.1 and 2.3 with forward references (R1-016). What is left of this entry: TT-5/TT-6 (`s2-1.tex:44`, `:68`), the F-P2-1 disclosure (`s2-1.tex:73`), TT-23 (`s2-5.tex:61`), TT-14 (`s2-6.tex:42`). | Ready |
| `main:86` (text, main; 938584e) | 4 of the 7 proposed citations added: ec2026 and bull2010 (1.4), hines2024 (2.4), black1998 (3.1); 19 uncited sources retired with reasons in their `meta.json`; bibliography regenerated. | All four keys are cited and have `"verified": true` in `meta.json` (checked again for this guide). bib-c02 was approved in Sitting A. | Ready |
| `main:89` (text, main; 938584e) | Ж.4 and 2.6: «передає рішення вчителеві» replaced by the selector's actual stop behaviour (R-3, R-END); the fixed-order returns stated. | Checked against `Project/selector.py`. T9c later added the R-3 counts (`s2-6.tex:43–45`). | Ready |
| `main:100` (text-edit, main; dec58bd) | `s2-6.tex:14` and `ch2/conclusions.tex:19`: at that time 6 tests were skipped, 2 browser end-to-end and 4 real-LLM tests, and the text named both kinds. | From the `gen_test_summary` run. **Superseded:** after the code lane (R1-021) the browser tests run in the summary (2 of 2 passed), and T9c rewrote both sentences («пропущено 4 (тести зі справжньою LLM …)»). The line was correct when written. | Ready |
| `writer-ch12-t9c:1` (text, opus/high; 972342b) | T9c: chapters 1–2 and the appendices Д, Е (code), Ж, публікації and Б revised for items 5, 14, 24 (lists «1)», blank lines after lists) and R1-003, -009, -010, -016, -018, -019, -020, -021, -022, -025, -026, -027, -030, -031, -032, -034, -041, -043. New: the real-run passages in 2.4 (runs 1–2, gaps F-A, F-B, F-C, the offline replay), a real E5 example in Д (`tab:expl-llm`), and the code-lane facts (F4, test summary, label stability, R-3 counts). The ВИСНОВКИ test-count sentence. | Three builds; the final one 227 pp., 0 errors, 0 undefined references, 0 overfull boxes; draft checks pass except C12, C14, C16 warnings. Source wording checked in the PDFs: jacovi2020 p. 4199, radakovic2024 pp. 53, 57, kohn2019 p. 529, altadmri2015 p. 522 (`docs/state/writer-ch12.md`). Main verified the 2.4 run passage against D55/D58 and the replay file, the Д example against run 2 line 35, and read the diffs of 2.1–2.3, 2.6 and the ch. 2 conclusions (`docs/state/author-revisions.md`). | **Your look at** the quoted Gemini reply (§7 point 4) and the F4 hedge (below). |

**Wordings to read (theme 3).**

1. `ch2/s2-2.tex:51`, the definition of F4, **a changed hedge** (R1-009): «причина, названа в контрастивному чи
   контрфактичному твердженні, вирішальна, тобто зміна лише цієї умови усуває названу причину або дає названий у
   твердженні результат.» Before T9c it read «зміна лише цієї умови змінює результат так, як сказано». Now it is
   enough that the named reason disappears, «хоча рішення щодо завдання може визначити інша причина» (`s2-3.tex:70`). The simulation qualifier
   matches: `s2-6.tex:32`, «для 3 із 9 причин, що траплялися (24 026 із 462 463 виключень, 5,2 %), збурення не
   визначено, тож їх не перевіряли». The same qualifier is in `conclusions.tex:36` (`main:106`).
2. `s2-3.tex:69` (R1-010, matches the code change): «Для заблокованої теми текст для учня називає всі передумови,
   яких бракує, у порядку програми.»
3. `s2-4.tex:35` (correctly states what the code does): «… а відповідь з частково неіснуючими або відсутніми
   посиланнями показують з додатковою міткою.» Compare clause (б), §7 point 2.
4. `s2-4.tex:39–43`, both real runs. Run 1: 19 of 24 shown, 5 model failures, two gaps (code without a fence,
   `code:L2` unchecked). Run 2: 22 shown, 1 with an extra label, 1 replaced, a third gap («однорядковий код,
   розділений «;» усередині речення»). Then «Прогалини усунуто посиленням перевірок (спершу тестом)», the replay blocks
   2 then-shown replies with 0 other changes, and «ці малі описові прогони не свідчать ні про якість відповідей для
   навчання, ні про їхню вірність.»
5. `s2-6.tex:9` (R1-030): F1–F4 «слугують у ньому означенням вірності, а не якості пояснення для учня, бо одну з умов
   доречності такого оцінювання (уже валідований клас моделей …) не виконано».
6. `s2-6.tex:34` (R1-031): label stability is measured only on 945 of 2200 pupil–concept pairs (42,9 %) that have at
   least one counted observation.
7. `s2-6.tex:43–45` (R1-031), **a new result you should know**: 132 of the 200 adaptive sessions ended with rule
   R-3, all 132 in the first topic, «де повторювати нічого й селектор лише передає учня вчителеві»; 145 of 200
   pupils of the adaptive session tried only one concept, «тож порівняння описує правила зупинки й розмір пулу
   завдань, а не якість вибору».
8. `ch1/s1-1.tex:76` (R1-034): radakovic2024 «логічні помилки в умовах циклів були однією з двох найпоширеніших
   категорій (30\% учнів)», `[с.~47, 50, 54, 57]`. The p. 57 ranking is checked in the stored PDF (PDF p. 11: «the
   biggest occurrence of errors has incorrect syntax, and second are logical errors in loop conditions»).
9. `ch1/s1-3.tex:46` (R1-034): jacovi2020 now carries its legal context: «там, де вірність пояснення має юридичні
   наслідки, правдоподібне, але невірне пояснення автори вважають, можливо, найгіршим сценарієм» (checked: PDF p. 2 =
   p. 4199, «may be the worst-case scenario»).
10. Д: `app-explanations.tex:197`, the `tab:guards` row «частина id не існує; список порожній → мітка для учня»
    (correct for the code); `:209–227`, the real E5 example (§7 point 4).
11. The title of the publications appendix (R1-019): «Публікації здобувача, результати яких використано в роботі».

## 4. Code: the R1 code lane (1 entry)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `r1-code-lane:1` (code, opus/high; 13bdc6c) | `Project/`: **R1-010**: the selector sorts the missing prerequisites in curriculum order, and the pupil's lock text names all of them (`selector.py`, `explain.py`). **R1-025**: one truncation helper `db.stored_results`; `/api/check` diagnoses the stored, truncated results (`db.py`, `app.py`). **R1-026**: the E1 «чому не» uses the same condition and the same `pool_short` branch as E3. Simulation and generators: **R1-021**: `gen_test_summary.py` runs the browser end-to-end tests (`INS_E2E=1`), fails loudly without them, and writes the new macros `\TestsProjectBrowser…`, `\TestsProjectSkippedLive`. **R1-009**: a note and macros on reasons without a defined perturbation. **R1-031**: coverage macros (945 of 2200 pairs) and R-3 macros (132 of 200, all in the first topic). Specs, evidence pointers and the code listing `explain__explain_mastery` regenerated. | Tests written first (`test_lock_lists_missing_prerequisites_in_curriculum_order`, `test_e2_lock_*`, `test_check_diagnoses_the_stored_truncated_results`, `test_stored_results_is_the_single_truncation`, `test_e1_why_not_*`, new cases in `test_gen_test_summary.py`, `test_simulate_learners.py`). Simulation re-run (seed 42, 200 learners): all earlier metrics identical, one new field. Agent: Project 550 passed / 6 skipped; scripts 1468 passed; with browser tests 552 passed / 4 skipped, browser 2 of 2. Main read the code diff and re-ran both suites and `simulate_learners --check` (passed). **Re-run for this guide:** `cd Project && python -m pytest -q`: 550 passed, 6 skipped (without `INS_E2E`; the 6 = 2 browser + 4 live tests). | Ready |

The code changes behaviour that the thesis reports. 2.3 and 2.6 (theme 3, wordings 1, 2, 6, 7) already describe the
new behaviour. The pupil-facing E1 «чому не» text changed. The new example is in Д (`app-explanations`, the E1 row of
`tab:expl-student`) and in `tab:audience-rules` of 2.2.

## 5. Main-session code, docs and text edits (8 entries)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `main:97` (code; dec58bd) | `\stub` is now a build error in both modes (`kdpu-master.sty`); check C03 fails on `\stub` in draft too; tests `test_stub_fails_in_draft_mode_too`, `test_stub_stops_a_draft_build`; style guide, `build_thesis.py` docstring and the AI-use sentence in CLAUDE.md updated (D51 items 9, 22). | Tests written first; full scripts suite 1456 passed. | Ready |
| `main:98` (docs; dec58bd) | Delphi run log entry **A-38** (format-only changes of the report tools after D51/D56/D57, with tool hashes) and the state file. | Regeneration then `report_tables --check`, `report_app --check` exit 0; `git diff --exit-code materials/delphi/analysis` (analysis unchanged). A-38 is printed in К (`app-delphi.tex:179`). | Ready |
| `main:101` (code; dec58bd) | `scripts/delphi/report_tables.py`: wider ΔIQR columns in td6 (an overfull of 2 pt fixed); generated tables regenerated; A-38 hash updated. | Build: that overfull box gone. | Ready |
| `main:102` (code; 0bc7658 specs, c46f12a checks) | T9m: C04 counts the intro tasks after «Завдання дослідження» (it was silently checking nothing after the lead changed); forbidden-phrase level «expected» (warns in draft, fails in final); `sections.yaml`: new intro components, FP-24 inverted («робоче припущення» now flagged), FP-27 «коміт», **ВИСНОВКИ budget 3–4 pp.**; style guide §10/§12, framing spec, glossary; `make_claims.py` C11 qualifier (D54 (3)). | Tests written first (`test_intro_tasks_counted_after_the_new_lead`, `test_forbidden_expected_level_warns_in_draft_and_fails_in_final`); scripts suite 1459 passed. | **Your look at** the widened ВИСНОВКИ budget (§7 point 1). |
| `main:104` (code; 71bf24c) | `scripts/delphi/report_tex.py`: two macros `\delphiAnalysisATrackConformityRetestChanges` (3) and `…RetestPairs` (152) from the existing analysis file; test; run log **A-39**. | Tests written first; the regenerated `delphi_macros.tex` differs by 2 appended lines; analysis files unchanged. | Ready |
| `main:105` (text-edit; 71bf24c) | At your request («Yes, I want that sentence back»): `s3-3.tex:30` again gives the retest panelists' index with its counts; К gets the A-39 row (`app-delphi.tex:180`) and the range A-01…A-39 (`:131`). | Values checked in `track-A-summary.json` and again for this guide: 152 pairs, 3 changes, 3 toward the median, 0 away, index 1,0. Build 226 pp.; PDF p. 83 shows the sentence. | **Your look at** the restored wording (§7 point 5). |
| `main:106` (text-edit; 972342b) | `conclusions.tex:36` F4 qualifier; two clauses in `tab:limitations` (`s3-3.tex:72`: R-3 in the first topic only hands the pupil to the teacher; `:73`: the hint level is checked only as declared by the model); `sections.yaml` title of the publications appendix; notes row radakovic2024 #9 (p. 57) and its `% src` marker in `s1-1.tex`. | Main checked the p. 57 quote in the stored PDF and the macro meanings in `docs/state/r1-code-lane.md`. Checked again for this guide (theme 3, wording 8). | Ready. One gap in the log line: see §8. |
| `main:107` (code; a072a13) | T10: check C02 gets a locator rule («анотація» as a locator fails; «розд.» for a source with a stored PDF only with a recorded reason; 3 tests). 50 citation locators applied: 37 «анотація» locators dropped, 13 exact pages. The 18 accepted-manuscript cites keep their sections (D57). khajah2016 gets printed pages; piech2015 gets «с.~505», «с.~508» (D59). Page cells in the notes of khajah2016, panickssery2024, piech2015, turpin2023, zheng2023 updated. | Tests written first; `apply` dry run, then apply, then a second dry run with 0 changes; postnote diff read; C02 passes. No «анотація» locator is left in the thesis (`git grep` at HEAD: 0). | **Your look at** khajah2016 (§7 point 4b). |

## 6. Table style phase 2 and the review guides (2 entries, + this guide's line)

| Entry | What the AI produced | How it was verified | Verdict |
|---|---|---|---|
| `table-style:2` (text-edit, sonnet/high; 0bc7658) | Phase 2 of T7: `table_style.py` applied to the thesis, 55 table and figure blocks in 20 files in the D51 form (in-text long tables, bold centred heads, «Продовж. табл.», `[htb]` figures). 3 tables converted by hand: `tab:xai-taxonomy`, `tab:guards`, and the И.7 worksheet `tab:lessons-ai-sheet`, now an in-text group with `\captionof`. No wording changed. | Labels 93 = 93, `% src`/TT markers 402 = 402, citations 551 = 551; the aux file has 141 labels and no number changed; build 225 pp.; C07 0 findings (was 101); layout audit 3 errors / 17 warnings (was 3/18); scripts suite 1457 passed (`docs/state/table-style.md`). | Ready. Optionally glance at И.7 in the PDF: it is the only table whose structure changed. |
| `main:99` (review; dec58bd) | The Sitting B1 guide `docs/reviews/ai-use-author-review-b1.md`. | You used it in Sitting B1 (17 entries approved). | Ready |
| `ai-review-guide-b2:1` (review, opus/high; not yet committed) | This guide. | Main checks it before committing. The points in §7 and §8 were checked against the files at HEAD `a072a13`, the stored PDFs, the run file and the analysis file; the other rows rest on the agents' and main's recorded verification, cited per row. | Ready once main has checked it |

---

## 7. Points for your look

1. **Main text length.** At HEAD the main text, ВСТУП to ВИСНОВКИ, is **80 pp.** (`page_map.py`): ВСТУП 7 (pp. 12–18),
   chapter 1 23, chapter 2 27, chapter 3 19, ВИСНОВКИ 4 (pp. 88–91). The Вступ itself prints «з них основного тексту~–
   80~с.». REG-16 says the main text «як правило, не має перевищувати … 70 сторінок» for a master's thesis. That is a
   soft cap, so check C12 only **warns** about the total. Two facts matter for your decision:
   - **Chapter 3 is 19 pp. against its budget of 13–18.** C12 treats a chapter over budget as «expected», which
     **fails in final mode**. The T11 layout pass is trying to bring it to 18 by moving floats. If it cannot, you
     either approve trimming or widen the chapter-3 budget in `my_thesis/specs/sections.yaml`.
   - **The ВИСНОВКИ budget was widened to 3–4 pp.** (`main:102`, 2026-12-02) after the R1 fixes and the real-model run
     added about a page; ВИСНОВКИ now uses all 4.

   **What you can decide:**
   - (a) accept 80 pp. as allowed by «як правило», perhaps after asking your supervisor;
   - (b) ask for cuts. Candidates are passages that repeat a table, or detail that can move to an appendix (appendices
     do not count, REG-17);
   - (c) settle the open question Q-02 of the regulation analysis: where the «основний текст» starts. The checker
     counts the ВСТУП, the conservative reading. Without the ВСТУП the main text is 73 pp.

   Whatever you decide, the ВИСНОВКИ budget change in `main:102` needs your approval as part of theme 5.
2. **Clause (б) and replies with no references.** The clause (`intro.tex:53`) reads «відповіді тьютора, усі
   посилання яких відсутні в пакеті доказів, система відхилятиме, а відповіді з частково непідтвердженими посиланнями
   позначатиме». The same rule is in `conclusions.tex:31` and `ch2/conclusions.tex:16`. Here is what
   `Project/ai_tutor.py:416–430` does with the model's `used_evidence` list (tests in `Project/tests/test_ai_tutor.py`):
   - **non-empty, no valid id** → rejected (`fallback_reason = "rejected_refs"`); the pupil sees the rule-based hint
     with the label «Відповідь ШІ замінено підказкою системи» (`test_unknown_refs_dropped_and_flagged`);
   - **some ids valid, some not** → shown, flag `invalid_refs`, extra label «Частину посилань тьютора не
     підтверджено»;
   - **empty list** (flag `no_refs`) → **shown, not rejected**, with the labels «Згенеровано ШІ, може бути неточним»
     and «Тьютор не послався на дані системи» (`test_no_refs_flagged_and_labelled`; the rejection condition is
     `data["used_evidence"] and not valid`, which is false for an empty list);
   - independent of references, a reply is also replaced for a line number outside the sent code, a declared hint
     level above the allowed one, or the solution guard.

   So the clause is **silent on replies with no references**. Read literally, «усі посилання … відсутні» is also true of
   a reply that has no references at all, and on that reading the clause says the code rejects them. It labels them
   instead. Chapter 2 is exact (`s2-4.tex:35`: «відповідь з частково неіснуючими або відсутніми посиланнями показують з
   додатковою міткою»; `tab:guards` in Д: «список порожній → мітка для учня»). The wording of (б) is your own choice
   (D54 (4)). The writer of T9a and reviewer XD-03 both noted the gap.

   **What you can decide:**
   - (a) keep the wording, read as «replies whose references, if any, are all invalid»;
   - (b) add «а відповіді з частково непідтвердженими посиланнями або без посилань позначатиме» in the three places,
     a text change only;
   - (c) change the code so that a reply without references is rejected. That needs new tests, a re-run of the
     replay, and a new log line. No reply in the two real runs had an empty list, so the counts would not change.
3. **«(б) is checked by the real-model run» (`intro.tex:55`).** In run 2, one reply was labelled because one of its
   ids, `hint:4`, was not in the packet (line 37, partial). One reply was replaced for its declared hint level
   (line 38). No reply had all ids invalid and none had an empty list. So the run exercised only the «позначатиме»
   half of (б), once; the «відхилятиме» half was tested only with mocked replies. ВИСНОВКИ l.37 is accurate here: «пункт
   (б)~– у тестах з імітованими відповідями моделі», and the run is called descriptive. The Вступ sentence can stay as
   «перевіряють» if you read the run as an additional check. Otherwise change it to «а пункт (б) ще й описово ілюструє
   прогін …». Your call.
4. **(a) The Gemini reply quoted as observed.** The thesis quotes **one** real model reply: `tab:expl-llm` in Д
   (`app-explanations.tex:222–227`), from run 2, `materials/data/llm-samples/2026-12-02-run.jsonl` **line 35**
   (scenario T2-hint, task for-range-01, `gemini-3.5-flash-lite`). Main verified it verbatim, and I compared it again
   with the `student_view` and `teacher_record` fields of that line. All of these match character for character:
   - pupil message «Дай підказку»;
   - reply «Привіт! Зверни увагу на рядок 2: функція range(a, b) генерує числа від a до b-1, тобто праве число не
     включається. Подумай, як змінити другу межу в range, щоб число n теж увійшло до циклу.»;
   - label «Згенеровано ШІ, може бути неточним»;
   - evidence line «На що спирався тьютор: твій код, рядок 2; результат перевірки; підказка до завдання.»;
   - «Пояснення від ШІ: Я вказав на рядок 2 та пояснив проблему з межами range відповідно до діагностики та другого
     рівня підказки.»;
   - fields `hint_level` 2, `allowed_hint_level` 2, `used_evidence_valid` code:L2, diag:M-RANGE-01, hint:2,
     `confidence` 100, no flags.

   No other model reply is quoted. The reply quoted in `s2-4.tex:46` is from the **rule-based** tutor. The awkward
   run-2 line 31 («рядку коду рядок 2», Sitting B1) is not quoted anywhere. **Please confirm** that you accept this one
   quotation as observed output.

   **(b) D59, khajah2016 (decided by main).** piech2015 «с.~505», «с.~508» were your choice on 2026-12-03 (D59 (1)).
   For khajah2016, main decided to use the printed pages of the stored published EDM 2016 file (footer pages 94–101).
   I checked the file for this guide:
   - «interpreting individual weights … is pretty much impossible» is on printed p. 94;
   - «roughly 250,000 free parameters» and «the 200 free parameters» are on printed p. 96.

   The thesis cites `s1-2.tex:36`, «200 параметрів для 50 умінь~\cite[с.~96]{khajah2016}», and `s1-2.tex:38`,
   «близько 250\,000 параметрів для 50 умінь; окремі ваги й активації інтерпретувати практично неможливо~\cite[с.~94,
   96]{khajah2016}»; the bibliography entry gives pp. 94–101. **Please confirm** the khajah2016 part of D59.
5. **Retest panelists' conformity index (A-39, your request).** `s3-3.tex:30` now ends «… а в тих самих учасників
   повторного оцінювання за R1→R2~– \delphiAnalysisATrackConformityRetestIndex{} (3 із 152)», printed «1,00 (3 із 152)».
   The index is 1,00 because all 3 changes moved toward the median, but 3 changes in 152 pairs is very few, and the
   counts now show it. The sentence after it keeps the caution: «порівняння лише описове, а консенсус після зворотного
   зв’язку (P6.3v2) є слабшим доказом». ВИСНОВКИ and the chapter-3 conclusions do not repeat this index. Confirm that
   this is the wording you wanted back.
6. **«оприлюднено» (`intro.tex:69`).** The Вступ says that the code, scripts and data «оприлюднено у відкритому
   репозиторії» `https://github.com/Daenox/ins-xai`. By your decision D47 (4), that repository is created only at the
   end, from the cleaned copy. The sentence is true only if the repository exists before the final PDF is uploaded.
   Keep it, and treat creating the repository as a step before submission, or ask for the future tense until then.
7. **The test count in the анотація.** «пройшов 552 із 556 тестів» (`abstract-uk.tex:19`) can read as 4 failures.
   The 4 are skipped live-LLM tests. The abstract has room for about 10 more characters (writer's report), so options:
   - (a) leave it;
   - (b) «пройшов усі \TestsProjectPassed{} запущені тести» or a similar short change;
   - (c) mirror the English «(4 пропущено)» and cut a word elsewhere.
8. **Pre-registration qualifier in appendix К.** The main text gives the qualifier «внутрішня, без зовнішнього
   реєстру» once in each part (Вступ l.63, 3.2 l.29, 3.3 l.15, ВИСНОВКИ l.46, ch. 3 conclusions l.13, both abstracts).
   Appendix К speaks of «попередньо зареєстрованому протоколі» (`app-delphi.tex:196`) and «попередньо зареєстрованими
   критеріями» (`:209`) without it. К itself never states the qualifier. Not an error, since D54 (3) asks for the
   qualifier, not for it in every sentence. You may want it once in К, e.g. at `app-delphi.tex:13`.
9. **F4 hedge (theme 3, wording 1).** Read the new F4 definition once. It says less than before («усуває названу
   причину» instead of «змінює результат так, як сказано»), so that the definition matches what the simulation actually checks (R1-009), and the 100,0 % is reported only
   for the reasons with a defined perturbation. That is the more accurate form, but it is a change of meaning that
   you should own.

## 8. Inconsistencies found between the log lines and the files or commits

None of these affects what the AI produced or what the thesis says. Main may fix them with new lines before you sit;
an edit to an existing line would void nothing that is approved, since these lines are all still open.

1. **`main:106` omits a file.** Commit 972342b also added notes row **jacovi2020 #14** (p. 4199, the legal-context
   quote) and its `% src` marker in `s1-3.tex:46`. Main's state notes name it; the log line names only radakovic2024
   #9. The quote is correct (checked in the PDF, theme 3, wording 9).
2. **Register statuses have no own log line.** Main updated the status and commit columns of
   `docs/reviews/register.csv` in 13bdc6c (23 rows fixed) and a072a13 («all R1 findings fixed except R1-007»). Neither
   `main:107` nor any other line names `register.csv` as an output.
3. **`main:102` spans two commits.** The specs part (`sections.yaml`, style guide, framing, glossary, claims) was
   committed in 0bc7658, the checks part in c46f12a, where the log line was added. This is a fact for the record, not an
   error.
4. **`main:100` is superseded** (theme 3): its two sentences were rewritten by T9c after the code lane. The line was
   correct when written.
5. All 29 lines have `"commit": ""`; the commits in this guide were found by `git blame`.

## 9. Answer sheet

Answer theme by theme, as in Sitting B1. Main records each approval with your words as the basis.

- **Theme 1** (7 entries: `writer-conclusions:1`, `writer-abstracts:1`, `writer-ch3-concl:1`, `main:87`, `main:90`,
  `main:91`, `writer-summaries:1`): «Approve all 7» / «Approve all 7; change clause (б) to … (§7.2) and the (б) status
  sentence to … (§7.3)» / «Approve except …» / «Discuss». Also answer §7.6 (оприлюднено) and §7.7 (test count in the
  анотація).
- **Theme 2** (6 entries: `writer-s3-3:1`, `writer-ch3-fixes:1`, `writer-app-delphi:1`, `main:84`,
  `writer-ch3-t9b:1`, `main:103`): «Approve all 6» / «Approve all 6; add the qualifier once in К (§7.8)» / «Approve
  except …» / «Discuss».
- **Theme 3** (5 entries: `editor-ch2-final:1`, `main:86`, `main:89`, `main:100`, `writer-ch12-t9c:1`): «Approve all
  5; the quoted Gemini reply in Д is accepted as observed (§7.4a); the F4 wording is mine (§7.9)» / «Approve except …» /
  «Discuss».
- **Theme 4** (1 entry: `r1-code-lane:1`): «Approve» / «Discuss».
- **Theme 5** (8 entries: `main:97`, `main:98`, `main:101`, `main:102`, `main:104`, `main:105`, `main:106`,
  `main:107`): «Approve all 8; khajah2016 printed pages confirmed (§7.4b); A-39 wording as I wanted (§7.5)» /
  «Approve except …» / «Discuss».
- **Theme 6** (2 entries + this guide: `table-style:2`, `main:99`, `ai-review-guide-b2:1`): «Approve all 3» / «Discuss».
- **Main text length** (§7.1): «Accept 80 pp. (as a rule)» / «Cut to about … pp.: …» / «Ask the supervisor first»; and
  for chapter 3 if T11 cannot reach 18 pp.: «Widen the chapter-3 budget to 19» / «Trim chapter 3».
- **Not in this sitting:** the T11 layout line of the agent layout-qa-t11 (running now). Main adds it to the queue when
  that agent finishes; it is format-only, like `table-style:2`.

Coverage: 7 + 6 + 5 + 1 + 8 + 2 = **29** = all open entries at the time of writing (`author_review.py status`, 357
entries, 328 approved), plus this guide's own line.
