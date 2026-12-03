# Glossary: Ukrainian terminology of the thesis

**Status:** draft v1 for main-session review. Planning agent `spec-literature` (claude-opus-5-5, effort max), 2026-11-27. State file: `docs/state/spec-literature.md`.

**Purpose.** One term per concept across the thesis, the specs, the UI texts quoted in the thesis and the Delphi packets. Section writers, reviewers and the forbidden-phrase checker use this file. Its companions are `docs/specs/style-guide.md` (how to write) and `docs/specs/literature-plan.md` (the sources and keys named here).

**How to use it.**
- Use the **preferred term** (bold) and never the «avoid» variants.
- At first use in the thesis, give the English equivalent in the form «… (англ. …)» for the terms marked ★.
- The definitions here are **working definitions** written for consistency. They are not citable claims.
  - In the thesis, a definition of a scholarly term is stated as its source states it, with a citation and a `notes.md` row (style guide § 9).
  - If the source's definition differs from the working definition here, the source wins and this glossary is updated.
- **Thresholds and parameters are not restated here.** Each entry points to the spec that owns the value: BKT parameters and θ (`xai-design.md` § 4.3), level labels (§ 4.6), pupil-text limits P-1..P-5 (§ 9.2), the stuck rule (§ 5), Delphi consensus and stability (`delphi-protocol.md` § 6.4, § 11.2–§ 11.3).
- **Source** gives frozen citekeys from the literature plan. All of them are still candidates, not verified sources.

---

## 1. Abbreviation policy

### 1.1 Rules
1. **Expand at first use** in the main text, in the Вступ.
   - Ukrainian abbreviation: «інтелектуальна навчальна система (ІНС)».
   - Latin-script abbreviation: «пояснюваний штучний інтелект (англ. explainable artificial intelligence, XAI)».

   The анотація and the abstract are standalone, so expand again there.

   A term may be expanded once more at its first use in a chapter. It is never expanded again in between.
2. **List** every abbreviation used two or more times in «ПЕРЕЛІК УМОВНИХ СКОРОЧЕНЬ» (REG-09, REG-38; thesis check 9). An abbreviation used only once is not introduced: write the full term.
3. **Titles.**
   - Chapter titles: no abbreviations (framing § 7).
   - Subsection titles: avoid abbreviations; the approved titles already use full words.
   - The thesis title has none (D15). If the rector's order keeps «ХАІ», the Вступ must state at first use that «ХАІ» in the title denotes XAI (framing § 6).
   - Captions and table heads may use listed abbreviations.
4. **Grammar.** Abbreviations do not decline. Agreement follows the head noun:
   - «ІНС ухвалює рішення… вона» (система, feminine);
   - «ШІ згенерував» (інтелект, masculine);
   - «LLM згенерувала» (модель, feminine).

   For «BKT» (відстеження, neuter), avoid past-tense subject agreement and write «модель BKT оновила оцінку».

   No plural endings: «великі мовні моделі (LLM)», never «LLM-и» or «LLMs».
5. **Compounds.**
   - In formal statements (claims, conclusions), prefer «тьютор на основі великої мовної моделі».
   - After the term has been introduced, «LLM-тьютор» is acceptable in running text; the claims ledger already uses it.
   - Write «ШІ-грамотність» with a hyphen.
6. **Internal identifiers** (E0–E5, K1–K7, P1–P8, RQ-01…RQ-13, F1–F4, C1–C11, A-…, M-…) are designations, not abbreviations.
   - Each is defined at first use, normally in the table that introduces its family.
   - A family used in more than one section is listed in the перелік as a family, e.g. «E0–E5 – типи пояснень рішень системи».
   - Detector ids (M-…) and assumption ids (A-…) stay inside their tables and `app:errors`.
   - Identifiers do not appear in the анотація, and appear in the Вступ only where they are defined.
7. **«9 ІФО x.y.z-n»** is a code of the Standard (Додаток 14, «ІНФОРМАТИЧНА ОСВІТНЯ ГАЛУЗЬ»), not an abbreviation. Quote it verbatim and do not expand «ІФО».

### 1.2 LLM or ВММ: recommendation **LLM**
Use «велика мовна модель (англ. large language model, LLM)», then «LLM». Reasons:
1. **Approved texts already use it.**
   - The G1-approved framing (D16; `thesis-framing.md` § 3.7, § 6) introduces «LLM».
   - The claims ledger's mandatory qualifiers («симульована (на основі LLM)») and the Delphi protocol's allowed wordings use it.
   - The forbidden-phrase checks FP-09 and FP-14 in `sections.yaml` match «llm».
   - Switching to «ВММ» would reopen approved wordings and require regex changes.
2. **One convention for international AI terms.** XAI, LLM and BKT are Latin-script, and each is a term of the cited literature with no Cyrillic abbreviation fixed in the project's normative sources. Ukrainian institutional terms stay Cyrillic: ІНС, ШІ, МОН, НУШ, ЗЗСО, КМУ. The reader meets one rule rather than a mix of «XAI» and «ВММ».
3. **The regulation allows it.** REG-07 forbids non-generally-accepted abbreviations in the **title** only. In the text, any abbreviation is acceptable if expanded and listed.
4. **Reversible.** If the supervisor prefers «ВММ», the change is mechanical: replace in the text and the perелік, and adapt FP-09 and FP-14. The main session confirms with the supervisor (literature plan § 10).

### 1.3 Abbreviations for the перелік (those the plan expects in the text)

| Abbreviation | Expansion in the thesis | Note |
|---|---|---|
| ІНС | інтелектуальна навчальна система (англ. intelligent tutoring system) | do not write «ITS» in Ukrainian text |
| ШІ | штучний інтелект | — |
| XAI | пояснюваний штучний інтелект (англ. explainable artificial intelligence) | «ХАІ» only under D15's title fallback |
| LLM | велика мовна модель (англ. large language model) | § 1.2 |
| BKT | баєсівське відстеження знань (англ. Bayesian knowledge tracing) | spelling: § 12 item 1 |
| DKT | глибоке відстеження знань (англ. deep knowledge tracing) | only if used twice or more (1.2) |
| МОН | Міністерство освіти і науки України | — |
| НУШ | Нова українська школа | — |
| ЗЗСО | заклад загальної середньої освіти | — |
| КМУ | Кабінет Міністрів України | — |
| ЄС | Європейський Союз | — |
| GDPR | Загальний регламент про захист даних, Регламент (ЄС) 2016/679 (англ. General Data Protection Regulation) | the Ukrainian name is a working translation (literature plan § 5.3) |
| AI Act | Регламент (ЄС) 2024/1689 про штучний інтелект (англ. Artificial Intelligence Act) | a short label after the full first mention; never presented as binding in Ukraine |
| NIST | Національний інститут стандартів і технологій США (англ. National Institute of Standards and Technology) | — |
| ЮНЕСКО | Організація Об’єднаних Націй з питань освіти, науки і культури | — |
| HTML, CSS | мова гіпертекстової розмітки; каскадні таблиці стилів | the Standard's own wording: «мова гіпертекстової розмітки» |
| CSRF | міжсайтова підробка запиту (англ. cross-site request forgery) | 2.5, only if named |
| IQR | міжквартильний розмах (англ. interquartile range) | 3.2–3.3 |
| CREDES | настанови щодо проведення та звітування дельфійських досліджень (англ. Conducting and REporting DElphi Studies) | a proper name; the Ukrainian expansion is a working translation |

Symbols are not abbreviations and are explained at first use: W (the coefficient of concordance), κ_w, θ, P(L₀).

---

## 2. General terms

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **штучний інтелект (ШІ)** | artificial intelligence (AI) | — | anthropomorphic verbs: «ШІ розуміє / знає / думає» (FP-23) | — |
| **інтелектуальна навчальна система (ІНС)** ★ | intelligent tutoring system (ITS) | A learning system that adapts instruction to the individual learner by means of explicit models. The classic architecture has four parts: модель предметної галузі, модель учня, педагогічна модель, модель інтерфейсу. | avoid «інтелектуальна тьюторська система», «інтелектуальна навчальна програма». «Адаптивна навчальна система» is broader. | `nwana1990`, `vanlehn2011` (take the definition used in 1.2 from the source) |
| **адаптивна навчальна система** | adaptive learning system | Any system that adapts content, sequence or feedback to the learner. | not a synonym of ІНС | — |
| **велика мовна модель (LLM)** ★ | large language model | A neural language model trained on large text corpora that generates text from a prompt. | «ВММ» (§ 1.2); «нейромережа» as a synonym | `kasneci2023` |
| **генеративний штучний інтелект** ★ | generative AI | AI systems that generate text, code or images. | — | — |
| **тьютор на основі великої мовної моделі**; after introduction **LLM-тьютор** | LLM-based tutor | The chat component of «ІНС з XAI». It answers pupils' questions through an LLM, is grounded on the evidence packet and labels its replies as AI-generated. | «ШІ-вчитель», «віртуальний учитель». «Чат-бот» only for others' products. | `xai-design.md` § 7 |
| **промпт** | prompt | The instruction text sent to the LLM. | «запит» is reserved for HTTP requests | — |
| **навчальна аналітика** | learning analytics | — | — | — |
| **учні 7–9 класів**, **учень** | pupils, learner (school) | — | «школярі», «студенти» (students are at university); «здобувачі освіти» only when quoting the Standard | — |
| **рішення (системи)** | decision | The output of an adaptive procedure: a mastery estimate, a next-task recommendation, an error diagnosis. | never use «рішення» for a pupil's solution (§ 11) | — |
| **розв’язок / розв’язання (завдання)** | solution / solving (of a task) | The pupil's program and the act of writing it. | «рішення задачі», «вирішувати задачу» | `xai-design.md` E4 («Чому мій розв’язок неправильний?») |

---

## 3. Explainable AI

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **пояснюваний штучний інтелект (XAI)** ★ | explainable artificial intelligence | The field, and the property of AI systems whose decisions can be explained to the people they affect. | «пояснювальний ШІ» («пояснювальний» means "explanatory"); «зрозумілий ШІ», «інтерпретований ШІ» as synonyms | `barredoarrieta2020`, `doshi-velez2017` |
| **пояснюваність** ★ | explainability | The capacity of a system to provide explanations of its decisions to a given audience. | not a synonym of «інтерпретованість». The sources define the pair differently, so the thesis names whose definition it uses. | `barredoarrieta2020`, `lipton2018` |
| **інтерпретованість** ★ | interpretability | The degree to which a person can understand how a model produces its outputs from the model itself (its structure, rules, parameters). | «інтерпретабельність», «тлумачність» | `rudin2019`, `doshi-velez2017`, `lipton2018` |
| **інтерпретована модель** (за побудовою) ★ | interpretable (by-design) model | A model whose decision procedure is itself understandable, here BKT with four parameters and explicit rules. | «прозора модель» as a term. «Прозорі правила» is fine descriptively; framing § 3.3 uses it. | `rudin2019` |
| **прозорість** ★ | transparency | Openness about whether, when and how a system uses AI and what it does, including notices to users. It is broader than interpretability. | not a synonym of «пояснюваність» | `euaiact2024` (Art. 13, 50; benchmark), `phillips2021` |
| **апостеріорне пояснення** ★ | post-hoc explanation | An explanation produced after the decision by a separate method that approximates the model's behaviour. | «пост-хок пояснення», «постфактум-пояснення» | `lipton2018`, `guidotti2018` |
| **внутрішньо інтерпретоване пояснення**; **пояснення за побудовою** | intrinsic (ante-hoc) explanation | An explanation read directly from an interpretable model's own computation. | — | `rudin2019` |
| **локальне пояснення** ★ | local explanation | It explains one decision (E1–E5). | — | `doshi-velez2017`, `barredoarrieta2020` |
| **глобальне пояснення** ★ | global explanation | It explains how the system works in general (E0). | — | same |
| **контрастивне пояснення** ★ | contrastive explanation | It answers «чому P, а не Q?» with respect to an alternative Q. | «контрастне» (that means "high-contrast") | `lipton1990`, `miller2019` |
| **альтернатива** (у контрастивному запитанні) | foil | The outcome a contrastive question compares against. | «фойл», except when explaining the source's term in quotation marks | `lipton1990` |
| **контрфактичне пояснення** ★ | counterfactual explanation | It states a change of the inputs that would change the outcome («що зробити, щоб …»). In this system it is exact only within the learner model (claims ledger C2). | «контрфактуальне», «контрфактне» | `wachter2018` |
| **пояснення «чому не»** | why-not explanation | — | — | `lim2009`, `lim2009a` |
| **типи запитань користувача** («чому?», «чому не?», «що, якщо?», «як?») | intelligibility types; XAI question bank | A classification of users' questions used to design explanations, including the E0–E5 question column. | — | `lim2009a`, `liao2020` |
| **вірність пояснення** ★ | faithfulness | How accurately an explanation reflects the process that actually produced the decision (`xai-design.md` § 1.2). | Never «вірний» in the sense "correct". Not «достовірність», which refers to data and information. Not «точність пояснення», except when quoting NIST's "explanation accuracy". | `jacovi2020` |
| **правдоподібність пояснення** ★ | plausibility | How convincing an explanation is to a person, independently of its faithfulness. | «переконливість» as the term (acceptable as a gloss) | `jacovi2020` |
| **вірне за побудовою** (пояснення) | faithful by construction | An explanation rendered from the record of the computation that made the decision, satisfying F1–F4 (`xai-design.md` § 1.3). | Always with «тобто відтворює обчислення системи»; never about the pupil's real knowledge (claims ledger rule 8, C1) | project definition |
| **валідність** (оцінки, діагнозу) | validity | Agreement of an estimate or a diagnosis with the pupil's real knowledge or the real cause of an error. It is **not studied** in this thesis. | Do not confuse with «вірність». A faithful explanation can describe an invalid estimate. | `xai-design.md` § 1.2, § 6.5 |
| **заземлення** (відповіді LLM) | grounding | Constraining an LLM reply to the evidence the system supplies (the evidence packet). | «ґраундинг»; «обґрунтування», which means justification | `xai-design.md` § 7 |
| **заземленість** | groundedness | The property that a reply refers only to evidence items that exist in the packet, checked by the server. | ≠ вірність: «заземлене ≠ вірне» (xai-design § 7.9; FP-14) | `xai-design.md` § 1.2 |
| **маркування** (згенерованого вмісту) | labelling | Visible marking of AI-generated content, e.g. «Згенеровано ШІ, може бути неточним». | — | `euaiact2024` Art. 50 (benchmark) |
| **самопояснення LLM** ★ | LLM self-explanation | The explanation an LLM gives of its own reply (the `explanation` field). It may be unfaithful. | never «пояснення рішення» without a qualifier | `turpin2023`, `madsen2024` |
| **ланцюжок міркувань** ★ | chain of thought | — | — | `turpin2023` |
| **принципи NIST**: пояснення; змістовність; точність пояснення; межі знань | NIST principles: explanation; meaningful; explanation accuracy; knowledge limits | The four principles mapped in xai-design § 11. | The Ukrainian renderings are **provisional** until checked against the source. | `phillips2021` |
| **рівні оцінювання пояснень**: на основі застосування; за участю людей; функціональний | application-grounded; human-grounded; functionally-grounded evaluation | — | renderings provisional until checked | `doshi-velez2017` |
| **адресат пояснення** | explainee, audience | The person the explanation is rendered for (учень, учитель). | — | `conati2021` |
| **калібрування довіри** ★ | trust calibration | Aligning users' trust with the system's actual reliability. | «довіра підтверджена» (no study with people) | `zhang2020`, `lee2004` (candidates) |
| **людський нагляд** ★ | human oversight | — | — | `euaiact2024` Art. 14 (benchmark), `holstein2019` |
| **самооцінка ШІ (некалібрована)** | self-reported (uncalibrated) confidence | The LLM's own `confidence` value. It is shown only to teachers, with this label. | «впевненість моделі», «калібрована впевненість» (FP-13) | `xai-design.md` § 3 |

---

## 4. Learner modelling and adaptation

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **модель учня** ★ | learner model, student model | The system's representation of a pupil's knowledge state, per concept. | «модель студента» | `pelanek2017` |
| **моделювання учня** | learner modelling | — | — | `pelanek2017` |
| **відкрита модель учня** ★ | open learner model | A learner model made inspectable to the pupil and the teacher. | Do not abbreviate (no «OLM», «ВМУ»). | `bull2010`, `bull2016` |
| **відстеження знань** ★ | knowledge tracing | Estimating, after each observation, the probability that a learner has mastered a concept. | «трасування знань». «Трасування» is reserved for the teacher's trace view. | `corbett1995` |
| **баєсівське відстеження знань (BKT)** ★ | Bayesian knowledge tracing | A hidden-Markov model with four parameters per concept that updates the probability of mastery after each observed answer (equations B1–B5 in xai-design § 4.2). | «байєсівське» (§ 12 item 1) | `corbett1995`, `pelanek2017` |
| **параметри BKT**: апріорна ймовірність опанування P(L₀); імовірність навчання P(T); імовірність угадування P(G); імовірність випадкової помилки P(S) | prior; learn (transit); guess; slip | Values and constraints are in xai-design § 4.3. They are a-priori assumptions, not estimates. | «прослизання» for slip. Never «параметри визначено емпірично» (C1). | `corbett1995`, `baker2008` |
| **оцінка опанування** | mastery estimate | The model's current probability that a concept is mastered (mₜ, after the transition). | Never a grade (бал). «Рівень знань» is not a synonym («система точно визначає рівень знань» is forbidden, C1). E0's own phrase: «оцінка — припущення системи, а не оцінка вчителя». | `xai-design.md` § 4.2, T-11 |
| **поріг опанування (θ)** | mastery threshold | Value in xai-design § 4.3 (A-BKT-5). | — | `corbett1995` (to verify) |
| **опанування** (поняття, теми) | mastery | — | Use «опанування» consistently for the model term. «Засвоєння» is a general pedagogical word, not the model term. | — |
| **спроба** | attempt | One checked submission of code. | ≠ «спостереження» | `xai-design.md` § 4.1 |
| **спостереження** | observation | At most one counted outcome (correct or incorrect) per task (A-OBS-1). | — | `xai-design.md` § 4.1 |
| **можливість** (застосувати поняття) | opportunity | One chance to apply a concept; here, one task. | — | `pelanek2017` |
| **рівні опанування** (для учня): «Ще не розпочато», «Ще вчуся», «Майже вдається», «Опановано» | level labels | The exact UI strings (xai-design § 4.6). | No other level names (P-5). | — |
| **граф передумов** | prerequisite graph | — | — | `doignon1999` |
| **поняття** (вузол графа) | concept | The unit of the model. | ≠ «тема», which is a curriculum unit | — |
| **добір завдань** | task selection | Choosing the next task by explicit rules. | The system «рекомендує», never «призначає» (C2). | — |
| **рекомендація наступного завдання** | next-task recommendation | — | «оптимальна траєкторія навчання» (C2, forbidden) | — |
| **селектор** | selector | The rule-based procedure `select_next` (xai-design § 5). | — | — |
| **запис рішення** | decision record | The record from which an explanation is rendered: rule, candidates, exclusions, parameters. | — | `xai-design.md` § 5 |
| **відтворення** (рішення) | replay | Recomputing a decision from the stored inputs (F3). | «реплей» | `xai-design.md` § 1.3 |
| **трасування** (подання для вчителя) | trace (teacher view) | All steps of the BKT update shown to the teacher. | — | `xai-design.md` § 10 |
| **застрягання** | being stuck | The selector's rule R-3 (threshold in xai-design § 5). | The literature term «wheel-spinning» has a different definition. | `beck2013` |
| **глибоке відстеження знань (DKT)** | deep knowledge tracing | — | — | `piech2015` |
| **рейтинг Ело** | Elo rating | — | — | `pelanek2016` |

---

## 5. Errors, feedback and pedagogy

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **діагностика помилок** | error diagnosis | Identifying the type of error in a submission by deterministic rules (E4). | «система розуміє причину помилки» (C3, forbidden) | `xai-design.md` § 6 |
| **детектор помилки**; **правило діагностики** | detector; diagnosis rule | — | — | `xai-design.md` § 6 |
| **каталог типових помилок** | catalogue of typical errors | `app:errors`. | «типові помилки з каталогу», never «всі помилки» (C3) | — |
| **помилка** | error | An observable fault in code or output. | ≠ «хибне уявлення» | — |
| **хибне уявлення** ★ | misconception | A learner's incorrect understanding of a concept that can cause errors. | «міскончепція» | `qian2017` |
| **труднощі** (навчання програмування) | difficulties | Broader: any obstacle in learning. | — | `qian2017` |
| **синтаксична помилка**; **помилка часу виконання**; **логічна помилка** | syntax error; runtime error; logic error | The three classes named by the Standard: «розрізняє синтаксичні, логічні помилки і помилки часу виконання» (9 ІФО 2.2.2-2). | Use the Standard's wording in the thesis. The UI text says «Помилка під час виконання». | `kmu898-2020` |
| **повідомлення про помилку** | error message | — | — | `becker2019` |
| **помилка на одиницю** | off-by-one error | — | — | `qian2017` |
| **уявна машина** ★ | notional machine | — | The supervisor's course also uses «уявна машина». | `sorva2013` |
| **новачок у програмуванні** | novice programmer | — | — | — |
| **зворотний зв’язок** ★ | feedback | — | «фідбек» | `hattie2007` |
| **формувальний зворотний зв’язок**; **формувальне оцінювання** ★ | formative feedback; formative assessment | — | — | `shute2008`, `black1998` |
| **три запитання зворотного зв’язку** (мета, поступ, наступні кроки) | feed up / feed back / feed forward | The feedback roles used in xai-design § 3. | The Ukrainian wording is **provisional**; quote the source. | `hattie2007` |
| **підказка**; **драбина підказок** | hint; hint ladder | Graded hints; the levels are in xai-design § 7.5. | — | `aleven2016`, `liffiton2023` |
| **педагогічна підтримка** (англ. scaffolding) ★ | scaffolding | Temporary support that is gradually withdrawn. | «скафолдинг». «Риштування» only as a quoted metaphor. | `wood1976` |
| **когнітивне навантаження** ★ | cognitive load | — | — | `sweller1988` |
| **конструктивне узгодження** ★ | constructive alignment | Aligning outcomes, learning activities and assessment. | — | `biggs1996` |
| **ШІ-грамотність** ★ | AI literacy | The competencies to understand, critically evaluate and use AI. | «методика підвищує ШІ-грамотність» (C10, forbidden) | `long2020` |
| **пояснення як об’єкт навчання** | explanations as learning objects | Methodology principles M-P3 and M-P4 (claim C10). | — | `lesson-methodology.md` |
| **PRIMM** | Predict–Run–Investigate–Modify–Make | A sequence for school programming lessons. | Any Ukrainian gloss is provisional. | `sentance2019` |

---

## 6. Components of the LLM tutor and their safety

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **пакет доказів**; **доказ** (елемент пакета) | evidence packet; evidence item | The structured data the system sends to the LLM. Each item has an id. | — | `xai-design.md` § 7 |
| **перевірка посилань на докази** | reference validation | A server-side check that the evidence ids the reply cites exist (V-1..V-3). | — | `xai-design.md` § 7.4 |
| **запобіжник** ★ | guardrail | A rule outside the model that limits what the tutor may output. | «запобіжник унеможливлює…»: say «зменшує ризик» (C4) | `liffiton2023` |
| **запобіжник виводу** | output guard | It replaces replies that show signs of a full solution. | — | `xai-design.md` § 7.6 |
| **ін’єкція промпту** ★ | prompt injection | Input text that tries to override the system's instructions. | «тьютор захищений від маніпуляцій» (C4, forbidden) | `greshake2023` |
| **розмежування** (тексту учня) | delimiting | Wrapping pupil text in per-request random boundaries. | — | `xai-design.md` § 7.7 |
| **маскування персональних даних** | PII redaction | A heuristic and a *should* feature. | «маскування гарантує…» (C7, forbidden) | `xai-design.md` § 7 |
| **тьютор на правилах** (резервний) | rule-based (fallback) tutor | A deterministic tutor used when the LLM is unavailable, fails or is blocked. | «рівноцінний LLM-тьютору» (C8, forbidden) | `xai-design.md` § 7.10 |
| **позначки** in the UI: «Згенеровано ШІ, може бути неточним»; «Підказка системи (без ШІ)»; «Відповідь ШІ замінено підказкою системи» | labels | Exact strings in xai-design § 7.8. Quote them exactly as rendered. | — | — |

---

## 7. Delphi study and evaluation

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **метод Дельфі**; **дельфійська експертиза** ★ | Delphi method; Delphi study | An iterative, anonymous survey of a panel, with controlled feedback between rounds, aimed at establishing consensus or its absence. | «метод Делфі» (spelling). «Дельфійський метод» is acceptable. | `dalkey1963`, `linstone1975`, `okoli2004` |
| **симульована (на основі LLM) дельфійська експертиза** ★ | simulated (LLM-based) Delphi study | The thesis's procedure: a panel of LLM agents rates the proposals under a pre-registered protocol. | Never without «симульована». Never «думка експертів». | `delphi-protocol.md` |
| **симульована панель**; **учасник симульованої панелі** | simulated panel; panelist | — | «експерт», «незалежний експерт» (FP-09, FP-10). «Панеліст» is acceptable in 3.2 after «учасник симульованої панелі» has been introduced. | — |
| **персона** | persona | A professional role description given to a panelist. It is not a person. | «представник професійної групи» (personas do not represent real groups; delphi-protocol § 14.2) | `delphi-protocol.md` |
| **раунд**; **пункт** (інструменту); **пропозиція** (P1–P8) | round; item; proposal | — | — | `delphi-protocol.md` |
| **консенсус** ★ | consensus | Agreement that meets the pre-registered criterion (delphi-protocol § 6.4, § 11.2). | For this panel always «консенсус симульованої панелі», never «консенсус експертів / фахівців» (sections.yaml s3-2, s3-3). | `diamond2014`, `vondergracht2012` |
| **стабільність** (оцінок) ★ | stability | Little change of the rating distribution between rounds (criterion in delphi-protocol § 11.3). | — | `vondergracht2012` |
| **контрольні пункти** ★ | sentinel items | Deliberately weak proposals used to detect acquiescence. | «пастки» | `delphi-protocol.md` |
| **контрольований зворотний зв’язок** | controlled feedback | — | — | `dalkey1963` |
| **попередня реєстрація** (протоколу) ★ | pre-registration | — | — | — |
| **повторне оцінювання (тест-ретест)** | test–retest | — | — | `cohen1968` |
| **індекс конформності** | conformity index | Defined in delphi-protocol. | — | — |
| **доцільність** | appropriateness | The rated construct. An LLM rating is an in-role estimate of plausibility (delphi-protocol T12). | Never «ефективність». Never «доведено доцільність» (C11). | — |
| **коефіцієнт конкордації Кендалла (W)** | Kendall's coefficient of concordance | — | — | `kendall1939` |
| **зважений коефіцієнт каппа Коена (κ_w)** | Cohen's weighted kappa | — | — | `cohen1968` |
| **медіана**; **міжквартильний розмах (IQR)** | median; interquartile range | — | — | `hyndman1996` |
| **догідливість** (LLM) ★ | sycophancy | An LLM's tendency to agree with the view of the user or of the material. | — | `sharma2024` |
| **самоперевага оцінювача** ★ | self-preference | LLM evaluators favour their own generations. | — | `panickssery2024` |
| **LLM як оцінювач** ★ | LLM-as-a-judge | — | — | `zheng2023` |
| **моделі Claude трьох рівнів (tiers) одного постачальника** | model tiers of one vendor | The mandatory description of the panel's models (claims ledger C11). | «моделі різних родин» (FP-11) | — |
| **«кремнієві вибірки»** | silicon samples | Quote it as the source's term. | — | `argyle2023` |

---

## 8. Evidence labels and research design

| Term (UA) | English | Working definition | Avoid / do not confuse | Source |
|---|---|---|---|---|
| **синтетичні учні**; **синтетичні дані** ★ | synthetic learners; synthetic data | Generated by the simulation (WP9). They are not real pupils. | A mandatory label (claims ledger rule 4). «Реальні учні» is a warning in 2.6. | `kaser2024` |
| **технічна валідація** | technical validation | Automated tests plus the synthetic-learner simulation. | not «апробація», not «експеримент» | — |
| **автоматизоване тестування**; **розроблення через тестування** ★ | automated testing; test-driven development (TDD) | — | — | — |
| **трасування вимог**; **матриця трасування** | requirements traceability; traceability matrix | — | ≠ «трасування» in the teacher view (§ 4): the context disambiguates | `docs/specs/traceability.csv` |
| **гіпотеза дослідження** | research hypothesis | The approved term since D51 item 7 (the author renamed «робоче припущення»; supersedes G1-2). Its clauses (а), (б) are software properties checked by tests and simulation, (в) a judgement of the simulated panel (D54 (4)); no pedagogical experiment is claimed. | «робоче припущення» (FP-24, inverted) | `thesis-framing.md` § 3.5 |
| **матеріал дослідження** | research material | — | — | REG-23 |
| **твердження** (C1–C11) | claim | — | — | `claims-ledger.md` |
| **припущення** (A-…) | assumption | Labelled as an assumption wherever it appears (REG-05). | — | `xai-design.md` § 14 |
| **ілюстративно** | illustrative | Marks mock-up texts that are not system output (AIP-09). | Never present a mock-up as output. | `xai-design.md` conventions |
| **пілотне дослідження**; **педагогічний експеримент** | pilot study; pedagogical experiment | Future work only. | FP-06; «апробовано» (FP-08) | — |
| **упровадження** | implementation in schools | Not done: «Упровадження … не здійснювалося». | «впроваджено», «акт впровадження» (FP-07) | `thesis-framing.md` § 3.9 |
| **обмеження дослідження** | limitations | — | — | — |

---

## 9. Curriculum terms (exact names)

| Term (UA) | Note | Source |
|---|---|---|
| **Державний стандарт базової середньої освіти** (ДС) | Approved by постанова КМУ № 898. Its title is taken from the act (literature plan § 5.2). | `kmu898-2020` |
| **Типова освітня програма** | наказ МОН № 235 in the redaction of № 1430 (2026) | `top1430-2026` |
| **модельна навчальна програма «Інформатика. 7–9 класи»** | six programmes; each title is taken from its title page | `ryvkind2023` … `pasichnyk2023` |
| **обов’язкові результати навчання** | the Standard's term; codes «9 ІФО x.y.z-n» are quoted verbatim | `kmu898-2020` |
| **інформатична освітня галузь** | the heading of Додаток 14 | `kmu898-2020` |
| **змістова лінія**; **наскрізна змістова лінія** «робота з наборами однотипних об’єктів» | the letter's wording, quoted verbatim | `mon-letter-2026` |
| **теми (D18)**: «Розгалуження»; «Повторення»; «Опрацювання списків як наборів однотипних об’єктів» | Exact names. The entry nodes are змінні, типи даних, введення / виведення. | `decisions.md` D18 |
| **Нова українська школа (НУШ)**; **базова середня освіта** (5–9 класи); **заклад загальної середньої освіти (ЗЗСО)** | — | — |

---

## 10. System-specific names (must match the software)

| Name | Rule | Owner |
|---|---|---|
| **«ІНС з XAI»** (final name, D45; replaces the working name «ІНС з XAI» of D17) | In running text: «система «ІНС з XAI»». Inside a quotation the nested form is «… „ІНС з XAI“ …» (style guide § 3). The public repository is `ins-xai` (D45). | D45 |
| E0–E5 questions: «Як працює система?»; «Чому система вважає, що я (не) опанував тему?»; «Чому це завдання, а не інше?»; «Що зробити, щоб опанувати тему?»; «Чому мій розв’язок неправильний?»; «Чому тьютор так відповів?» | quoted exactly (xai-design § 3) | xai-design |
| page «Як працює ШІ» (`/about-ai`); panel «Чому це завдання?»; «Твої дані» | UI names as rendered. The thesis quotes them from the screenshots. | Track S |

UI strings are owned by Track S (`Project/templates`, `explain.py`). If they change, the thesis quotes the version shown in its screenshots, and this table is updated.

---

## 11. Terms to avoid (consolidated)

| Avoid | Use | Why |
|---|---|---|
| вірний, вірно (in the sense "correct") | правильний, правильно | «вірність» is reserved for faithfulness (§ 3) |
| рішення задачі; вирішувати задачу | розв’язок / розв’язання задачі; розв’язувати задачу | «рішення» = the system's decisions (§ 2) |
| пояснювальний ШІ | пояснюваний ШІ | meaning; the title's wording (D15) |
| інтерпретабельність | інтерпретованість | — |
| контрастне пояснення | контрастивне пояснення | «контрастний» means "high-contrast" |
| контрфактуальне, контрфактне | контрфактичне | consistency with the specs |
| пост-хок, постфактум-пояснення | апостеріорне пояснення | — |
| ґраундинг | заземлення | — |
| байєсівське | баєсівське | consistency; pending (§ 12) |
| ВММ | LLM | § 1.2 |
| ХАІ (in the text) | XAI | REG-07, D15 |
| інтелектуальна тьюторська система | інтелектуальна навчальна система | calque |
| трасування знань | відстеження знань | — |
| міскончепція | хибне уявлення | — |
| скафолдинг | педагогічна підтримка (scaffolding) | — |
| фідбек | зворотний зв’язок | — |
| експерти (about the panel) | учасники симульованої панелі | FP-09 |
| впевненість моделі | самооцінка ШІ (некалібрована) | FP-13 |
| ефективність системи / методики | the property itself, or nothing | FP-03; no effectiveness is studied |
| робоче припущення (for the Вступ component) | гіпотеза дослідження | FP-24 (inverted by D51 item 7) |
| даний (= цей) | цей, зазначений | calque |
| являється, являє собою | є, становить | calque |
| у відповідності з, згідно (+ dative) | відповідно до, згідно з | — |
| співпадати | збігатися | — |
| слідуючий | наступний | — |
| на протязі | протягом | — |
| приймати участь | брати участь | — |
| в якості | як | — |
| в залежності від | залежно від | — |
| на сьогоднішній день | нині, сьогодні | — |
| дебаг, баг | налагодження, помилка (дефект) | — |
| імплементувати | реалізувати | — |
| юзер | користувач | — |
| датасет | набір даних | — |
| фреймворк (conceptual) | рамка, концептуальна модель | «вебфреймворк Flask» is fine for software |
| тренувати модель | навчати модель | — |
| галюцинації (as a term) | недостовірні (вигадані) твердження, «так звані галюцинації» | an informal metaphor |

---

## 12. Open terminology decisions for the main session

1. **«баєсівське» vs «байєсівське».** Recommendation: **«баєсівське»**.
   - `thesis-framing.md` § 3.7 (approved, D16) and the task brief use it. `claims-ledger.md` C1 (generated by `scripts/spec/make_claims.py`) uses «байєсівське».
   - Decide once, then:
     - update the ledger's CLAIMS table;
     - add the chosen form to the spelling whitelist if the TeXstudio dictionary flags it;
     - add «баєс» to the pupil-text stem list P-3 (xai-design § 9.2, `explain.py`) next to «байєс».
2. **LLM vs ВММ.** Recommendation: LLM (§ 1.2). Confirm with the supervisor.
3. **The short label for Regulation (EU) 2024/1689.** Recommendation: «AI Act» after the full first mention. This matches the `sections.yaml` s1-4 regex.
4. **Ukrainian renderings to fix after reading:** the NIST principles (`phillips2021`), the evaluation levels (`doshi-velez2017`), the three feedback questions (`hattie2007`), the PRIMM stages (`sentance2019`).
5. **Identifier families in the перелік** (§ 1.1 item 6): confirm that E0–E5, K1–K7, P1–P8, RQ-01…RQ-13, F1–F4 and C1–C11 are listed as families. The thesis abbreviation check (check 9) needs a whitelist pattern for identifiers.
