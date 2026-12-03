# corbett1995

Corbett, Anderson (1995). Knowledge tracing: Modeling the acquisition of procedural knowledge. User Modelling and User-Adapted Interaction 4(4): 253–278.

Джерело: crossref-api (метадані); повний текст — скан друкованої статті (VoR) з репозиторію групи ACT-R, Carnegie Mellon University: http://act-r.psy.cmu.edu/wordpress/wp-content/uploads/2012/12/893CorbettAnderson1995.pdf (дата доступу 2026-11-27). Це растровий скан без текстового шару; в `file.pdf` збережено його копію після OCR (`scripts/docs/ocr_pdf.py`, tesseract eng), тому цитати звірено і за текстом OCR, і візуально за зображенням сторінки 261. Перевірено: так (verify_bib, 2026-11-26).
Прочитано: повний текст (26 с.); версія: VoR (скан сторінок із друкованою пагінацією; друкована сторінка = номер сторінки PDF + 252).
Рік: на першій сторінці надруковано «User Modeling and User-Adapted Interaction 4: 253-278, 1995. © 1995 Kluwer Academic Publishers»; Crossref: 1995; сторінка видавця Springer та Pelánek (2017) подають 1994 (на Springer: «Published: December 1994», тоді як стаття «Received 1 December 1994; in final form 13 March 1995»). У роботі використовується 1995 (рік, надрукований на статті).
Обмеження: модель описано для ACT Programming Tutor (Lisp), студенти університету (не школярі), правила (rules) процедурного знання; чисельні значення параметрів p(L0), p(T), p(G), p(S) у статті не наведено (див. «confirm while reading»).
Кластер: its-sm.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Модель відстеження знань (knowledge tracing) припускає двостанову модель навчання: правило або вивчене, або невивчене. | с. 260 | "Knowledge tracing assumes a two-state learning model. Each coding rule is either in the learned state or in the unlearned state." |
| 2 | У моделі немає забування: перехід можливий лише з невивченого стану у вивчений. | с. 260 | "There is no forgetting; rules do not make the transition in the other direction." |
| 3 | У невивченому стані учень може вгадати правильну відповідь (guess). | с. 260 | "If the rule is in the unlearned state, there is some chance the student will guess correctly." |
| 4 | Чотири параметри: p(L0) — початкова ймовірність вивченого стану (після прочитання тексту), p(T) — ймовірність переходу після можливості застосувати правило, p(G) — вгадування, p(S) — помилка (slip). | с. 261, рис. 4 | "the probability a rule is in the learned state prior to the first opportunity to apply the rule (i.e., from reading the text)" |
| 5 | Параметри оцінюють емпірично для кожного правила (у статті немає універсальних значень). | с. 261 | "These parameters are estimated empirically for each rule." |
| 6 | Рівняння оновлення стану знань: p(Ln) = p(Ln−1\|evidence) + (1 − p(Ln−1\|evidence))·p(T), де апостеріорну ймовірність знаходять баєсівським виведенням; перехід p(T) не залежить від правильності дії. | с. 261, рівн. (1) | "the probability p(T) of a transition from the unlearned to the learned state during procedural practice is independent of whether the student applies the rule correctly or incorrectly." |
| 7 | Явні формули баєсівського оновлення за правильною/неправильною відповіддю (B1, B2) у цій статті не виписано — лише слова «Bayesian inference scheme»; ці формули в роботі слід брати з Baker та ін. (2008, рис. 1) або Pelánek (2017, рис. 3). | с. 261 | "We use a Bayesian inference scheme to estimate the posterior probability p(Ln-1 levidence)." |
| 8 | Імовірність правильної дії на кроці: p(C) = p(L)(1 − p(S)) + (1 − p(L))·p(G). | с. 263, рівн. (2) | "the probability that an appropriate rule r is in the learned state for student s times the probability of a correct response if the rule is in the learned state" |
| 9 | У тьюторі критерієм опанування є ймовірність знання правила 0,95 (mastery criterion); учень практикується в розділі, доки не досягне критерію для кожного правила. | с. 261 | "That mastery criterion in the tutor is a knowledge probability of 0.95." |
| 10 | Автори називають 0,95 «mastery criterion» і в обговоренні: після досягнення оцінки 0,95 додаткова практика може не підвищити результат тесту (інтерпретація залежить від природи параметра slip). | с. 276 | "once the knowledge probability estimate has reached the 0.95 mastery criterion." |
| 11 | Опанування (mastery learning) тут реалізовано безперервним оцінюванням під час практики, а не окремими тестами. | с. 262 | "In knowledge tracing, by contrast, assessment is continuously integrated with practice; students simply continue practicing until reaching an hypothetical knowledge state." |
| 12 | У першому експерименті чотири параметри були однаковими для всіх 21 правила; змінні за правилами оцінки дали суттєво кращу відповідність (r = 0,85 проти 0,47). | с. 264 | "If we allow the learning and performance parameter estimates to vary across rules, best fitting estimates provide a substantially better fit, r = 0.85." |
| 13 | Після досягнення опанування ймовірність вивченого стану лежить у межах 0,95–1,00; прогноз якості виконання тесту визначається переважно параметром slip. | с. 275 | "According to the model, the probability that a given student has learned each rule ranges from 0.95 to 1.00." |
| 14 | У вивченому стані учень усе одно може помилитися (slip). | с. 260 | "If a rule is in the learned state, the student may nevertheless slip and make a mistake." |

## Відповіді на «confirm while reading» (literature-plan § 5.6)
- **Чотирипараметрична модель і рівняння без забування:** підтверджено (рядки 1–5, 6, 8). Баєсівські формули B1–B2 у статті явно не виписано (рядок 7).
- **Чи згадано критерій опанування 0,95 (A-BKT-5):** так, с. 261 (рядок 9) і с. 276 (рядок 10). Це критерій конкретного тьютора, а не загальна норма; для шкільного застосунку 0,95 — припущення за аналогією (Pelánek 2017, розд. 3.2, називає його «common stopping criterion»).
- **Типові значення P(L0), P(T), P(G), P(S) (A-BKT-1, A-BKT-2):** у статті не знайдено (за текстом OCR усієї статті; значення оцінювали з даних попередньої групи студентів, с. 264).
- **Межі для G і S:** у статті не знайдено (їх наведено в Baker та ін. 2008).
- **Рік на статті:** 1995 (див. вище; Springer — 1994).
