# Thesis framing (gate G1)

> **G1 outcome (2026-11-27, D15–D19):** approved as drafted; title in full wording (D15, supervisor to submit); system name «Поясни» (D17), replaced by the final name «ІНС з XAI» (D45, 2026-12-01); topics «Розгалуження» → «Повторення» → «Опрацювання списків як наборів однотипних об’єктів» (D18). The former TOPIC-TBD slots below are resolved (filled in 2026-12-01) to these topics (variables, types and input–output are the entry nodes; HTML/CSS is the named first extension and is not implemented).


- Status: **approved at G1 (2026-11-27, D15–D19; relabelled 2026-12-01 from «DRAFT for G1»)**. The user approved the items in section 9 («G1 decisions») as drafted. This file is the binding source for the Вступ, the анотації, the ВИСНОВКИ and `my_thesis/specs/sections.yaml`.
- Author of the draft: the spec-framing agent (claude-opus-5-5, effort max), 2026-11-26/27. Every statement below must still be verified by the author (D1).
- Binding inputs:
  - decisions D1–D14 (`docs/logs/decisions.md`);
  - REG-01..77 (`docs/specs/regulation-requirements.md`, exact text in `materials/regulations/kdpu-kr-2026/text.md`, pp. 17–19);
  - AIP-01..11 (`docs/specs/ai-policy-requirements.md`);
  - Закон № 4742-IX, ст. 8 (`common/law.txt`, l. 174–196);
  - the master plan (`docs/plans/2026-11-26-master-plan.md`), sections «Thesis framing», «Thesis structure and budget», «XAI design» and the amendments at its end.
- Companion files:
  - `docs/specs/topic-criteria.md` (task 4; Delphi proposal P2);
  - `my_thesis/specs/sections.yaml` (section budget, labels, tasks, claims).

**Legend**
- `[cand: Author Year — to verify]`: a candidate source. It is not verified and must not be cited until `materials/sources/<key>/meta.json` and `notes.md` exist.
- **stored**: a copy exists in the repository (path given). The `materials/sources/` record is still to be created.
- `TOPIC-TBD`: depended on the topic choice. Resolved at G1 (D18, 2026-11-27): «Розгалуження» (7 кл.) → «Повторення» (7–8 кл.) → «Опрацювання списків як наборів однотипних об’єктів» (9 кл.); see `topic-criteria.md`.
- `\nX`: a number that must come from a generated macro (`my_thesis/generated/macros.tex`). The names are proposals for `gen_macros.py` (Phase 2). Numbers are never typed into the Вступ, анотації or висновки (plan, check 5). Macros must also supply the agreeing noun form (1 тест / 2 тести / 5 тестів).

---

## 1. What changed against the master-plan framing table (critical review)

| # | Master plan | Problem | Change here |
|---|---|---|---|
| 1 | Task 1 «проаналізувати зміст … і обґрунтувати критерії вибору тем» spans 1.1 and 2.1 | It mixes analysis (Ch. 1) with design (Ch. 2), so one conclusion item would have to report two different results. The criteria are a novelty item and a Delphi proposal (P2), so they deserve a task of their own. | Split into T1 (1.1, analysis) and T4 (2.1, criteria and choice) |
| 2 | Task 3 covers 1.3–1.5 | Fine in content, but 1.4 and 1.5 are merged by the new budget | T3 → 1.3–1.4; the norms go into 1.4 together with the derived requirements for explanations |
| 3 | 7 tasks | After change 1 there are 8. Each task now lies inside **one** chapter, and the task wordings can become section titles (regulation p. 18: «саме ці формулювання стають назвами розділів і параграфів») | 8 tasks, each mapped to its sections and to exactly one conclusion item (§ 4.3) |
| 4 | «Робоче припущення … (rename to «гіпотеза» only if REG requires it)» | Checked: the regulation never mentions «гіпотеза» (nor «наукова новизна», nor «анотація»). REG-05 and ст. 8 ч. 2 of the law require assumptions to be marked as such. | Keep «робоче припущення» (G1-2). Make every clause testable by the planned evidence; clause (в) refers to the pre-registered Delphi criteria without restating numbers that `delphi-protocol.md` owns |
| 5 | Novelty «модель пояснень …», «адаптований протокол …» | «Дістала подальшого розвитку» needs a named base, otherwise a reviewer asks "development of what?" | Each item names its base (candidate sources); a fallback wording with «обґрунтовано» is given if the base cannot be verified (G1-5) |
| 6 | «Публікації (A, B)» | A and B are systematic reviews of teaching **HTML/CSS**. They do not contain the thesis's XAI results. Saying that «основні положення роботи відображено» in them would overclaim. | Present A and B as earlier results of the author that are reused in the thesis, with the reuse points named (G1-7) |
| 7 | — | The title in `тема.txt` contains «хаі». REG-07 (MUST) forbids non-generally-accepted abbreviations in the title, and the official title is frozen by the rector's order (REG-08; order by 07 December, faculty extract by 30 November, REG-75) | **Urgent G1-1**: ask the supervisor now. D4 stays the user's decision. |
| 8 | Legacy draft (`materials/legacy/draft-accepted.txt`): мета «підвищення ефективності навчання …», гіпотеза «сприятиме підвищенню навчальних досягнень та мотивації» | These claim effects that no planned evidence can support (no pilot) | Dropped; replaced by the aim, assumption and non-claims below |
| 9 | Structure table ≈ 85 pp | D5: 60–70 pp | Rebalanced in `sections.yaml` (`cuts:`): 1.4 + 1.5 merged; requirements moved to the end of 1.4; error detectors joined 2.3; Delphi results, discussion and limitations merged (3.3) |
| 10 | «Умовні позначення» | The regulation's term is «ПЕРЕЛІК УМОВНИХ СКОРОЧЕНЬ» (REG-09, REG-38) | Use the regulation's term |

---

## 2. Вступ: required components and their order

Regulation pp. 17–18 fixes the order of the components it lists («в такій послідовності», REG-19). Components that the regulation does not list (D2, the law, the AI policy) are inserted without changing the relative order of the listed ones. The Вступ must **end** with the structure paragraph (REG-27).

| # | Component (heading in the Вступ) | Basis | Modality | Produced by | Check |
|---|---|---|---|---|---|
| 1 | Актуальність теми | REG-19, REG-20 | MUST | drafted from § 3.1, verified by the author | plan check 4 |
| 2 | Мета і завдання дослідження (since D51 item 6: two paragraphs with bold labels, «**Мета дослідження**~– …» and «**Завдання дослідження**:» + list) | REG-21 | MUST | § 3.2–3.3 | the aim does not start with «Дослідження…/Вивчення…»; tasks ↔ sections ↔ conclusions (§ 4.3) |
| 3 | Об’єкт і предмет дослідження (since D51 item 6: two paragraphs, «**Об’єкт дослідження**~– …», «**Предмет дослідження**~– …») | REG-22 («можуть») | MAY → **include** (the defence talk must name them, REG-77) | § 3.4 | subject ⊂ object (§ 4.1) |
| 4 | Гіпотеза дослідження (renamed from «Робоче припущення дослідження» by the author, D51 item 7; supersedes G1-2) | not in REG; REG-05, ст. 8 ч. 2 (assumptions must be marked) | optional → **include** | § 3.5 | testability table § 3.5 |
| 5 | Матеріал дослідження | REG-23 («за потреби») | MAY → **include** (G1-11): it states openly which data are synthetic or simulated | § 3.6 | — |
| 6 | Методи дослідження | REG-24 («за потреби»); each method must say what it studied | MAY → **include** | § 3.7 | method ↔ task table § 3.7 |
| 7 | Наукова новизна одержаних результатів | D2 (not in REG; REG-04 «принципово новий матеріал») | added | § 3.8 | forbidden «уперше»/«вперше» (sections.yaml) |
| 8 | Практичне значення одержаних результатів | REG-25 | MUST | § 3.9 | no «впроваджено», «акт/довідка про впровадження», no measured effect |
| 9 | Публікації | REG-26 («може»), REG-55 (own publications go into the bibliography), D11 | **include**; **no** «Апробація» paragraph (no talks, D11); **no** indexing claims until verified (D11) | § 3.10 | plan check 13 |
| 10 | Особистий внесок здобувача | D10; ст. 8 ч. 5; AIP-08 | include | § 3.11 | plan check 13 |
| 11 | Використання власних раніше опублікованих результатів | ст. 8 ч. 6; REG-69 | MUST (law) | § 3.12 | plan check 13 |
| 12 | ~~Внесок інших осіб~~ — **removed** by the author (D51 item 8; D54 (2): deleted with no mention elsewhere) | ст. 8 ч. 5 | — | § 3.13 | — |
| 13 | Використання технологій штучного інтелекту | ст. 8 ч. 4; AIP-05..07 | MUST (law, AI policy) | **generated** from `docs/logs/ai-use/*.jsonl` (§ 3.14); never written by hand | plan check 14 |
| 14 | Структура та обсяг роботи | REG-27 | MUST, last paragraph | **generated** from counters (§ 3.15) | plan checks 4, 5 |

Notes.
- **«Гіпотеза» vs «робоче припущення» (superseded by D51 item 7: the author renamed the component «Гіпотеза дослідження»; the clauses stay what the evidence can test: (а), (б) software properties checked by tests and simulation, (в) a judgement of the simulated panel, D54 (4)). Original reasoning, kept for the record:** `grep` over the regulation text finds no «гіпотез». The only related rule is REG-05: «У разі наведення припущень чи недоведених тверджень про це має бути зазначено в роботі». So a hypothesis is **not required**, and a clearly labelled working assumption is permitted.
  - A classical pedagogical hypothesis is normally tested by a pedagogical experiment, and this work has none.
  - Calling the statement «робоче припущення» keeps the wording honest.
- **Appendix references in the Вступ.** Appendices are ordered by their first reference (REG-59). The Вступ should therefore reference only `app:publications` (Публікації) and `app:ai-use` (ШІ paragraph). Other appendices are referenced from Chapters 1–3 so that their order follows the text.
- **Анотація** (D2) is a front-matter element, not part of the Вступ. Its spec is in § 3.16.
- **Chapter prefaces** (REG-13, MAY) are not planned. Each chapter starts directly with its first subsection, after at most a 2–3-sentence lead.

---

## 3. Drafts (Ukrainian thesis wording)

### 3.1 Актуальність теми: argument outline

The актуальність (≈ 1,5–2 pages) must show, on the basis of Ukrainian and foreign literature (REG-20):
- the essence and state of the problem;
- what has already been solved;
- the grounds for the topic;
- the need for the study.

Each claim below lists the evidence it needs. Only **stored** items are verified now; every `[cand: …]` must be checked before it is cited.

| # | Claim (UA gist) | Evidence kind | Candidate / stored support |
|---|---|---|---|
| A1 | Засоби ШІ, зокрема тьютори на основі великих мовних моделей, входять у шкільне навчання інформатики. МОН відносить свідоме, критичне й відповідальне використання ШІ до завдань курсу інформатики та застерігає, що безконтрольне генерування коду може перешкоджати розвитку алгоритмічного мислення | normative (stored) + literature | **stored:** МОН, методичні рекомендації 2026/2027, інформатика (`materials/curriculum/letter-mon-2026-informatics/text.md`, сторінки 4–5 витягу); `[cand: Kasneci et al. 2023 — to verify]`, `[cand: Prather et al. 2023 — to verify]`, `[cand: Denny et al. 2024 — to verify]` |
| A2 | ІНС ухвалюють адаптивні рішення (оцінювання опанування, добір завдань, діагностика помилок), і за даними метааналізів можуть підтримувати індивідуалізовану практику. This is context from others' studies, never a claim about this system. | literature | `[cand: VanLehn 2011 — to verify]`, `[cand: Kulik & Fletcher 2016 — to verify]` |
| A3 | Рішення адаптивних систем і особливо відповіді LLM непрозорі для учнів і вчителів. «Самопояснення» LLM можуть не відображати фактичного обчислення, а показ некаліброваної «впевненості» може вводити в оману | literature + software audit | `[cand: Turpin et al. 2023 — to verify]`, `[cand: Jacovi & Goldberg 2020 — to verify]`, `[cand: Lipton 2018 — to verify]`. The starting state of `Project/` (the "XAI" block is the LLM's self-report with an uncalibrated `confidence`; master plan «Project gaps») may be described as the initial state of the software. |
| A4 | Генеративна допомога без педагогічних запобіжників може шкодити навчанню | literature | `[cand: Bastani et al. 2025 — to verify]` |
| A5 | Нормативно-етичні орієнтири вимагають прозорості, людського нагляду й пояснюваності ШІ в освіті, а також захисту персональних даних дітей | normative | `[cand: Regulation (EU) 2024/1689 (AI Act) — to verify articles and timeline]`. **Framing:** for Ukraine this is a benchmark (European integration), not binding law, and the text must say so. `[cand: UNESCO 2023 guidance on generative AI in education — to verify]`; `[cand: розпорядження КМУ № 1556-р (Концепція розвитку ШІ) — to verify]`; `[cand: Закон України «Про захист персональних даних» — to verify]`; **stored:** лист МОН (неприпустимо передавати системам ШІ персональні дані; добирати інструменти, що не вимагають розкриття особистої інформації учнів) |
| A6 | Державний стандарт і рекомендації МОН цінують пояснення й обґрунтування рішень, тож пояснення рішень системи можуть працювати на обов’язкові результати навчання і ШІ-грамотність. Examples: «якщо, то» / «що треба зробити, щоб» (6 ІФО 1.3.1-3); причинно-наслідкові зв’язки в готовій моделі (9 ІФО 1.3.2-1); обмеженість моделей (9 ІФО 1.3.1-6); розрізнення синтаксичних, логічних помилок і помилок часу виконання (9 ІФО 2.2.2-2). МОН: «Основну увагу слід приділяти … обґрунтуванню прийнятих рішень» | normative (stored) | **stored:** ДС 898, додаток 14 (`materials/curriculum/ds898/informatics_app13-14.md`); лист МОН (сторінка 2 витягу) |
| A7 | **Gap**: дослідження пояснюваного ШІ в освіті здебільшого стосуються [вищої освіти / навчальної аналітики / відкритих моделей учня]; пояснюваних рішень ІНС для інформатики основної школи і заземлених пояснень LLM-тьюторів у проаналізованих джерелах обмаль | logged search (Track L) | `[cand: Khosravi et al. 2022 — to verify]`, `[cand: Conati et al. 2021 — to verify]`. **Rule:** state it as «у проаналізованих \nGapSources джерелах (пошук від …, протокол у `materials/searches/…`) не виявлено …»; never «досліджень немає» |
| A8 | Попередні дослідження автора [A; B] показали брак емпіричних досліджень навчання змісту інформатики (вебдизайну) в закладах середньої освіти, поширеність синтаксичних труднощів (за A – у 5 з 8 досліджень) і те, що негайний зворотний зв’язок і поступове ускладнення завдань входили до складу успішних комплексних втручань (окремо їхню ефективність не перевіряли; висновки попередні, вибірки – учні 15–17 років, HTML/CSS). This motivates transparent automated feedback and an honest evaluation design. | own publications (stored; reuse flagged) | **stored:** A (8 досліджень 2007–2023; синтаксичні труднощі у 5 з 8), B (9 досліджень 2007–2024; «nascent state»), `publications/*.pdf` |
| A9 | (optional, conventional) **Суперечності** (see below) | synthesis of A1–A8 | — |
| A10 | Отже, актуальною є проблема проєктування ІНС для навчання інформатики учнів 7–9 класів, адаптивні рішення якої можна вірно пояснити учням і вчителям, і методики використання таких пояснень у навчанні | conclusion | — |

Optional «суперечності» (UA, if the supervisor expects them):
> Актуальність дослідження зумовлена суперечностями між:
> – поширенням засобів штучного інтелекту в навчанні інформатики та непрозорістю їхніх рішень для учнів і вчителів;
> – нормативно-етичними вимогами до прозорості й людського нагляду за системами штучного інтелекту в освіті та браком проєктних рішень інтелектуальних навчальних систем, що забезпечують вірність пояснень;
> – вимогою чинних програм пояснювати й обґрунтовувати рішення та використанням підказок штучного інтелекту як «чорної скриньки».

### 3.2 Мета

> **Мета дослідження** – теоретично обґрунтувати, спроєктувати й розробити інтелектуальну навчальну систему з пояснюваними рішеннями для навчання інформатики учнів 7–9 класів і методику її використання та здійснити їх попереднє оцінювання засобами технічної валідації та симульованої (на основі великих мовних моделей) дельфійської експертизи.

### 3.3 Завдання

> Для досягнення мети визначено такі **завдання**:
> 1. Проаналізувати зміст навчання інформатики учнів 7–9 класів у чинних нормативних документах, вікові особливості учнів і типові труднощі, яких вони зазнають під час навчання.
> 2. Схарактеризувати інтелектуальні навчальні системи, моделі учня й тьютори на основі великих мовних моделей та виявити ризики, пов’язані з непрозорістю їхніх рішень.
> 3. Систематизувати концепції пояснюваного штучного інтелекту, підходи до оцінювання пояснень і досвід їх застосування в освіті та з урахуванням нормативно-етичних вимог до прозорості штучного інтелекту сформулювати вимоги до пояснень рішень інтелектуальної навчальної системи.
> 4. Обґрунтувати критерії вибору навчального змісту для демонстрації пояснюваних рішень інтелектуальної навчальної системи та за ними обрати теми курсу інформатики 7–9 класів.
> 5. Спроєктувати модель пояснень рішень інтелектуальної навчальної системи, що ґрунтується на інтерпретованій моделі учня, прозорих правилах добору завдань і діагностики помилок та заземлених і маркованих відповідях тьютора на основі великої мовної моделі.
> 6. Розробити програмну реалізацію системи та перевірити коректність її рішень і вірність пояснень засобами автоматизованого тестування й симуляції синтетичних учнів.
> 7. Розробити методику використання системи на уроках інформатики в 7–9 класах, у якій пояснення рішень системи є об’єктами навчання.
> 8. Здійснити попереднє оцінювання запропонованих рішень методом симульованої (на основі великих мовних моделей) дельфійської експертизи та визначити межі обґрунтованості його результатів.

Mapping (the full table with claims and evidence is in § 4.3):

| Task | Sections (ids in `sections.yaml`) | Section titles (they echo the task, regulation p. 18) | ВИСНОВКИ item |
|---|---|---|---|
| T1 | 1.1 | «Зміст навчання інформатики учнів 7–9 класів, вікові особливості учнів і типові навчальні труднощі» | 1 |
| T2 | 1.2 | «Інтелектуальні навчальні системи, моделі учня й тьютори на основі великих мовних моделей: ризики непрозорості рішень» | 2 |
| T3 | 1.3, 1.4 | «Концепції пояснюваного штучного інтелекту та підходи до оцінювання пояснень»; «Пояснюваний штучний інтелект в освіті та вимоги до пояснень рішень інтелектуальної навчальної системи» | 3 |
| T4 | 2.1 | «Критерії вибору навчального змісту для демонстрації пояснюваних рішень» | 4 |
| T5 | 2.2, 2.3, 2.4 | «Модель пояснень рішень інтелектуальної навчальної системи»; «Інтерпретована модель учня, добір завдань і діагностика помилок»; «Заземлення й маркування відповідей тьютора на основі великої мовної моделі» | 5 |
| T6 | 2.5, 2.6 | «Архітектура та програмна реалізація системи»; «Технічна валідація: автоматизоване тестування й симуляція синтетичних учнів» | 6 |
| T7 | 3.1 | «Методика використання системи на уроках інформатики в 7–9 класах» | 7 |
| T8 | 3.2, 3.3 | «Організація симульованої дельфійської експертизи»; «Результати симульованої експертизи, їх обговорення та обмеження дослідження» | 8 |

Chapter titles (sentence case here; the class typesets them):
- РОЗДІЛ 1. Теоретичні засади застосування пояснюваного штучного інтелекту в інтелектуальних навчальних системах з інформатики.
- РОЗДІЛ 2. Проєктування та розроблення інтелектуальної навчальної системи з пояснюваними рішеннями.
- РОЗДІЛ 3. Методика використання системи та симульоване експертне оцінювання запропонованих рішень.

### 3.4 Об’єкт і предмет

> **Об’єкт дослідження** – процес навчання інформатики учнів 7–9 класів закладів загальної середньої освіти з використанням інтелектуальних навчальних систем.
>
> **Предмет дослідження** – засоби пояснюваного штучного інтелекту в інтелектуальній навчальній системі (модель пояснень її рішень та програмна реалізація цієї моделі) і методика використання такої системи для навчання інформатики учнів 7–9 класів (на прикладі тем «Розгалуження», «Повторення» та «Опрацювання списків як наборів однотипних об’єктів»).

### 3.5 Гіпотеза дослідження (formerly «Робоче припущення»)

Since D51 item 7 the heading is «**Гіпотеза дослідження.**», and clause (б) reads as in D54 (4). The current wording is in `my_thesis/chapters/intro.tex` (task T9a); the draft below is kept as the original G1 text.

> **Робоче припущення дослідження:** якщо адаптивні рішення інтелектуальної навчальної системи (оцінювання опанування понять, добір наступного завдання, діагностику помилок) ухвалювати за допомогою інтерпретованої моделі учня та прозорих правил, пояснення формувати з тих самих обчислень, що й рішення, і подавати їх з урахуванням адресата (учень, учитель), а відповіді тьютора на основі великої мовної моделі заземлювати на зафіксованих системою доказах і маркувати як згенеровані штучним інтелектом, то:
> а) пояснення рішень, ухвалених детермінованими складниками системи, будуть вірними, тобто відтворюватимуть фактичне обчислення рішення, що перевіряється автоматизованими тестами та симуляцією синтетичних учнів;
> б) відповіді тьютора, що посилаються на відсутні в пакеті доказів дані, система відхилятиме або позначатиме, що перевіряється тестами з імітованими відповідями моделі;
> в) запропоновані рішення отримають консенсусну оцінку доцільності за попередньо зареєстрованими критеріями протоколу симульованої дельфійської експертизи.
>
> Припущення стосується властивостей системи та оцінок симульованої панелі; вплив системи на навчальні результати, мотивацію чи довіру учнів у роботі не досліджувався.

Testability (nothing is claimed beyond what this evidence can show):

| Clause | Evidence (planned) | Claims | What would refute it | What it cannot show |
|---|---|---|---|---|
| (а) | the operational faithfulness properties F1–F4 of `xai-design.md` § 1.3, tested by pytest (replay equality, record ↔ text consistency, `test_explain::faithful_*`) and by the synthetic-learner simulation (WP9: replay equality, counterfactual accuracy, contrastive consistency) | C1, C2, C3, C5 | any replay mismatch; any explanation text that contradicts its decision record | that students understand or trust the explanations; that an E4 diagnosis is *correct* for a real student. E4 is faithful to the rule that fired, and its validity is only tested on ± examples (`xai-design.md` § 6.5). |
| (б) | `test_ai_tutor`, `test_guards` with mocked LLM replies (absent-evidence references, full-solution patterns) | C4, C8 | a mocked reply with an invalid reference passes unmarked | how often a real LLM produces such replies (only real logged samples, WP11, could show that, and only descriptively) |
| (в) | the simulated Delphi per `docs/specs/delphi-protocol.md` (criteria pre-registered there; the Вступ cites the criteria by reference, not by number) | C11 | proposals without consensus after the last round. These are reported as such and treated as unsupported or revised. | human experts' opinion; any learning effect |

### 3.6 Матеріал дослідження

> **Матеріал дослідження:** чинні нормативні документи щодо змісту базової середньої освіти з інформатики (Державний стандарт базової середньої освіти, Типова освітня програма, модельні навчальні програми «Інформатика. 7–9 класи», методичні рекомендації МОН щодо викладання у 2026/2027 навчальному році); наукові джерела (\nSources найменувань); попередні публікації автора [A; B]; згенеровані в межах дослідження дані – журнали спроб синтетичних учнів і відповіді симульованої експертної панелі, збережені в незмінному вигляді в репозиторії проєкту.

(No appendix references here; see § 2, note on appendix order.)

### 3.7 Методи дослідження

> **Методи дослідження:**
> – *теоретичні:* аналіз нормативних документів – для визначення змістових ліній і обов’язкових результатів навчання інформатики в 7–9 класах; систематичний пошук і аналіз наукових джерел із протоколюванням пошукових запитів – для узагальнення підходів до інтелектуальних навчальних систем, пояснюваного штучного інтелекту та його застосування в освіті; порівняння, класифікація й узагальнення – для систематизації типів пояснень і формулювання вимог до них; багатокритеріальне оцінювання – для вибору навчального змісту; концептуальне й математичне моделювання (зокрема баєсівське відстеження знань) – для побудови моделі учня та моделі пояснень; проєктування на основі специфікацій і матриці трасування вимог – для розроблення архітектури системи;
> – *технічні:* розроблення через тестування, автоматизоване модульне й інтеграційне тестування – для перевірки коректності рішень системи та вірності пояснень; симуляція синтетичних учнів (згенеровані дані, а не дані реальних учнів) – для перевірки відтворюваності пояснень і узгодженості рекомендацій;
> – *емпіричний (симульований):* попередньо зареєстрована дельфійська експертиза з панеллю агентів на основі великих мовних моделей (не є опитуванням людей-експертів) – для попереднього оцінювання доцільності запропонованих рішень; методи описової статистики та показники узгодженості оцінок (коефіцієнт конкордації Кендалла, зважений коефіцієнт каппа) – для аналізу її результатів.

| Method | Tasks |
|---|---|
| analysis of normative documents | T1, T3, T4 |
| systematic search and analysis of sources (logged) | T1, T2, T3 |
| comparison, classification, generalisation | T2, T3 |
| multi-criteria evaluation | T4 |
| conceptual and mathematical modelling (BKT) | T5 |
| specification-based design, traceability | T5, T6 |
| TDD, automated testing | T6 |
| synthetic-learner simulation | T6 |
| simulated Delphi + statistics | T8 (and the revision of T4, T5, T7 results between rounds) |
| design of the methodology (pedagogical design from the curriculum and literature) | T7 |

The T7 methodology is designed from the curriculum, the literature and the system's features. It is not tested with students, and its appropriateness is rated only by the simulated panel (proposal P6).

### 3.8 Наукова новизна (only «обґрунтовано / удосконалено / дістали подальшого розвитку»)

> **Наукова новизна одержаних результатів** полягає в тому, що:
> – обґрунтовано критерії вибору змісту навчання інформатики учнів 7–9 класів для демонстрації пояснюваних рішень інтелектуальної навчальної системи (перевірюваність результатів навчальних завдань, діагностованість типових помилок прозорими правилами, структура передумов, нормативна вага змісту, наявність досліджень типових труднощів, дидактичний потенціал пояснень, технічна здійсненність);
> – дістала подальшого розвитку модель пояснень рішень інтелектуальних навчальних систем, яку доповнено виміром гарантії вірності пояснення (вірне за побудовою або заземлене й марковане) та правилами його подання різним адресатам (учень, учитель);
> – дістали подальшого розвитку методичні засади дельфійської експертизи в частині її симуляції панеллю агентів на основі великих мовних моделей для попереднього оцінювання проєктних рішень освітніх систем (попередня реєстрація протоколу, контрольні пункти зі свідомо слабкими пропозиціями, перевірка стабільності оцінок і повторний прогін).

Bases that must be cited in the text (otherwise use the fallback):

| Item | Verb | Base it develops (to verify in Track L) | Evidence for the item | Fallback if the base cannot be verified |
|---|---|---|---|---|
| N1 criteria | обґрунтовано | — (justified from XAI requirements, the curriculum and the literature; `topic-criteria.md`) | literature + curriculum documents + simulated Delphi P2 | — |
| N2 explanation model | дістала подальшого розвитку | XAI-in-education frameworks `[cand: Khosravi et al. 2022 — to verify]`; question-driven XAI `[cand: Liao et al. 2020 — to verify]`; explanation types / intelligibility `[cand: Lim & Dey 2009 — to verify]` | design (2.2), tests and simulation (2.6), simulated Delphi P3/P8 | «обґрунтовано модель пояснень …» |
| N3 Delphi | дістали подальшого розвитку | classical Delphi `[cand: Dalkey & Helmer 1963 — to verify]`; reporting guideline CREDES `[cand: Jünger et al. 2017 — to verify]`; LLM-Delphi preprints (`[cand: arXiv 2502.21092 — to verify]`, `[cand: arXiv 2502.05791 — to verify]`) | protocol, immutable raw data, statistics (3.2–3.3) | «обґрунтовано протокол симульованої дельфійської експертизи …» |

«Удосконалено» is **not** used. It implies a measured improvement over a named baseline, and no such comparison is planned.

### 3.9 Практичне значення

> **Практичне значення одержаних результатів** полягає в тому, що:
> – розроблено прототип інтелектуальної навчальної системи «ІНС з XAI» (D45; робоча назва «Поясни», G1-8) з відкритим вихідним кодом і набором із \nTests автоматизованих тестів, який учителі інформатики можуть використовувати для організації практики учнів з обраних тем, а розробники – як основу для подальших розробок;
> – підготовлено навчальний контент з тем «Розгалуження», «Повторення» та «Опрацювання списків як наборів однотипних об’єктів» (з вхідними вузлами «змінні», «типи», «введення й виведення»), узгоджений з обов’язковими результатами навчання Державного стандарту, із графом передумов і каталогом типових помилок з покликаннями на джерела;
> – розроблено сценарії уроків, у яких пояснення рішень системи використовуються як об’єкти навчання, зокрема для формування в учнів умінь критично оцінювати рішення систем штучного інтелекту;
> – створено відтворюваний інструментарій симульованої дельфійської експертизи (протокол, скрипти, схеми даних), придатний для попередньої перевірки проєктних рішень освітніх програмних засобів перед залученням людей-експертів.
>
> Результати можуть бути використані вчителями інформатики, методистами й розробниками освітніх програмних засобів. Упровадження результатів у закладах освіти не здійснювалося.

Regulation p. 18 asks what the results give («дидактичний чи виховний ефект тощо»). Here this is answered with properties ("the teacher can see what each decision rests on"), never with measured effects.

### 3.10 Публікації (D11: no апробація, no indexing claims)

> **Публікації.** Результати попередніх досліджень автора, використані в роботі, опубліковано у двох статтях, підготовлених у співавторстві з науковим керівником [A; B] (додаток \ref{app:publications}).

Fields verified from the stored copies (`publications/ED_KharchenkoSemerikov.pdf`, `publications/s44217-025-01079-0.pdf`). biblatex renders them in ДСТУ 8302:2015 (`keywords=selfpub`).

| | A | B |
|---|---|---|
| Authors | Oleksandr Ye. Kharchenko, Serhiy O. Semerikov | Oleksandr Ye. Kharchenko, Serhiy O. Semerikov |
| Title | Teaching web design in secondary schools through HTML and CSS: A systematic synthesis of research evidence and pedagogical implications | A systematic review of research on teaching web design to secondary school students through HTML and CSS |
| Container | Educational Dimension, 2026, Vol. 14, pp. 374–388 | Discover Education, (2026) 5:59 (article 59) |
| DOI | https://doi.org/10.31812/ed.1061 | https://doi.org/10.1007/s44217-025-01079-0 |
| Licence | CC BY 4.0 | © The Author(s) 2025, CC BY-NC-ND 4.0 |
| Dates (PDF) | Received 18-07-2025; Accepted 16-01-2026; Published 18-01-2026; Version of record 15-06-2026 | PDF created 2025-12-24 |

- **Not stated** until the main session verifies it (D11): Scopus/quartile, the МОН list of фахові видання, the category. `materials/searches/2026-11-26-self-indexing.md` is **not** used here.
- **Licence note for reuse.** B is CC BY-NC-ND, and its authors keep copyright.
  - Reuse in the thesis is by paraphrase plus citation.
  - Verbatim or adapted tables and figures from B need the co-author's consent (the supervisor's), recorded once.
  - A (CC BY 4.0) allows adaptation with attribution.

### 3.11 Особистий внесок здобувача (D10)

> **Особистий внесок здобувача.** У статтях, опублікованих у співавторстві [A; B], здобувачеві належать пошук, відбір і аналіз джерел, проведення систематичного огляду та підготовка тексту статей; науковому керівникові С. О. Семерікову – консультування та редагування тексту.

*Cross-check (self-notes, 2026-11-28):* B, p. 16 states: «OK conducted the literature search, data extraction, and initial analysis. SS supervised the research, verified the data extraction, and contributed to manuscript revision»; A has no contribution statement. The paragraph above (D10, user) is compatible but omits SS's verification of the data extraction; the author confirms the final wording (open, user).

### 3.12 Використання власних раніше опублікованих результатів (ст. 8 ч. 6)

> Відповідно до частини шостої статті 8 Закону України «Про академічну доброчесність» зазначаємо, що в роботі використано власні раніше опубліковані наукові результати [A; B]: висновки систематичних оглядів щодо типових труднощів учнів під час навчання створення вебресурсів засобами HTML і CSS та стратегій їх подолання, що входили до складу успішних втручань (зокрема негайного зворотного зв’язку й поступового ускладнення завдань) – у підрозділах \ref{sec:1-1}, \ref{sec:2-1} і \ref{sec:3-1}. У кожному місці використання наведено покликання на відповідну публікацію.

The reuse points are the sections with `reuse_flag` in `sections.yaml`. Plan check 13 verifies that A or B is cited in each of them.

### 3.13 Внесок інших осіб (ст. 8 ч. 5; G1-11) — removed (D51 item 8; D54 (2))

The author deleted this paragraph with no mention elsewhere; the supervisor remains on the title page and in the split of work on the two articles. Kept below for the record only.

> Науковий керівник – д. пед. н., проф. С. О. Семеріков – здійснював консультування з питань змісту й методології дослідження.

The wording must match what actually happened, so the user confirms it. The simulated panel consists of AI agents, not persons. It is described under the AI use (§ 3.14) and in Ch. 3, never as «експерти» without «симульовані».

### 3.14 Використання технологій штучного інтелекту (generated; spec only)

This paragraph and the `app:ai-use` appendix are **generated** from `docs/logs/ai-use/*.jsonl`, with the fields ts, actor, model, effort, kind, inputs, outputs, commit and human_review. They are never written by hand.
- Proposed generator: `scripts/thesis/gen_ai_use.py` (Phase 2).
- Outputs: `my_thesis/generated/ai_use_intro.tex` (the Вступ paragraph, ≈ 120–160 words) and `my_thesis/generated/ai_use_appendix.tex` (the declaration in the form of Додаток 1 to the AI policy plus an aggregated table).

What the generated text must state:

| # | Content | Basis |
|---|---|---|
| 1 | Names or types of the AI systems, with exact model identifiers and effort levels from the log. The text distinguishes AI used **to produce the work** (Claude models in Claude Code: drafting, code, scripts, analysis, review) from AI that is **part of the research object** (the LLM tutor of the system, whose model IDs come from the configuration) and from AI used **as a research method** (the simulated Delphi panel). | AIP-06 (7.4); AIP-10 (12.4) |
| 2 | The purpose of each use, aggregated by `kind` | 7.4 |
| 3 | The stage of the work (planning, literature, software, Delphi, writing, review) | 7.4 |
| 4 | The character of use: generation, substantial transformation or auxiliary | 7.1, 7.4 |
| 5 | Which included results were created or substantially changed with AI (sections and artefacts, with counts from the log) | AIP-06 form item 5; 7.5 |
| 6 | The generation method and the program: Claude Code (version) and the repository paths of the prompts, agent definitions, state and AI-use logs; for the Delphi, the protocol and the panelist agent (appendix `app:delphi`) | ст. 8 ч. 4 («методики генерування та/або посилання на … програму чи її опис») |
| 7 | AI-assisted drafting was done with the supervisor's permission | D1; AIP-03 |
| 8 | The author's verification and responsibility, stated **only as far as true**. In final mode, the build fails if any log entry whose outputs are included in the thesis has `human_review` other than done. | AIP-01, AIP-09; G0 «never misstate the actual use» |
| 9 | AI is not an author | 6.6 |
| 10 | Routine spell-check and technical tools are not declared | 7.2 |
| 11 | Reference to appendix `app:ai-use` for the full declaration signed by the author | 7.3, 7.5 |

### 3.15 Структура та обсяг роботи (generated from counters)

> **Структура та обсяг роботи.** Робота складається зі вступу, трьох розділів із висновками до кожного з них, загальних висновків, списку використаної літератури (\nSources найменувань) і \nAppendices додатків. Загальний обсяг роботи становить \nPagesTotal сторінок, з них основний текст – \nPagesMain сторінок. Робота містить \nFigures рисунків і \nTables таблиць.

- REG-27 requires the structural elements, the number of chapters, the number of sources and the number of appendices.
- The scope of «основний текст» is ВСТУП…ВИСНОВКИ inclusive, minus full-page floats (REG-17; Q-02; `sections.yaml`).

### 3.16 Анотація (D2), front matter

- Two pages: «АНОТАЦІЯ» (Ukrainian) and «ABSTRACT» (English). Each is at most one page (≈ 180–260 words) and is placed after the declaration and before the зміст (amendments to the master plan).
- First line (recommended): «Харченко О. Є. Розробка інтелектуальної навчальної системи на основі … для навчання інформатики учнів 7–9 класів. – Кваліфікаційна робота … – Криворізький державний педагогічний університет, Кривий Ріг, 2026.» The title follows G1-1.
- Content:
  - the problem;
  - the aim;
  - the methods, with the Delphi labelled «симульована (на основі великих мовних моделей)»;
  - the main results, with numbers from macros;
  - novelty (1 sentence);
  - practical significance (1 sentence);
  - the limitation (1 sentence: no study with students; learning effects not assessed).
- Keywords, 7 (5–8 required by D2):
  - UA: пояснюваний штучний інтелект; інтелектуальна навчальна система; навчання інформатики; учні 7–9 класів; модель учня; великі мовні моделі; симульована дельфійська експертиза.
  - EN: explainable artificial intelligence; intelligent tutoring system; computing education; lower secondary education; learner model; large language models; simulated Delphi study.

---

## 4. Consistency checks

### 4.1 Object ⊃ subject; subject ↔ title
- **Object:** the process of teaching informatics in grades 7–9 with ITS. This is the process that generates the problem situation, the opacity of ITS decisions.
- **Subject:** the XAI means inside an ITS (the explanation model and its implementation) and the methodology of using such an ITS for selected topics in grades 7–9. It is a part of the object, narrowed both by aspect (explainability) and by content (topics). ✓
- **Title** «Розробка ІНС на основі XAI для навчання інформатики учнів 7–9 класів». The subject names exactly the ITS on the basis of XAI for teaching informatics in grades 7–9, as the regulation requires («… визначає тему кваліфікаційної роботи», p. 18). ✓

### 4.2 Aim = Σ tasks

| Aim component | Tasks |
|---|---|
| теоретично обґрунтувати | T1, T2, T3, T4 |
| спроєктувати | T5 |
| розробити систему | T6 (implementation) |
| … і методику її використання | T7 |
| попереднє оцінювання: технічна валідація | T6 (validation) |
| попереднє оцінювання: симульована дельфійська експертиза | T8 |

Every aim component has at least one task, and every task serves an aim component. ✓

### 4.3 Task ↔ sections ↔ conclusion ↔ claims ↔ evidence ↔ Delphi proposal

| Task | Sections | ВИСНОВКИ item (answers the task) | Claims | Evidence | Delphi |
|---|---|---|---|---|---|
| T1 | 1.1 | 1: зміст, вікові особливості, труднощі; висновок про придатні для демонстрації змістові лінії | C9 | normative documents (stored), literature, A/B | — |
| T2 | 1.2 | 2: моделі учня й LLM-тьютори; ризики непрозорості | — (context for C1, C4) | literature | — |
| T3 | 1.3, 1.4 | 3: типи пояснень, вірність vs правдоподібність, вимоги до пояснень RQ-01..RQ-13 (`xai-design.md` § 2) | C6, C7 (requirements) | literature, norms | P1, P7 |
| T4 | 2.1 | 4: критерії K1–K7, обрані теми | C9, C3 (catalogue) | `topic-criteria.md`, curriculum, literature | P2 |
| T5 | 2.2–2.4 | 5: модель пояснень E0–E5, BKT і правила, заземлення LLM | C1–C5, C8 (design) | design artefacts | P3, P4, P5, P8 |
| T6 | 2.5–2.6 | 6: реалізація, результати тестів і симуляції (macros) | C1–C8 (verification) | pytest, simulation (synthetic) | P7, P8 |
| T7 | 3.1 | 7: методика, пояснення як об’єкти навчання | C10, C6 (teacher oversight) | design + curriculum + literature | P6 |
| T8 | 3.2–3.3 | 8: результати симульованої експертизи (macros), обмеження | C11 | Delphi raw data and statistics | all P1–P8 |

The ВИСНОВКИ has exactly 8 numbered items, item *n* answering task *n* (REG-30; plan check 4). It is followed by a short limitations paragraph and recommendations for future work, in particular a pilot with real students and a Delphi study with human experts (REG-30, MAY).

### 4.4 Nothing claimed beyond the evidence
- Learning gains, motivation, trust, «ефективність» and teacher acceptance are **non-claims**, stated explicitly in the assumption (§ 3.5) and in 3.3 (limitations).
- The simulated panel is always «симульована (на основі великих мовних моделей)». Its tiers are tiers of **one** vendor, never «моделі різних родин».
- E5 (LLM) explanations are «заземлені й марковані», never «вірні».
- Software features are described only after their tests are green (G2). Planned features are never described as implemented.
- The forbidden-phrase list is in `sections.yaml` (`forbidden_phrases`).

---

## 5. Working name of the system (G1-8)

| Option | Latin (КМУ № 55 transliteration, for code and repository) | For | Against |
|---|---|---|---|
| **«Поясни»** (recommended) | `poiasny` | Short. It names the core action ("explain!") the student can ask at every decision, which matches the question-driven design (E0–E5) and suits ages 12–15. Easy in text: «система «Поясни»». | As an imperative it reads as a command, so it should be paired with a generic noun (система, ІНС) in running text |
| «Чому так?» | `chomu-tak` | Names the question-driven XAI idea directly and fits the existing UI block «Чому ШІ так відповів?» | The punctuation inside a proper name is awkward in captions and file names |
| «Прозорий тьютор» | `prozoryi-tiutor` | Descriptive and academic | Generic. It also points at the LLM tutor, while the main XAI effect is in the deterministic decisions (E1–E4). |

Uniqueness or trademark status of the names was **not checked**. A web check is needed before the name appears on slides or in a public repository.

---

## 6. Abbreviations and terms used in this framing
- In the body: «пояснюваний штучний інтелект (англ. explainable artificial intelligence, XAI)», «інтелектуальна навчальна система (ІНС)», «велика мовна модель (англ. large language model, LLM)». Each is expanded at first use and listed in «ПЕРЕЛІК УМОВНИХ СКОРОЧЕНЬ».
- If the title keeps «ХАІ» (G1-1), the Вступ must state on first use that «ХАІ» in the title denotes XAI.
- Terms (glossary to come): вірність (faithfulness) vs правдоподібність (plausibility); заземлення (grounding); контрастивне / контрфактичне пояснення; відкрита модель учня.

---

## 7. Risks and open questions
1. **Title abbreviation (REG-07)** → G1-1. This is the only item with a hard external deadline (30 November / 07 December).
2. The curriculum survey was written on 2026-11-27 (`docs/specs/curriculum-survey.md`). `topic-criteria.md` § 7.1 gives a provisional recommendation from it: «Розгалуження» → «Повторення» → «Опрацювання списків як наборів однотипних об’єктів», with variables and types as entry nodes. **Decided at G1 (D18, 2026-11-27): the recommendation was accepted**, so the topic-dependent wording above (the object/subject formulation in § 3 and the practical-significance item) uses these topics; HTML/CSS is the named first extension and is not implemented.
3. The novelty bases (N2, N3) depend on candidate sources. If Track L cannot verify them, the fallback wording applies.
4. The AI Act articles and timeline, the КМУ concept and the data-protection law are all candidates. 1.4 must not present the AI Act as binding in Ukraine.
5. The macro names (`\nSources`, `\nTests`, …) are proposals. `gen_macros.py` must provide them with Ukrainian noun agreement.
6. Art. 8 ч. 5 wording on the supervisor's role is a draft to be confirmed (§ 3.13).
7. Style-guide questions (not G1): «LLM» vs «ВММ»; whether abbreviations such as «ІНС» may appear in subsection headings. Abbreviations are avoided in chapter titles.

---

## 8. Not decided here (owned elsewhere)
- E0–E5 details, BKT parameters, guards: `docs/specs/xai-design.md` (spec-xai-software).
- Claims wording and the forbidden wordings per claim: `docs/specs/claims-ledger.md`.
- The Delphi criteria, panel and items: `docs/specs/delphi-protocol.md` (spec-delphi).
- The topics themselves: the main session, after `docs/specs/curriculum-survey.md`, using `topic-criteria.md`.

---

## 9. G1 decisions

### Must decide (the user, with the supervisor where noted)

| # | Decision | Recommendation | Reason (one line) |
|---|---|---|---|
| **G1-1 (URGENT)** | The title contains «хаі»/«ХАІ», a non-generally-accepted abbreviation (REG-07, MUST). In Ukrainian usage «ХАІ» is also widely associated with the Kharkiv Aviation Institute (general knowledge, not verified from a source). | **Ask the supervisor now** whether the official topic can read «… на основі пояснюваного штучного інтелекту …» before the faculty extract (≤ 30.11) and the rector's order (≤ 07.12, REG-75). If it cannot, keep D4 and expand «ХАІ» at first use and in the abbreviation list. | Once the order is issued, REG-08 freezes the title, and D4 remains the user's call |
| G1-2 | «Робоче припущення» or «гіпотеза» | **«Робоче припущення»** (§ 3.5); **superseded by D51 item 7: «Гіпотеза дослідження»** | The regulation does not require a hypothesis, there is no pedagogical experiment, and REG-05 requires assumptions to be labelled |
| G1-3 | Wording of об’єкт, предмет, мета (§ 3.2, 3.4) | Approve | Consistent with the title and the tasks (§ 4.1–4.2) |
| G1-4 | 8 tasks (instead of the plan's 7) | Approve | Each task lies in one chapter and has one conclusion item; the criteria become a task of their own |
| G1-5 | Novelty: 3 items (обґрунтовано; дістала подальшого розвитку ×2), with named bases and «обґрунтовано» fallbacks | Approve | Modest, verb-compliant, each backed by producible evidence; «удосконалено» is not used without a baseline comparison |
| G1-6 | Practical significance without implementation claims, ending «Упровадження … не здійснювалося» | Approve | No pilot and no certificates; regulation p. 18 is answered with properties, not effects |
| G1-7 | «Публікації»: A and B are presented as earlier results that are reused (not as «основні положення роботи») | Approve | A and B are HTML/CSS reviews; any stronger wording would overclaim |
| G1-8 | Working name of the system | **«Поясни»** (alternatives «Чому так?», «Прозорий тьютор») | Short, names the core action, suits ages 12–15; uniqueness still to be checked |
| G1-9 | Structure and budget: 3 chapters, 13 subsections, 60–70 pp, with the cuts in `sections.yaml` | Approve | Fits D5 with Σmin = 60 and Σmax = 70; XAI sections keep the largest shares |
| G1-10 | Topic-selection method: gates, K1–K7, knock-outs, two stages, equal weights plus sensitivity (`topic-criteria.md`). The topics themselves are chosen by the main session after the survey. | Approve the method | It is novelty item N1 and Delphi proposal P2, so it must be fixed before any scoring is final |

### Confirm defaults

| # | Default | Recommendation | Reason |
|---|---|---|---|
| G1-11 | Include «Матеріал дослідження» (REG-23) and one sentence on the supervisor's role (ст. 8 ч. 5); no «Апробація» (D11) | Confirm, and correct the wording of § 3.13 if needed; **the supervisor sentence was later removed (D51 item 8, D54 (2))** | Transparency about synthetic and simulated data; legal requirement to name other contributors |
| G1-12 | «Основний текст» for the 70-page cap = ВСТУП…ВИСНОВКИ inclusive, minus full-page floats | Confirm | The conservative reading of Q-02 |
| G1-13 | A single bibliography; no «список джерел фактологічного матеріалу» (REG-58, MAY) | Confirm | Avoids the second citation style (round brackets, REG-52) |
| G1-14 | Headings «ПЕРЕЛІК УМОВНИХ СКОРОЧЕНЬ» and «Висновки до розділу N» | Confirm | The regulation's own term; the conclusion title is unspecified (Q-10) |
| G1-15 | Анотація UA + EN, ≤ 1 page each, 7 keywords, placed after the declaration | Confirm | D2; within the 5–8 keywords |
| G1-16 | 11 appendices: app:publications, app:ai-use, app:curriculum, app:errors, app:explanations, app:code, app:artefacts, app:traceability, app:lessons, app:delphi, app:delphi-results. Letters are assigned by the order of first reference (REG-59, D14). | Confirm | Each one is referenced from a planned section (`sections.yaml`) |
