# khosravi2022

Khosravi H., Buckingham Shum S., Chen G., Conati C., Tsai Y.-S., Kay J., Knight S., Martinez-Maldonado R., Sadiq S., Gašević D. (2022). Explainable Artificial Intelligence in education. Computers and Education: Artificial Intelligence, 3, 100074.

Джерело: VoR PDF видавця (gold OA, CC BY-NC-ND 4.0) з репозиторію UTS OPUS (https://opus.lib.uts.edu.au/handle/10453/157545), завантажено 2026-11-27; ScienceDirect і Monash блокують автоматичний доступ (попередній snapshot був сторінкою блокування, видалено). Перевірено: verify_bib OK (crossref+openalex), 2026-11-27.
Прочитано: повний текст (розд. 1–3, 4.1–4.2, 5–6 уважно; 4.3–4.4 переглянуто); версія: VoR (22 с., пагінація статті 1–22, номер статті 100074).
Обмеження: концептуальна стаття (рамка + 4 кейси), не емпіричне дослідження ефекту пояснень; кейси — університетські курси (RiPPLE, AcaWriter), відкриті навчальні середовища (FUMA/ACSP, університетські студенти) та навчання медсестер; учнів 7–9 класів і шкільної інформатики не стосується. Автори — переважно Австралія.
Кластер: xaied.

Відповіді на «confirm while reading» (literature-plan § 5.11):
- OA-статус: журнал повністю відкритого доступу (DOAJ; OpenAlex oa_status = gold; ліцензія CC BY-NC-ND 4.0, с. 1). Повний текст отримано (див. «Джерело»).
- Виміри рамки XAI-ED, точно: шість аспектів — stakeholders, benefits, approaches, models, designs, pitfalls (с. 19, «Conclusion»; також с. 1, анотація; с. 2). Структурно: розд. 3.1 «Stakeholders and potential benefits», 3.2 «Approaches», 3.3 «Models», 3.4 «XAI designs», 3.5 «Pitfalls and how to avoid them»; візуалізація — рис. 2 (с. 4). Увага: стейкхолдери й переваги — два аспекти в одному підрозділі 3.1.
- Прізвище другого автора: на титулі «Simon Buckingham Shum» (с. 1), тобто прізвище «Buckingham Shum»; Crossref помилково розбиває як «Shum, Simon Buckingham». У meta.json виправлено за VoR.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Рамка XAI-ED охоплює шість аспектів пояснюваності в освіті: зацікавлені сторони, переваги, підходи, моделі, дизайн і пастки. | с. 19 | "XAI-ED covers six fundamental aspects of XAI in education relating to stakeholders, benefits, approaches, models, designs and pitfalls." |
| 2 | Автори розглядають XAI в освіті як таку, що має спільне з ширшим застосуванням ШІ, але й власні потреби. | с. 1 | "this paper argues that XAI in education has commonalities with the broader use of AI but also has distinctive needs." |
| 3 | Рамка призначена для того, щоб розробники й дослідники «заповнювали» її виміри для власного контексту. | с. 4 | "The XAI-ED aims to provide the means for educational tool developers and researchers to consider these six dimensions and “fill” in the parts of the framework for their particular context" |
| 4 | Відкриті моделі учня автори вважають найусталенішим застосуванням пояснень в XAI в освіті. | с. 2 | "open learner models (OLMs), which is arguably the most well-established application of explanations in human-machine interactions and XAI in education." |
| 5 | Відкрита модель учня зазвичай показує ключові компоненти знань, щоб учень стежив за своїм поступом. | с. 3 | "Such Open Learner Models (OLMs) typically present a view of key KCs so that the student can monitor their learning progress." |
| 6 | Серед зацікавлених сторін — учні, батьки, вчителі, адміністратори й політики, кожна з різними потребами. | с. 4 | "Educational stakeholders include technologists and researchers, including learners, parents, teachers, educational administrators and policy makers, with each diverse and often different needs." |
| 7 | Пояснення ШІ можуть спонукати до діалогу між учнем і вчителем щодо рішень ШІ та їх оскарження. | с. 4 | "Explanations of AI can prompt dialogue between learners and teachers on insights and implications of AI decisions and possibilities of such decisions to be challenged and improved" |
| 8 | Пастка «неточних пояснень»: поблажлива модель учня, що завищує опанування, може дати хибну впевненість. | с. 8 | "a lenient open learner model that overestimates the mastery level of students may encourage them to develop a false sense of confidence of their abilities" |
| 9 | Автори застерігають від правдоподібних, але неточних пояснень і радять лише обґрунтовані (sound) пояснення. | с. 8 | "some AI tool designers may be tempted to provide plausible and convincing interpretations that may be inaccurate or even incorrect." |
| 10 | Неповні пояснення створюють хибне відчуття розуміння; альтернатива — явно позначати їх неповноту. | с. 8 | "An alternative method would be to clearly flag their incompleteness, and the rationale, to warn the user." |
| 11 | Знання про те, як ухвалено рішення, може спонукати учнів «обігрувати» систему (дисфункційна поведінка). | с. 8 | "if users have access to information about how a decision or recommendation has been made, they may be able to game the system" |
| 12 | Спершу варто брати прості інтерпретовні моделі й ускладнювати поступово, порівнюючи точність та інтерпретовність. | с. 8 | "designers should start with simple interpretable models and increase complexity in a step-wise manner where performance in both accuracy and interpretability are measured and compared" |
| 13 | Більшість знайдених авторами прикладів XAI в освіті використовують інтерпретовні моделі, а не post-hoc пояснення. | с. 6 | "the majority of the examples we identified in the literature incorporated interpretable models for explainability rather than using post-hoc explanations alongside non-interpretable models." |
| 14 | Пояснення для дослідників і для нефахівців (учнів, учителів) мають відрізнятися. | с. 7 | "the same XAI version targeted at researchers or developers cannot be the same as that targeted at non-expert users." |
| 15 | Без емпіричної перевірки розуміння й використання пояснень не можна стверджувати, що XAI ефективна. | с. 18 | "Without such evidence, no claim to have designed effective XAI can be made." |
| 16 | Довіра до системи ≠ її надійність: люди можуть довіряти помилково (основа калібрування довіри). | с. 18 | "this is not the same as creating AIED that people trust —- after all, people place misguided trust in all sorts of technology." |
| 17 | Вплив пояснень на навчання в ACSP залежав від сумлінності учня (персоналізовані пояснення; дані Conati et al. 2021). | с. 13–14 | "students with low conscientiousness benefit from having the explanations whereas their high-level counterparts do not (Conati et al., 2021)." |
| 18 | Відкриття моделі учня запрошує учнів «заперечувати» неповну чи сумнівну інформацію і так перевіряти систему. | с. 18 | "Opening learner models can also be a form of invitation for learners to ‘push back’ against some of information that is incomplete or doubtful (Bull, 2016)" |
| 19 | Порядок денний: дієві й персоналізовані пояснення, людиноцентрований дизайн, оцінювання пояснень, довірені системи. | с. 19 | "the need for development of actionable and personalised explanations, further incorporation of human-centred design in development of educational tools, rigorous evaluation of the impact of incorporating XAI in education" |

Рядок 17 — вторинне свідчення про conati2021; у роботі для цього твердження цитувати першоджерело conati2021 (§ 2.4 плану), а khosravi2022 — лише як огляд.
