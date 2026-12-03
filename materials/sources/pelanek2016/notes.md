# pelanek2016

Pelánek (2016). Applications of the Elo rating system in adaptive educational systems. Computers & Education 98: 169–179.

Джерело: crossref-api (метадані); повний текст — авторський прийнятий рукопис («Accepted Manuscript») з сайту автора, Masaryk University: https://www.fi.muni.cz/~xpelanek/publications/CAE-elo.pdf (дата доступу 2026-11-28). Перевірено: так (verify_bib).
Прочитано: повний текст (16 с. рукопису); версія: AAM («Accepted Manuscript», до публікації); пагінація рукопису не збігається з пагінацією журналу (169–179), тому локатори — за розділами.
Обмеження: огляд і порівняльний експеримент на оцінюванні складності завдань (адаптивне вивчення фактів із географії; не програмування), переважно фактичні знання й прості навички; прямо сказано, що складні предметні області з відношеннями передумов потребують складніших моделей.
Кластер: its-sm.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Для застосування системи рейтингу Ело в навчанні відповідь учня на завдання розглядають як «матч» між учнем і завданням; так динамічно оцінюють рівень учня й складність завдання. | розд. 2.2 | "we interpret a student's answer to an item as a match between the student and the item." |
| 2 | Ймовірність правильної відповіді задають логістичною функцією від різниці між рівнем учня θ_s і складністю завдання d_i: P = 1/(1 + e^−(θ_s − d_i)). | розд. 2.2 | "The probability of a correct answer is given by the logistic function with respect to the difference between skill and difficulty" |
| 3 | Оновлення: θ_s := θ_s + K·(correct_si − P(correct_si = 1)), d_i := d_i + K·(P(correct_si = 1) − correct_si); початкові значення — 0. | розд. 2.2 | "Initial values of θs and δi parameters are set to 0." |
| 4 | У такому формулюванні система Ело тісно пов'язана з моделлю Раша (однопараметричною моделлю теорії тестування IRT). | розд. 2.2 | "the Elo rating system is closely related to the Rasch model (one parameter model)" |
| 5 | Значення сталої K визначає поведінку системи: мале K — повільна збіжність, велике — нестійкість через завелику вагу останніх спроб. | розд. 2.3 | "If K is small, the estimation converges too slowly, if K is large, the estimation is unstable" |
| 6 | Покращення — «функція невизначеності» замість сталої K: для нового учня оцінка дуже невпевнена, тому оновлення мають бути великими, потім меншими. | розд. 2.3 | "When we have a new player (student), the skill estimate is highly uncertain and thus the update should be large." |
| 7 | На відміну від базових моделей IRT (фіксований рівень), система Ело може відстежувати змінний рівень; параметром K (або функцією невизначеності) її «налаштовують». | розд. 2.5 | "IRT models typically assume a fixed skill, whereas the Elo rating system can track changing skill." |
| 8 | Переваги системи Ело в навчанні: проста, легка у впровадженні, мало параметрів, працює онлайн, порівнянна за якістю зі складнішими моделями. | розд. 1 | "it is a simple system, which is easy to implement in educational systems; it has only a small number of parameters that need to be set" |
| 9 | Типові застосування — домени з простою структурою (фактичні знання, лексика, базові навички); складніші домени з відношеннями передумов потребують складніших підходів до моделювання учня або розширення Ело. | розд. 5.1 | "More complex domains, involving for example prerequisite relations among skills, require more involved student modeling approaches" |

## Відповіді на «confirm while reading» (literature-plan § 5.6)
- **Оновлення Ело, як описано:** підтверджено (рядки 1–3); у `tab:learner-models` слід писати, що Ело оцінює рівень учня та складність завдання, але не має явного стану «опановано/ні» й не моделює передумови (рядок 9).
- **Типове K:** згадано «K = 0,4» у попередніх роботах (розд. 2.3), без обґрунтування універсальності.
