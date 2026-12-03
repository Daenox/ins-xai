# kohn2019

Kohn (2019). The Error Behind The Message. Proceedings of the 50th ACM Technical Symposium on Computer Science Education

Джерело: ACM DL (dl.acm.org/doi/pdf/10.1145/3287324.3287381, завантажено 2026-11-27 через Playwright). Перевірено: див. docs/state/lit-novice.md (verify_bib).
Прочитано: повний текст (7 с.); версія: VoR (SIGCSE '19, с. 524–530); локатор «с. N» = друкована сторінка (PDF-сторінка + 523).
Обмеження: швейцарські гімназії, класи 9–12 (переважно 10-й), Python із черепашачою графікою, редактор автора (jython.tobiaskohn.ch), повідомлення про помилки видає власний парсер автора, а не CPython; оцінювали ~100–150 учнів; помилки класифікував вручну сам автор; інші помилки виконання (напр. ділення на нуль) з вибірки відкинуто; частот «=» замість «==» і IndexError у статті немає.
Кластер: age-novice.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Дані: близько 4000 Python-програм з помилками від старшокласників (4091 повідомлення про помилку), зібрані власним редактором автора. | с. 524 | "we have collected and analysed about 4000 Python programs with errors from high school students" |
| 2 | Вибірка: швейцарські гімназії, програмування вивчають у 9–12 класах, здебільшого в 10-му. | с. 526 | "Swiss high schools with participating students teach their programming courses between grades 9 and 12" |
| 3 | Вступний курс охоплює функції, прості цикли, змінні, умовне виконання й списки. | с. 526 | "Students are introduced to functions, simple loops, parameters, variables, conditional execution, and lists." |
| 4 | Кількість учнів оцінено лише приблизно: 100–150. | с. 526 | "we estimate the number of participating students in the order of 100 to perhaps 150 students" |
| 5 | Автор написав власний парсер, що розпізнає понад сто різних синтаксичних помилок; тому тексти повідомлень належать цьому парсеру. | с. 524 | "we have written a parser that detects and identifies over one hundred different syntax errors" |
| 6 | Близько 30 % випадків — дрібні описки, які виправляються однією правкою. | с. 526 | "we classified 1233 instances as minor, superficial mistakes or misspellings, hence about 30 % of all instances" |
| 7 | Серед дрібних описок 46 % виявились NameError; учні одразу виправляли понад 95 % (табл. 1: «Missing ':'» — 94 з 94 виправлено; «Inconsistent Indentation» — 64, виправлено 60). | табл. 1, с. 526 | "Of the 1233 instances of minor mistakes, 46 % led to a name error being displayed." |
| 8 | Найчастіші категорії у табл. 2: NameError — 1462 з 4091; хибні/неузгоджені відступи — 608; TypeError — 349. | табл. 2, с. 528 | "Table 2: The most common error categories with students’ reactions." |
| 9 | Із 1462 NameError 47 спричинені неправильними відступами чи областю видимості. | с. 527 | "of the 1462 name errors in the data set, 47 were due to incorrect indentation or scoping" |
| 10 | 120 NameError спричинені відсутніми лапками навколо тексту (pencolor(red)) — підстава для підказки «візьми текст у лапки». | с. 527 | "We also found 120 cases where the name error was due to missing string delimiters" |
| 11 | Повідомлення «else without if» у 11 з 13 випадків зумовлене хибним відступом (тобто відступ може ховатися за іншим повідомленням). | с. 527 | "11 of the 13 instances were due to wrong indentation" |
| 12 | Сім випадків «перевернутого» присвоювання (3 = x замість x = 3). | с. 527 | "In seven instances, the students had flipped the assignment, and wrote 3 = x instead of x = 3." |
| 13 | Python має лише обмежений набір категорій помилок, тому повідомлена помилка може не збігатися з фактичною. | с. 527 | "Python only has a limited set of error categories." |
| 14 | Хибна підказка «пропущена кома» була правильною лише у 40 % випадків (86 з 214). | с. 528 | "putting a comma would have been correct only in 86 instances (40 %)" |
| 15 | Учні дотримувалися хибної підказки парсера у 25 % випадків: хибна конкретна підказка шкодить (звідси правило «лише коли шаблон певний, інакше загальний текст»). | с. 529 | "In 25 % of these cases, the students followed the parser’s implicit suggestion." |
| 16 | Обмеження даних: помилки виконання, крім NameError і TypeError, відкинуто (ділення на нуль тощо) — для M-RUN-01 стаття підтверджує лише ці два типи. | с. 526 | "While we retained name errors and type errors, we discarded other runtime errors such as “file not found” or “division by zero”." |
