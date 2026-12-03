# ettles2018

Ettles, Luxton-Reilly, Denny (2018). Common logic errors made by novice programmers. Proceedings of the 20th Australasian Computing Education Conference

Джерело: ACM DL (dl.acm.org/doi/pdf/10.1145/3160489.3160493, завантажено 2026-11-28 через Playwright). Перевірено: див. docs/state/lit-novice.md (verify_bib).
Прочитано: повний текст (7 с.); версія: VoR (ACE 2018, с. 83–89); локатор «с. N» = друкована сторінка (PDF-сторінка + 82).
Обмеження: мова C (друга половина курсу; перша — MATLAB з індексацією з 1), 809 студентів-інженерів Оклендського університету, 10 коротких задач у CodeWrite; логічні помилки групують за вектором виводу на тестах, до 50 % рідкісних помилок не класифіковано; приховані тести могли завищити складність; не Python і не школярі. Не містить: скидання акумулятора в циклі, ініціалізації мін./макс. нулем, нескінченного циклу, зміни списку під час обходу.
Кластер: age-novice.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Автори класифікують логічні помилки на алгоритмічні, хибне тлумачення умови й фундаментальні хибні уявлення; останні — найчастіші й найважчі для виправлення. | с. 83 | "we classify the errors into algorithmic errors, misinterpretations of the problem, and fundamental misconceptions" |
| 2 | Дані: курс для студентів-інженерів; перша половина — MATLAB, друга — вступ до C. | с. 84 | "The first half of the course uses the MATLAB language and environment, and the second half of the course is an introduction to programming in C." |
| 3 | Із 51 981 подань 15 168 (29 %) — «логічні помилки» (компілюється й виконується, але тести не проходять) — підстава для M-OUT-01 як класу. | с. 85 | "Of these, 15,168 (29%) were failed submissions generating a NOT_ALL_PASS code." |
| 4 | Визначення «хибного уявлення»: логічна помилка, що відображає фундаментальну прогалину в знаннях про програмування. | с. 86 | "Misconception — a logical error that reflects a fundamental flaw in programming knowledge." |
| 5 | Задача про суму від low до high включно: 13,2 % подань — цикл не включає останній елемент (хибне уявлення). | с. 86 | "For loop is not inclusive so sum excludes the last element (misconception)." |
| 6 | Задача про коробки: 18,7 % — «off-by-one» (на одну коробку менше); 12,3 % — помилка межі для кратних 20. | с. 86 | "Off-by-one error, outputting one less box than required (algorithmic)." |
| 7 | Задачі з масивами: 34,5 % (Q8) і 32,8 % (Q10, час 20 хв) — вихід за межі масиву, зазвичай через ≤ замість <. | с. 87 | "Accessing an element outside an array. Usually a result of using ≤instead of < (misconception)." |
| 8 | Задача про вечерю: 11,7 % — структура if-if-else замість if-else if-else (хибне уявлення про гілки). | с. 87 | "Using if-if-else flow structure instead of if-else if-else (misconception)." |
| 9 | Близько 5 % подань мали «логічну помилку» через зайвий вивід printf (виводити замість повертати) — аналог зайвих рядків у M-OUT-01. | с. 87 | "approximately 5% of submissions had a logic error due to the presence of a printf statement" |
| 10 | Перелік «найпоширеніших складних» хибних уявлень: цілочисельне ділення, неініціалізовані змінні (учні вважають їх нулем), індексація/обхід масивів (≤ замість <; індексація з 0). | с. 88 | "some students would use ≤ instead of < in the stopping condition of a for loop, when iterating over an array" |
| 11 | Частина учнів вважає значення неініціалізованої змінної нулем (у C — довільне). | с. 88 | "many students assumed the value of an uninitialised integer variable to be 0" |
| 12 | Обмеження вибірки: студенти інженерного напряму, ймовірно сильніші за типових; перша половина курсу вже ознайомила з MATLAB. | с. 88 | "Our student population may not have been representative of typical CS1 programming courses." |
