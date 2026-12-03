# Hostile review R1: supervisor (науковий керівник)

Reviewer: hostile-r1-supervisor (read-only agent, claude-opus-5-5, xhigh), 2026-12-02.
Inputs: `my_thesis/build/main.pdf` (221 pp; text layer via `scripts/docs/pdf_text.py`, pages 125 and 209 rendered), the sources `my_thesis/chapters/**`, `my_thesis/appendices/app-explanations.tex`, `app-publications.tex`, `app-delphi.tex`, the generated macros, `scripts/thesis/page_map.py`, `docs/specs/thesis-framing.md` (§ 3.5–3.9), `docs/specs/regulation-requirements.md` (REG-11…REG-31), `docs/specs/style-guide.md` and `glossary.md` (simulated-Delphi wording), `docs/logs/decisions.md` (D1, D10, D11, D18, D33, D43–D48), `materials/regulations/kdpu-ai-policy/text.md`, `Project/ai_tutor.py` (lines 412–440), `Project/tests/e2e/test_smoke.py`, and `docs/state/wp10-screens.md`.

Page numbers refer to the current PDF. Line numbers are the current source lines and may drift while the author edits. Findings that only restate fixes already in progress (the coordinator's list of 2026-12-02: Вступ headings incl. «Гіпотеза», stubs and approvals, private commit hashes, locators, bibliography, layout) are left out. Where a finding touches one of those items, only the substance is reported.

## Verdict

**Not ready for the defence as it stands, but close.** The logic of the work holds. The aim, object, subject and the 8 tasks map cleanly onto sections 1.1–3.3. Every chapter conclusion and every ВИСНОВКИ item answers its task (item 1 only partly; SUP-13). The limits of the evidence are disclosed with unusual honesty: synthetic learners, a simulated panel, no pupils. A committee would attack in this order:

1. what the student did himself, given that AI is declared at every stage (SUP-01, **blocker**);
2. the hypothesis: clause (б) says more than the system does (SUP-02), and (а)–(б) are true by construction (SUP-10). Renaming «Робоче припущення» to «Гіпотеза» makes both points sharper;
3. the LLM tutor, which never produced a single real reply (SUP-03), and the practical significance, which contradicts the author's own deployment conditions (SUP-04);
4. a novelty section that leaves out the methodology and claims a research method that lies outside the subject (SUP-05);
5. a pre-registration that, once the private hashes are removed, no reader can verify (SUP-06);
6. thin domestic literature (SUP-07);
7. a conformity statistic in the conclusions that rests on 3 changed ratings (SUP-08).

All of these except SUP-03 (option a) and SUP-07 can be fixed with text edits of one to five sentences each. With SUP-01 to SUP-08 fixed, I would let the thesis go to the defence.

**D48 readability (moving floats to the appendices):** acceptable. Most main-text pointers to appendix tables read naturally, because the sentence states the result and the table only supports it (e.g. 2.6.3 → Ж.1/Ж.2, 3.2 → the panel table, 3.3 → Л.6). Three places depend on an appendix table to be understood (SUP-14).

Counts: **1 blocker, 7 major, 12 minor.**

---

## Blocker

### SUP-01 (blocker): the author's own contribution to this work is never stated
- **Where:** pp. 16–17, `my_thesis/chapters/intro.tex:73–74` («Особистий внесок здобувача»); p. 17, the AI-use paragraph (`generated/ai_use_intro.tex`); p. 123, declaration item 3; p. 124, Table В.2.
- **Evidence:**
  - The only personal-contribution paragraph covers the two articles: «У цих статтях здобувачеві належать пошук і відбір джерел, вилучення даних…».
  - For the thesis itself, the reader learns only that «ШІ застосовано на етапах: планування, проєктування, розроблення програмного забезпечення, опрацювання літератури, аналіз, технічна валідація, написання тексту, оформлення документації, рецензування».
  - Table В.2 lists «текст роботи – написання тексту – генерування – 42», «програмний код і тести – генерування – 71» and «специфікації – проєктування – генерування – 7».
  - The only role the text gives the author is «Автор перевіряє ці результати… і відповідає за зміст роботи».
  - The university's AI regulation treats AI as a «допоміжний інструмент» (п. 4.1). It forbids use that would «спотворювати інформацію про внесок автора» (п. 3.5) or «підміняти самостійну інтелектуальну діяльність здобувача освіти, якщо така діяльність є метою завдання» (п. 5.6).
  - A qualification work exists to show exactly that activity. The committee's first question will be «що тут зробили саме ви?», and the text gives no answer. Closing the AI-log approvals (in progress) does not answer it either.
- **Recommendation:** add a paragraph on this work to «Особистий внесок здобувача», written by the author from facts only. The repository documents them:
  - 34 entries in `docs/logs/decisions.md` are the author's own decisions, e.g. D18 (the topics), D29–D31, D36, D37, D41 (the Delphi gates), D43 (Track B), D44 and D48 (volume);
  - `docs/logs/ai-use-approvals.jsonl` records his approvals;
  - D1 states that the author «reworks the text in his own words». If that was done, say so.

  Template (keep only what is true):
  > «У цій роботі здобувачеві належать постановка проблеми, мети й завдань дослідження; ухвалення ключових проєктних і методологічних рішень (вибір тем, параметрів моделі учня, протоколу симульованої експертизи та рішень за її раундами…); перевірка кожного створеного з допомогою ШІ результату за джерелами, даними й тестами та його схвалення; остаточна редакція тексту. Моделі Claude використано як інструмент для генерування чернеток тексту, коду й специфікацій під контролем автора (декларація – у додатку В).»

## Major

### SUP-02 (major): clause (б) of the hypothesis says more than the system does, and the ВИСНОВКИ say it held
- **Where:**
  - the hypothesis, p. 15, `intro.tex:51`;
  - p. 87, `chapters/conclusions.tex:28` and `:34`;
  - p. 58, `ch2/s2-4.tex:34`;
  - p. 140, `appendices/app-explanations.tex:208–209` (Table Д.6);
  - code: `Project/ai_tutor.py:415–430`.
- **Evidence:**
  - Clause (б): «відповіді тьютора з посиланнями на відсутні в пакеті доказів дані система відхилятиме».
  - Table Д.6: «жоден id із непорожнього used_evidence не існує в пакеті – заміна; частина id не існує; список порожній – мітка для учня».
  - The code rejects only on `data["used_evidence"] and not valid` (or on a bad line number or hint level). A reply that cites one real id and one invented id is shown, with a label. So is a reply that cites nothing.
  - 2.4 itself reports «відхилено або позначено».
  - The approved framing (`thesis-framing.md` § 3.5) read «відхилятиме або позначатиме, що перевіряється тестами з імітованими відповідями моделі». Both qualifiers were lost on the way into the Вступ.
  - Consequences in the ВИСНОВКИ: «пункт (б) [справдився] лише з імітованими відповідями» asserts a clause that the design does not implement, and «Відповіді LLM-тьютора (E5) заземлено на пакет доказів» overstates, because grounding is not enforced for empty or partly invalid lists.
- **Recommendation:**
  - Clause (б), `intro.tex:51`:
    > «б) відповідь тьютора, жодне з посилань якої не існує в пакеті доказів, система відхилятиме й замінюватиме підказкою тьютора на правилах, а відповідь із частково неіснуючими посиланнями або без посилань позначатиме для учня, що перевіряється тестами з імітованими відповідями моделі;»
  - `conclusions.tex:28`:
    > «Відповіді LLM-тьютора (E5) сервер перевіряє за пакетом доказів (відповідь без жодного чинного посилання відхиляє, з частково чинними або без посилань – позначає) і маркує.»
  - Alternatively, tighten the guard so that any invalid id rejects the reply. That changes the code, the tests and 2.4.

### SUP-03 (major): the LLM tutor never produced a real reply, yet the methodology and the conclusions treat it as a working, tested function
- **Where:**
  - p. 140, `app-explanations.tex:216`;
  - p. 58, `s2-4.tex:34`;
  - p. 68, `ch3/s3-1.tex:8`;
  - p. 69, Table 3.1, stage 5;
  - p. 72, Table 3.2;
  - p. 85, `ch3/conclusions.tex:10`;
  - p. 87, `conclusions.tex:37`.
- **Evidence:**
  - Appendix Д: «Реальних відповідей LLM у роботі немає: застосунок запускався без налаштованих моделей LLM, тож відповіді моделі не отримувалися й не реєструвалися».
  - 3.1 nevertheless says «її сценарії спираються лише на реалізовані й протестовані функції», and the lesson plan gives 10 minutes to «5. Робота з тьютором».
  - Table 3.2: «квоту постачальника для цілого класу не перевірено».
  - The framing planned real logged samples (WP11; framing § 3.5, row (б), «What it cannot show»).
  - The LLM tutor is one of the four decision components of a system «на основі XAI». A committee will ask to see one real reply and will hear that none exists.
- **Recommendation:**
  - (a) Preferred. Before submission, make one documented run with a real model (the app reads `GEMINI_MODELS`). Use the scripted synthetic pupil of Table Д.5 and a fixed set of N questions. Store the raw replies in `materials/data/llm-samples/`. Report them descriptively in 2.4/2.6: how many replies were shown, labelled, replaced or handled by the fallback. Add one real E5 example to appendix Д, and log the run in the AI-use log.
  - (b) If (a) is not feasible, qualify the three sentences. For `s3-1.tex:8`:
    > «…її сценарії спираються лише на реалізовані функції, протестовані автоматизованими тестами (тьютор на основі LLM – лише з імітованими відповідями моделі), а уроків із системою не проводили.»

    Make the same change in `ch3/conclusions.tex:10` and `conclusions.tex:37`.

### SUP-04 (major): the practical significance contradicts the author's own deployment conditions
- **Where:** p. 16, `intro.tex:65`; p. 88, `conclusions.tex:51`. Against: p. 62, `ch2/s2-5.tex:61`.
- **Evidence:**
  - Вступ: «прототип… який можуть використовувати вчителі інформатики для практики учнів».
  - ВИСНОВКИ: «Прототип, навчальний зміст і сценарії уроків можуть використовувати вчителі інформатики для практики учнів».
  - 2.5: «Обмеження спроб входу, HTTPS і ключі поза кодом… – обов’язкові умови розгортання в школі, без яких систему там не використовують; перших двох застосунок не забезпечує, а HTTPS не перевіряє».
  - Add SUP-03 and the absence of any pilot. As written, the claim cannot stand next to 2.5.
- **Recommendation** (no cross-references, in line with the edit in progress):
  - Вступ:
    > «…розроблено прототип системи «ІНС з XAI» із 520 автоматизованими тестами, який після забезпечення умов розгортання (обмеження спроб входу, HTTPS) і пілотної перевірки можуть використовувати вчителі інформатики для практики учнів, а розробники – як основу подальших розробок;»
  - ВИСНОВКИ:
    > «Прототип (після забезпечення умов розгортання), навчальний зміст і сценарії уроків можуть використовувати…»

### SUP-05 (major): the novelty leaves out the methodology, and its Delphi item lies outside the subject and rests mostly on standard elements
- **Where:**
  - subject: p. 14, `intro.tex:46`;
  - novelty: p. 16, `intro.tex:62–63`, and the abstracts on pp. 3–4;
  - p. 75, `ch3/s3-2.tex:16`;
  - p. 78, `s3-2.tex:66`;
  - p. 82, `ch3/s3-3.tex:29`;
  - p. 45, `ch2/s2-1.tex:64`;
  - p. 82, `s3-3.tex:37`.
- **Evidence:**
  - The subject is «засоби пояснюваного штучного інтелекту в ІНС (модель пояснень… програмна реалізація) і методика використання такої системи…».
  - The novelty items are: (1) the content-selection criteria; (2) the explanation model; (3) «методичні засади дельфійської експертизи… у частині її симуляції агентами на основі LLM… (попередня реєстрація протоколу, контрольні пункти…, перевірка стабільності й повторне оцінювання)».
  - Item (3) is about the evaluation method, not the subject. The methodology (task 7, half of the subject, and the core of a «Середня освіта (Інформатика)» degree) gets no novelty item at all.
  - Within (3), the listed elements are mostly standard:
    - stability is borrowed: «міру стабільності запозичено в M. Scheibe та ін.»;
    - a priori criteria are a CREDES requirement (3.2);
    - by the author's own analysis, the control items show only a floor effect and differ «ще позицією номера в блоці й довжиною»;
    - the pre-registration has no independent evidence (SUP-06).
  - Item (1) is the most likely to be called trivial. The outcome is the standard tutor topics (branching, loops, lists), scored by one rater with AI help («судження автора, підготовлені з допомогою ШІ»). «Бали критеріїв від одного оцінювача» was the panel's most frequent P2 risk.
- **Recommendation:** put the methodology into the novelty, move the Delphi item to the practical significance (the toolkit is already listed there), and rephrase item (1) modestly. Proposed text (all elements are in 3.1, 2.1 and 2.2; the author must approve, and the claims ledger and abstracts must follow):
  > «Наукова новизна одержаних результатів полягає в тому, що обґрунтовано методику використання ІНС на уроках інформатики в 7–9 класах, у якій пояснення рішень системи є об’єктами навчання: вправи «Передбач вердикт», «Чому це завдання?» і «Правило чи генерація?» та аркуш перевірки ШІ узгоджено з обов’язковими результатами навчання й двома режимами роботи із ШІ за рекомендаціями МОН; дістала подальшого розвитку модель пояснень рішень ІНС, побудована за запитаннями адресатів [74, 76], яку доповнено виміром гарантії вірності пояснення (вірне за побудовою або заземлене й марковане) і правилами його подання учневі та вчителеві; обґрунтовано критерії вибору змісту навчання інформатики учнів 7–9 класів для демонстрації пояснюваних рішень ІНС.»

  If the Delphi item stays, narrow it to what is actually new in an LLM panel (the control items and the retest of simulated participants), and drop «попередня реєстрація» and «перевірка стабільності».

### SUP-06 (major): once the private hashes are removed, nothing supports «попередньо зареєстрований»
- **Where:**
  - p. 76, `ch3/s3-2.tex:29`;
  - p. 189, Table К.6 («Коміт входів» per round; `app-delphi.tex:98`);
  - p. 16, `intro.tex:63`;
  - p. 82, `s3-3.tex:43`;
  - p. 79, Table 3.3 caption («Попередньо зареєстровані критерії…»);
  - decisions D45(2) and D47(4).
- **Evidence:**
  - The only evidence of timing is «Протокол зафіксовано в репозиторії 27.11.2026 (коміт 844da06) до запуску будь-якого учасника» and the per-round commits in Table К.6.
  - The private hashes are being removed (fix in progress). The public repository will be «a fresh single commit of the cleaned copy» (D47(4)), dated after the study. No independent registry (OSF or similar) was used.
  - The thesis still calls the protocol, the criteria and the whole study «попередньо зареєстровані» in 3.2, 3.3, the novelty, the abstracts and Table 3.3.
  - The phrase also carries an argument: «а тут критерії зареєстровано заздалегідь» (3.3, contrasted with the 42 of 86 studies in Diamond et al.).
  - The sha256 sums of the packets in К.6 can show that the files did not change. They cannot show when the files were fixed.
- **Recommendation:**
  - (a) Preferred. Publish the history of the protocol files in the public repository (e.g. a filtered history of `docs/specs/delphi-protocol.md`, `docs/specs/delphi/amendment-A1.md` and `materials/delphi/` with dates kept, or a git bundle), and refer to it by public path.
  - (b) Otherwise, say what the evidence is. In 3.2:
    > «Протокол зафіксовано в робочому репозиторії автора 27.11.2026 до запуску будь-якого учасника; незалежного реєстру не використовували, а публічна копія репозиторію історії змін не містить, тож незмінність файлів засвідчують хеш-суми в табл. К.6, а дату фіксації – лише записи автора.»

    In the novelty, the abstracts and 3.3:43, replace «попередня реєстрація» with «попередня фіксація протоколу».
  - Either way, check before upload that https://github.com/Daenox/ins-xai exists. The Вступ (p. 16, `intro.tex:66`) says «оприлюднено», which is true only once the repository is public.

### SUP-07 (major): domestic research literature is nearly absent (REG-20)
- **Where:** pp. 12–13, `intro.tex:11–28`; chapter 1, pp. 19–41; the bibliography, pp. 89–103.
- **Evidence:**
  - REG-20 requires the актуальність «на основі аналізу вітчизняної і зарубіжної наукової літератури».
  - Of 116 entries, the Ukrainian research publications other than laws, standards and curricula are three: Кобильник та ін. 2022 [1], Семеніхіна, Руденко 2018 [15] and Marienko, Semerikov, Markova 2024 [80], plus the author's [69, 70].
  - The Вступ cites one of them ([80]).
  - Sections 1.2–1.4 (ITS, learner models, XAI, XAI in education) cite no Ukrainian research.
  - The gap search (1.4.3) used English queries only.
  - A KDPU committee will ask about domestic work on adaptive or intelligent learning systems and on AI in school informatics.
- **Recommendation:**
  - Run and log a Ukrainian-language search, then add a short paragraph to 1.2 and/or 1.4 and one sentence to the Актуальність. Every source needs a verified `meta.json` and `notes.md`. I name no works here because I have not verified any.
  - If the search finds nothing relevant, say so, with the search protocol. That also strengthens the gap claim (SUP-09).

### SUP-08 (major): the conformity index in the conclusions rests on 3 changed ratings, and the count is not shown
- **Where:**
  - p. 85, `ch3/conclusions.tex:16`;
  - p. 88, `conclusions.tex:43`;
  - p. 82, `s3-3.tex:30` (the retest index);
  - p. 209, Fig. Л.5.
- **Evidence:**
  - Both conclusions say: «індекс конформності учасників повторного оцінювання (додатковий аналіз) після зворотного зв’язку становив 1,00, а без нього – 0,00».
  - Fig. Л.5: «R1→R2, учасники повторного оцінювання: змін 3 з 152, індекс 1,00»; «R1→RT, ті самі учасники без зворотного зв’язку (контроль): змін 15 з 164, індекс 0,00».
  - The comparison is like-for-like (the earlier review's F3 fixed that). However, the 1,00 rests on 3 changes, and these four participants changed fewer ratings after feedback (3) than without it (15).
  - Without the counts, «1,00 проти 0,00» reads as strong evidence of conformity. A committee member who opens Fig. Л.5 will call it cherry-picked.
- **Recommendation:** give the counts in both conclusions and in 3.3:
  > «…після зворотного зв’язку становив 1,00 (3 зміни з 152), а без нього – 0,00 (15 змін із 164), тож показник спирається на малу кількість змін.»

  The control counts already exist as macros (`\delphiAnalysisATrackConformityControlChanges`, `…ControlPairs`). The 3 and the 152 need macros from the same generator (no literal numbers).

## Minor

### SUP-09 (minor): the gap claim in the Вступ and the conclusions is stronger than in 1.4
- **Where:**
  - p. 13, `intro.tex:24`;
  - p. 40, `ch1/conclusions.tex:21`;
  - p. 86, `conclusions.tex:21`.
  - Against: p. 36, `ch1/s1-4.tex:55–59`.
- **Evidence:**
  - The Вступ says «в проаналізованих 353 джерелах не виявлено дослідження…».
  - 1.4 qualifies this: the 353 are «записах без дублікатів, переглянутих за назвою й анотацією», from 16 English queries (top 25 records each), and «відбір записів виконано одним кодувальником із застосуванням засобів ШІ без незалежної перевірки».
  - The gap is the pivot of the актуальність.
- **Recommendation:** in the Вступ:
  > «Проте серед 353 записів, переглянутих за назвою й анотацією під час протокольованого англомовного пошуку, не виявлено дослідження, у якому…»

  In both conclusions, use «серед 353 переглянутих записів».

### SUP-10 (minor): the status of the hypothesis clauses is not stated, and (в) does not follow from the «якщо» part
- **Where:** pp. 14–15, `intro.tex:49–53`; p. 65 (all checks at 100,0%).
- **Evidence:**
  - By design (F1–F4), the explanations E1–E4 are rendered from the decision record, so (а) is a correctness property of the code. It was confirmed at 100,0% in every check («засвідчує внутрішню узгодженість системи», 2.6.3). The same holds for (б).
  - Clause (в) covers all proposals P1–P7, including the content criteria (P2), the methodology (P6) and data protection (P7). These do not follow from the antecedent (an interpretable learner model, explanations from the same computation, a grounded tutor).
  - Once the paragraph is renamed «Гіпотеза» (edit in progress), a committee will ask how it differs from a technical specification.
- **Recommendation:**
  - Add after (в):
    > «Пункти (а) і (б) є перевірюваними властивостями програмного забезпечення (функціональне оцінювання), пункт (в) – оцінкою симульованої панелі; гіпотезу щодо впливу системи на навчальні результати в роботі не формулювали й не перевіряли.»
  - Optionally start (в) with «а запропоновані проєктні й методичні рішення (P1–P7)…» so that its scope is explicit.

### SUP-11 (minor): methods named in the Вступ are not visible in the text, and the simulated method is labelled «емпіричний»
- **Where:** p. 15, `intro.tex:58–60`; p. 60, `ch2/s2-5.tex:23`.
- **Evidence:**
  - «систематичний пошук наукових джерел із протоколюванням запитів»: only the gap search (1.4.3) is described. The search behind the rest of chapter 1 is not.
  - «проєктування на основі специфікацій»: never mentioned in chapter 2.
  - «розроблення через тестування»: one sentence («Розроблення вели через тестування»).
  - «емпіричний симульований – попередньо зареєстрована симульована дельфійська експертиза»: ratings generated by LLM agents are not empirical observations.
  - REG-24 asks for each method to be tied to «що саме досліджувалося тим чи тим методом».
- **Recommendation:**
  - In 1.1 or 1.3, add one sentence on the literature search: databases, period, number of logged searches.
  - In 2.5, add one sentence on specification-based design: specifications → work packages → traceability matrix in appendix З.
  - In the Вступ, change «емпіричний симульований» to «симуляційний».
  - SUP-06 applies to «попередньо зареєстрована».

### SUP-12 (minor): Delphi results appear in chapter 2 and 3.1 before the method is described, and then three more times
- **Where:**
  - pp. 45–46, `ch2/s2-1.tex:69–70`;
  - p. 54, `ch2/s2-3.tex:45–47`;
  - p. 74, `ch3/s3-1.tex:112–117`;
  - then again in 3.3, the chapter 3 conclusions and the ВИСНОВКИ.
- **Evidence:**
  - 2.3: «…не досягнуто (статус «стабільна відсутність консенсусу»), а нове твердження P4.N1… має статус «нестабільно після трьох раундів». За додатковим аналізом P4 не є «підтриманою»…». The reader meets P4, the statuses, the rounds and «підтримана» before 3.2–3.3 define them.
  - 2.1:70 discusses a defect of «пакет P2» inside the content-selection section.
  - 3.1:115 gives the conformity index before 3.3 explains it.
- **Recommendation:** replace each block with one forward sentence. For 2.3:
  > «Доцільність цих апріорних значень оцінювала симульована дельфійська експертиза (пропозиція P4); її результати подано в підрозділі 3.3.»

  Do the same in 2.1 and 3.1. This saves about 0.7 p. of the 77 pp. The P2-packet disclosure is already in Table 3.5 (row «Доступність і зміст», p. 84).

### SUP-13 (minor): ВИСНОВКИ item 1 does not answer the «типові навчальні труднощі» part of task 1
- **Where:** p. 86, `conclusions.tex:11–13`.
- **Evidence:** item 1 reports the Standard's outcomes and executive functions only. REG-30 requires an answer to every task.
- **Recommendation:** add, using only what 1.1.3 states:
  > «Типові труднощі новачків стосуються умов розгалуження, кількості повторень циклу, меж умов, ініціалізації сум і лічильників та індексів списків; їх описано переважно на студентах, але подібні труднощі виявлено й у школярів.»

### SUP-14 (minor): D48 readability: three places depend on an appendix table
- **Where and fixes:**
  - **p. 58, `s2-4.tex:32`.** The text says «Другою лінією захисту слугують перевірки на сервері (табл. Д.6).» It never says what is checked, yet the next sentence reports «відхилено або позначено». Proposed (consistent with Table Д.6 and SUP-02):
    > «Другою лінією захисту слугують перевірки на сервері (табл. Д.6): розбір відповіді, існування посилань на докази, номери рядків коду, рівень підказки й запобіжник повного розв’язку; за порушення будь-якої з них відповідь замінює тьютор на правилах, а частково неіснуючі або відсутні посилання лише позначають.»
  - **p. 59, `s2-4.tex:38`.** Replace «У прогоні з табл. Д.5 на друге звернення він відповів» with «У прогоні для синтетичного учня (пакет доказів – у табл. Д.5) на друге звернення тьютор на правилах відповів».
  - **p. 43, `s2-1.tex:38`.** The legend of Table Б.7 («+» – пороги пройдено, зірочка – попередня оцінка K5…) sits inside a main-text parenthesis. Move it to the table's note and keep «(табл. Б.7)».

### SUP-15 (minor): appendix А says the papers are «за темою дослідження»
- **Where:** p. 8 (ЗМІСТ), p. 104, `appendices/app-publications.tex:7` and `:9`.
- **Evidence:** «Публікації здобувача за темою дослідження». The Вступ itself describes both papers as systematic reviews on teaching web design with HTML and CSS, and calls the transfer to programming «припущенням автора». They are not on the thesis topic (ITS, XAI), and a committee will read the heading as an overstatement of approbation.
- **Recommendation:** change the heading to «Публікації здобувача, результати яких використано в роботі». In line 9, change «двох статей здобувача за темою дослідження» to «двох статей здобувача, результати яких використано в роботі».

### SUP-16 (minor): the age characteristics are thin and do not support one rule derived from them
- **Where:** p. 21, `ch1/s1-1.tex:56–61`; p. 50, `ch2/s2-2.tex:73`.
- **Evidence:**
  - Task 1's «вікові особливості» get one paragraph: two neuroscience studies, one review of error messages and one regional survey.
  - 2.2 then justifies P-3 and P-4 (no probability terms, no decimal fractions or percentages) by «вікові особливості учнів (підрозділ 1.1)». Section 1.1 says nothing about how pupils of this age handle numbers, decimals or percentages.
- **Recommendation:** either justify P-4 by Miller only (drop «вікові особливості учнів (підрозділ 1.1) і»), or add verified age-psychology sources to 1.1.2 that bear on the rules P-1–P-5.

### SUP-17 (minor): the passed browser end-to-end tests are not reported
- **Where:** p. 63, `ch2/s2-6.tex:14`; p. 64, Table 2.5 (C10: «2 / 1»); p. 67 and p. 87 («пропущено – 2»).
- **Evidence:**
  - The thesis reports the two browser tests (`Project/tests/e2e/test_smoke.py`: the pupil flow with Pyodide, and the teacher trace) only as skipped: «для C10… пройдено не всі ключові тести».
  - `docs/state/wp10-screens.md` records «e2e smoke (INS_E2E=1, 2 passed)».
  - The reader is left to think that in-browser code execution, the core of the pupil flow, is untested.
- **Recommendation:** re-run `INS_E2E=1 python -m pytest tests/e2e -q` on the final code and report it in 2.6.1, e.g. «наскрізні тести в браузері, запущені окремо (INS_E2E=1), пройдено: 2 з 2», with the result coming from a generated macro.

### SUP-18 (minor): the same qualifiers are repeated mechanically
- **Where:**
  - «трьох рівнів (tiers) одного постачальника» appears 8 times in the chapters: `s2-1.tex:69`, `s2-3.tex:45`, `s3-1.tex:112`, `s3-2.tex:43`, `s3-3.tex:14`, `s3-3.tex:32`, `ch3/conclusions.tex:12`, `conclusions.tex:39`;
  - «вплив… не досліджувався/лася» appears 8 times;
  - p. 80, `s3-3.tex:14–15` has two full simulated-panel qualifiers in consecutive sentences.
- **Evidence:** the claims ledger requires the qualifiers, but the style guide (§ 207) allows the short forms «симульована панель» and «оцінки симульованої панелі». The repetition makes the main text read defensive and costs space in a text that is already over 70 pp.
- **Recommendation:** keep the full qualifier once per section and once in each conclusion, and use the allowed short forms elsewhere.

### SUP-19 (minor): the AI-use declaration has unmapped artefact kinds
- **Where:** p. 124, Table В.2 (generated by `scripts/thesis/gen_appendices.py`).
- **Evidence:** four rows show raw English log kinds with no stage and no character of use: «delphi-inputs – – 4», «delphi-revisions – – 3», «notes – – 1», «text-edit – – 15». For 23 entries, the declaration therefore omits the stage and the character of use that п. 7.4 of the AI regulation asks for.
- **Recommendation:** map these kinds in the generator (e.g. text-edit → «текст роботи / написання тексту / генерування»; delphi-inputs and delphi-revisions → «процедура симульованої експертизи»; notes → «пошук джерел, метадані й нотатки») and regenerate the appendix. This is not about the approvals, which are being closed.

### SUP-20 (minor): the panel's most frequent methodology risk is listed but not acted on
- **Where:** p. 72, Table 3.2 («вимикача тьютора для класу чи уроку немає: режим тримається на інструкції вчителя»); p. 82, `s3-3.tex:37` («відсутність вимикача тьютора (P6)»).
- **Evidence:** the two-mode structure of the methodology (stages 1–4 and 6 «без ШІ») depends entirely on the teacher's instruction, because the chat is always available when an LLM is configured. A committee will ask why the most frequent risk was not addressed in a small Flask app.
- **Recommendation:** either add a per-class tutor switch for the teacher (code, tests, 2.5 and 3.1 must change together), or keep it as stated and name it explicitly as further work in the ВИСНОВКИ (it is currently absent from `conclusions.tex:52–53`).

---

## Checked and found sound (no action)

- **Tasks and structure:** tasks 1–8 map onto the titles of sections 1.1, 1.2, 1.3–1.4, 2.1, 2.2–2.4, 2.5–2.6, 3.1 and 3.2–3.3 (REG-21). Every chapter has conclusions (REG-13).
- **Aim, object and subject:** the subject lies within the object (REG-22). The aim does not start with «Дослідження…».
- **Clause (в) is reported honestly:** P4.2 and P4.4 are said not to support the hypothesis (3.3, ВИСНОВКИ 8), and P4 is reported as not «підтримана».
- **Limits are disclosed throughout:** synthetic learners, mocked LLM tests and «вірність ≠ валідність».
- **No forbidden novelty verbs:** neither «уперше»/«вперше» nor «доведено ефективність» appears.
