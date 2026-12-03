# abdelrahman2023

Abdelrahman, Wang, Nunes (2023). Knowledge tracing: a survey. ACM Computing Surveys 55(11): 1–37 (за записом Crossref).

Джерело: oa_download — арксів-препринт https://arxiv.org/pdf/2201.06953 (`file.pdf`; на титулі «Publication date: January 2022», 36 с.). Перевірено: так (verify_bib; запис — стаття ACM Computing Surveys 2023).
Прочитано: повний текст ПРЕПРИНТА (submittedVersion); версія видавця (VoR, ACM CSUR) НЕ читалась (платна). Відповідно до § 2.2 плану номери сторінок препринта не прив'язуються до запису VoR: локатори — лише за розділами. Рішення для основної сесії: або отримати VoR (список «Потрібен доступ»), або замінити запис на arXiv 2201.06953 (non-PR). До рішення посилатися лише на твердження рядків 1–4 з вказівкою розділу.
Обмеження: огляд літератури з відстеження знань до 2022 р. (переважно математика, MOOC-платформи; набори даних ASSISTments, EdNet тощо); не про школярів-програмістів і не про пояснюваність.
Кластер: its-sm.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Огляд поділяє моделі відстеження знань на дві широкі категорії: традиційні та глибинного навчання. | розд. 2 | "there are two broad categories: (1) Traditional Knowledge Tracing Models; and, (2) Deep Learning Knowledge Tracing Models." |
| 2 | Традиційні моделі — це баєсівське відстеження знань (BKT) і моделі факторного аналізу. | розд. 2.1 | "Traditionally, there are two popular lines of research for knowledge tracing: the Bayesian Knowledge Tracing and the Factor Analysis Models." |
| 3 | BKT мотивоване ідеєю mastery learning; моделі BKT зазвичай використовують імовірнісні графові моделі (прихована марковська модель, баєсівська мережа). | розд. 2.1 | "BKT models often use a probabilistic graphical model such as Hidden Markov Model" |
| 4 | Ранні моделі BKT були зосереджені на чотирьох параметрах: p(L0), p(T), p(G), p(S), і зазвичай не мали параметра забування. | розд. 2.1.3 | "These early BKT models usually assume that there is no forgetting parameter." |
| 5 | Моделі факторного аналізу, на відміну від BKT, не розглядають порядок питань, у яких спостерігали відповіді учня. | розд. 2.1.3 | "factor analysis models do not consider the order of questions in which a student's answers are observed." |

## Відповіді на «confirm while reading»
- Для `tab:learner-models` корисні рядки 1–4 (місце BKT, Ело/факторних моделей і DKT у класифікації). Таксономію глибинних моделей показано на рис. 5 (текстовий шар не містить назв гілок повністю; їх у роботі не переказувати без перегляду малюнка).
