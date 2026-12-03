# Curriculum survey: informatics, grades 7–9 (НУШ, базова середня освіта)

Date: 2026-11-27. Author: agent `curriculum` (state file `docs/state/curriculum.md`). Search log: `materials/searches/2026-11-26-curriculum.md`.

Conventions. Every statement cites a stored document under `materials/curriculum/<key>/` (the key is given in backticks; see its `notes.md` and `meta.json`). "PDF p. N" is the page index of the stored PDF, not the printed page number. Ukrainian terms are quoted verbatim. This document gives facts only; it does not score or choose topics.

Limits of the source base (read first):
- mon.gov.ua is protected by a Cloudflare challenge and could not be fetched. All MON documents come from osvita.ua mirrors (the Standard comes from zakon.rada.gov.ua). The mirrors were not compared with the originals.
- MON's own list of model programmes was not obtained. The six programmes below were identified through the three grif orders (№ 1001, № 1090, № 1449 of 2023), which are the only orders fetched. Informatics 7–9 programmes approved later, if any, were NOT checked.
- The programme texts are 2023 versions (osvita.ua copies). They refer to an earlier redaction of the Standard's appendices. Whether they were revised after постанова № 1000 від 06.08.2026 was not checked.

## 1. Documents obtained

| Key | Document | Status |
|---|---|---|
| `ds898` | постанова КМУ від 30.09.2020 № 898, Державний стандарт базової середньої освіти, current redaction (changes № 972 від 30.08.2022, № 1000 від 06.08.2026); appendices from zakon.rada.gov.ua `.doc` | obtained; informatics = Додатки 13 and 14, base plan = Додаток 23 |
| `top235-1430-osvita` | наказ МОН № 1430 від 17.08.2026: Типова освітня програма для 5–9 класів (наказ № 235 від 19.02.2021) in a new redaction; replaces наказ № 1120 від 09.08.2024 (п. 3) | obtained as scan (OCR); the 1120 redaction was not fetched, because № 1430 supersedes it |
| `mp-rivkind`, `mp-zavadskyi` | model programmes, grif «Рекомендовано МОН», наказ від 16.08.2023 № 1001 (`order-1001-2023`, пп. 5–6) | obtained |
| `mp-bondarenko`, `mp-morze`, `mp-pasichnyk` | model programmes, наказ від 06.09.2023 № 1090 (`order-1090-2023`, пп. 8–10) | obtained |
| `mp-hromko` | model programme (Громко Г. Ю., Шевчук П. Г., Ковбаса В. М.), наказ від 27.11.2023 № 1449 (`order-1449-2023`, п. 4); the programme's own title page carries no order number | obtained |
| `letter-mon-2026-general`, `letter-mon-2026-informatics` | лист МОН від 17.08.2026 № 1/17756-26, інструктивно-методичні рекомендації 2026/2027 (full letter 96 pp.; 6-page informatics excerpt) | obtained (the number and date come from the osvita.ua page; the PDF form is blank) |

The letter confirms the order of 17.08.2026 №1430 (`letter-mon-2026-general`, PDF p. 2). The order's own text on osvita.ua says "17 липня 2026 року" in the body and 17.08.2026 in the page header; the letter and постанова № 1000 of 06.08.2026 favour August.

## 2. The Standard (Додаток 14, informatics, 7–9)

Facts (`ds898/informatics_app13-14.md`):
- Додаток 14 has one code space for the whole cycle 7–9: «9 ІФО x.y.z» (grades 5–6 use «6 ІФО …»). The Standard does not split the 7–9 outcomes by grade. Grade placement is a choice of the model programme.
- Content groups ("загальні результати") with the sub-groups that carry 7–9 outcome codes:

| Group | Sub-groups (code stem) | 7–9 outcome codes (selected, verbatim stems) |
|---|---|---|
| 1. Пошук, подання, перетворення, аналіз, узагальнення та систематизація даних, критичне оцінювання інформації | 1.1 вплив технологій; 1.2 дані (збирання, кодування, візуалізація); 1.3 інформаційні моделі; 1.4 критичне оцінювання | 9 ІФО 1.2.4-1…-4 (кодування: «пояснює сутність методу кодування», «виконує кодування даних різних типів згідно з окресленими правилами», двійкове кодування, вибір формату); 9 ІФО 1.3.1-1…-7 (моделювання); 9 ІФО 1.4.x |
| 2. Створення інформаційних продуктів і програм | 2.1 алгоритми; 2.2 програмні проєкти; 2.3 модульні проєкти; 2.4 інформаційні продукти; 2.5 співпраця | 9 ІФО 2.1.1-1…-4 (етапи алгоритмічного розв'язування; операції з даними різних типів, зокрема логічними та рядковими; вкладені структури та ітеративні обчислення; «пояснює основні алгоритми пошуку і сортування»); 9 ІФО 2.1.2-1…-3 (вплив зміни алгоритму; «добирає набори даних для перевірки правильності роботи алгоритму»; порівняння алгоритмів); 9 ІФО 2.2.1-1…-5 (програми з вкладеними структурами; «розробляє та реалізує програмні проєкти, які обробляють події»; налагодження; ітеративний підхід); 9 ІФО 2.2.2-1…-4 («створює набори тестових даних…»; «розрізняє синтаксичні, логічні помилки і помилки часу виконання, пропонує способи їх виправлення»); 9 ІФО 2.3.1-1,-2, 2.3.2-1 («розробляє рішення для окремих частин проекту у вигляді процедур чи функцій»), 2.3.3-1; 9 ІФО 2.4.3-4 (електронні таблиці: математичні, статистичні, фінансові, логічні функції), 2.4.3-5, 9 ІФО 2.4.3-7 («використовує гіпертекстові документи і створює гіпертекстові посилання в документах різних типів»), 2.4.3-8 («пояснює особливості нелінійного тексту») |
| 3. Усвідомлене використання ІКТ та цифрових пристроїв | 3.1 пристрої; 3.2 власне інформаційне середовище; 3.3 мережі | 9 ІФО 3.1.x, 3.2.x, 3.3.1-1…-7 |
| 4. Усвідомлення результатів використання ІТ… етичні і правові норми | 4.1 безпека; 4.2 взаємодія; 4.3 право | 9 ІФО 4.1.x, 4.2.x, 4.3.x |

- The 5–6 column of Додаток 14 (not 7–9) is the only place where blocks are mentioned: «6 ІФО 2.2.1-2 створює і виконує програмний проект у середовищі програмування (візуальне, блокове або інше)». The 7–9 column names no language, no environment and no block/text distinction.
- Додаток 13 «Базові знання» (whole basic education, not per cycle): «Алгоритми і програми: … сучасні мови програмування; змінні; типи і структури даних; логічні вирази і операції; лінійні алгоритми; алгоритми з розгалуженнями; алгоритми з повтореннями; вкладені алгоритмічні структури; поділ задачі на підзадачі (декомпозиція); об'єкт у мові програмування, його властивості і методи; поняття події та їх опрацювання; графічний інтерфейс…; базові алгоритми опрацювання різних структур даних»; «Веб-ресурси: автоматизовані засоби створення і публікації веб-ресурсів; мова гіпертекстової розмітки; ергономічне розміщення відомостей на веб-сторінці»; «Електронні таблиці: … формули; логічні, математичні і статистичні функції; діаграми; сортування; прості і розширені фільтри»; «Бази даних: … таблиці, поля, запису, ключа таблиці…» (`ds898/informatics_app13-14.md`).
- Додаток 14 has an "орієнтири для оцінювання" column: each outcome is phrased as an observable action («складає», «розрізняє», «виконує», «створює»).

## 3. Hours

Typical programme (`top235-1430-osvita`, наказ № 1430, Додаток 1, for classes with Ukrainian language of instruction):

| Grade | Informatics field, hours per week (per year), min–max | Subject «Інформатика» at the minimum load (PDF p. 19, printed p. 8) |
|---|---|---|
| 7 | 1–2 (35–70) | 1 |
| 8 | 1,5–3 (52,5–105) | 1,5 |
| 9 | 1,5–3 (52,5–105) | 1,5 |

Source pages: PDF p. 12 (Додаток 1) and PDF p. 19. For 5 and 6 the field is 1–2 hours per week (35–70) in both. The base plan in the Standard, Додаток 23 (`ds898/appendices/appendices.md`): informatics field 7–9 = 140 (min) to 280 (max) hours per year over the cycle (for classes with Ukrainian language of instruction).

Recommended load according to the model programmes (these figures are taken from the programme texts, which quote the earlier redaction; they are NOT in наказ № 1430): 7 кл. 70 h, 8 кл. 70 h, 9 кл. 52,5 h, together 192,5 h; minimum 35 / 52,5 / 52,5; maximum 70 / 105 / 105. Source: `mp-hromko` PDF p. 8, `mp-rivkind` PDF p. 4, `mp-morze` PDF p. 9, `mp-bondarenko` PDF p. 3 (recommended values only), `mp-pasichnyk` PDF p. 3. In `mp-pasichnyk` the table contradicts itself: the 8 кл. recommended load is printed as «2» hours per week but «52,5» per year (in the other programmes 2 hours per week = 70 per year). `mp-zavadskyi` gives no hours. `mp-rivkind` and the others give no hours per topic; the teacher distributes them (`mp-rivkind` PDF p. 4).

## 4. Content lines × grades, per model programme

All six programmes state the same hour totals. Below are the programmes' own overview tables (content line → grade). Outcome codes «9 ІФО» appear only in `mp-hromko` (110 occurrences), `mp-pasichnyk` (317) and `mp-rivkind` (287). `mp-morze`, `mp-bondarenko`, `mp-zavadskyi` state outcomes as text only (no codes).

### 4.1 `mp-rivkind` (наказ № 1001; PDF pp. 6–29; Теми)
- 7 кл. (70 год): 1 Пошук в Інтернеті. Електронна пошта. Хмарні сервіси («Комп'ютерні мережі»); 2 Алгоритми та програми («Алгоритмізація та програмування»); 3 Комп'ютерні презентації; 4 Об'єкти мультимедіа; 5 Комп'ютерна анімація; 6 Практикум.
- 8 кл. (70 год): 1 Кодування; 2 Архіви даних; 3 Апаратне забезпечення персонального комп'ютера; 4 Алгоритми та програми; 5 Створення та публікація вебресурсів; 6 Опрацювання даних у таблицях; 7 Смарттехнології. Штучний інтелект; 8 Практикум.
- 9 кл. (52 год): 1 Програмне забезпечення; 2 Інформаційна безпека; 3 Алгоритми та програми; 4 3D-графіка; 5 Опрацювання текстових даних; 6 Бази даних; 7 Практикум.

### 4.2 `mp-zavadskyi` (наказ № 1001; PDF p. 3)
- «Робота в наявних та створення власних цифрових середовищ»: 7 кл. Цифрові інструменти для навчання; Текстовий процесор. Основи верстки | 8 кл. Растрова графіка; Цифрові засоби комунікації; Мультимедіа | 9 кл. Основи вебдизайну; 3D-графіка.
- «Моделювання та структури даних»: 7 кл. Моделювання в електронних таблицях. Динамічні моделі | 8 кл. Кодування та стиснення даних (електронні таблиці як інструмент) | 9 кл. Бази даних.
- «Алгоритми й програми»: 7 кл. Структурне програмування. Графічне програмування | 8 кл. Основи ООП. Функції та методи | 9 кл. Колекції даних у програмуванні.

### 4.3 `mp-morze` (наказ № 1090; PDF pp. 10–11)
- Інформація та інформаційна грамотність: 7 Інформація, повідомлення, дані, знання. Інформаційні процеси | 8 Моделі та структури даних | 9 Інформаційні системи та технології. Управління даними.
- Комунікація та взаємодія: 7 Електронні сервіси. Електронна пошта | 8 Публікація в мережі | 9 Мережеві спільноти.
- Цифрова творчість: 7 Векторна графіка; Текстовий процесор; Програми для роботи з поліграфічною продукцією; Комп'ютерна анімація | 8 Растрова графіка; Текстовий процесор; Автоматизоване створення вебсторінок; Мультимедіа | 9 3D-графіка; Вебдизайн.
- Вирішення проблем: 7 Програмування. Прості програми. Створення зображень; Штучний інтелект і творчість; Табличний процесор. Обчислення; Побудова моделей; Цифрові пристрої | 8 Програмування. Програми для роботи з даними; Штучний інтелект і дані; Табличний процесор. Аналіз даних; Дослідження моделей | 9 Програмування. Створення програм з графічним інтерфейсом та ігор; Штучний інтелект та етика; Табличний процесор. Управління даними; Цифрові пристрої та програми.

### 4.4 `mp-bondarenko` (наказ № 1090; PDF p. 4)
- 7 кл.: Служби інтернету; Комп'ютерна анімація; Моделі та моделювання; Опрацювання табличних даних; Алгоритми та програми; Практикум.
- 8 кл.: Кодування даних та апаратне забезпечення; Створення та публікація вебресурсів; Опрацювання текстових даних; Опрацювання мультимедійних об'єктів; Алгоритми та програми; Практикум.
- 9 кл.: Програмне забезпечення та інформаційна безпека; Тривимірна графіка; Опрацювання табличних даних; Бази даних. Системи керування базами даних; Алгоритми та програми; Практикум.

### 4.5 `mp-hromko` (наказ № 1449; PDF pp. 6–7)
- «Пізнаємо цифровий світ через інформацію та інформаційні процеси»: 7 Інформаційні процеси та системи; Цифрові пристрої; Комунікаційні технології та мережі | 8 Зберігання, представлення та перетворення даних різних типів в інформаційних системах | 9 Інформаційні технології та суспільство.
- «Цифрова творчість та опрацювання даних»: 7 Організація власного інформаційного середовища; Комп'ютерна графіка та анімація (2D); Опрацювання табличних даних | 8 Опрацювання текстових даних; Опрацювання табличних даних; Комп'ютерне моделювання явищ, подій і процесів; Створення та публікація вебресурсів; Опрацювання мультимедіа-об'єктів | 9 Комп'ютерна графіка та анімація (3D); Бази даних та системи керування базами даних.
- «Алгоритми та програмування»: 7 Створення програм з використанням різних алгоритмічних структур та їх поєднанням | 8 Опрацювання даних різних типів та створення програм з графічним інтерфейсом | 9 Опрацювання структур даних.
- «Людина у цифровому світі»: 7 Захист та взаємодія в цифровому просторі | 8 Безпека в цифровому середовищі | 9 Ризики і загрози…; Критична оцінка інформації; Норми правової взаємодії; Соціальна, міжкультурна та міжособистісна взаємодія.

### 4.6 `mp-pasichnyk` (наказ № 1090; PDF p. 3)
- «Цифрова майстерня»: 7 Персональний цифровий простір; Цифрове середовище для навчання та роботи | 8 Продуктивність та безпека цифрового середовища | 9 Життя з розумними пристроями.
- «Технології творчості»: 7 Візуальний контент; Тексти та публікації; Медіа-дизайн | 8 Стиль цифрового образу | 9 Тривимірне моделювання.
- «Сила даних»: 8 Збір і опрацювання даних | 9 Впорядкування даних; Безпека цифрових систем.
- «Програмування»: 7 Графічне програмування | 8 Алгоритми та їх коди; Проектування графічного інтерфейсу; Сайт та його верстка | 9 Програмні проєкти.

Cross-programme fact from the 2026 letter (`letter-mon-2026-informatics`, PDF p. 2; `letter-mon-2026-general`, PDF p. 46): «В усіх затверджених МОН модельних навчальних програмах для 9 класу можна виділити таку наскрізну змістову лінію, як робота з наборами однотипних об'єктів» (rows of a spreadsheet, records of a database table, elements of a list or array). The letter's table maps «відбір за умовою» to фільтрація / запит / перебір елементів масиву, «упорядкування» to сортування рядків / сортування результатів запиту / сортування масиву, «обчислення підсумків» to SUM, AVERAGE / агрегатний запит / суми, кількості елементів масиву.

## 5. Programming (алгоритми і програми) per grade, per model programme

Languages and environments. No programme names a programming language or environment: a search for Python, Scratch, Pascal, C++, JavaScript, Blockly, Lazarus, Delphi, C#, Java, Visual, turtle, tkinter, pygame in all six texts returned no hits. `mp-hromko` (PDF p. 34) says: «Модельна програма не орієнтується на конкретне програмне забезпечення та певну мову програмування». Block-based versus text-based is therefore NOT stated, with one exception: `mp-zavadskyi` (PDF p. 11) lists «Поняття про текстову мову програмування. Ознайомлення із середовищем програмування. Складання, компіляція та/або інтерпретація програм» for grade 7. The Standard's 7–9 column names no language either (see section 2). "Графічне програмування" (`mp-zavadskyi` grade 7, `mp-pasichnyk` grade 7) is not defined as block-based in the texts: `mp-zavadskyi` describes drawing polygons, stars and ornaments, and `mp-pasichnyk` describes «Основні команди мови програмування… в обраній мові програмування».

Topic sequence (verbatim topic words; "PDF p." = stored PDF):

| Programme | 7 кл. | 8 кл. | 9 кл. |
|---|---|---|---|
| `mp-rivkind` | Тема 2 (PDF p. 7–8): «Змінні, команда присвоювання. Консольні проєкти з простими арифметичними обчисленнями. Розгалуження… Підпрограми. Підпрограми з аргументами. Підпрограми з результатами. Віконні проєкти… Події з вікном, обробник події»; loops are not listed | Тема 4 (PDF p. 15–16): кнопка, напис, поле: властивості, події, обробники подій; «Логічні величини. Логічні вирази. Логічні операції заперечення, кон'юнкція, диз'юнкція»; перемикачі, прапорці; «Цикл з лічильником»; «Цикл з передумовою» | Тема 3 (PDF p. 24–25): «Одновимірні масиви: створення… виведення… опрацювання, пошук (лінійний, бінарний) і замінювання, сортування. Текстові величини… Поняття про модульні проєкти» |
| `mp-zavadskyi` | PDF p. 11–12: «Введення та виведення даних. Змінні. Присвоювання»; «Типи даних, перетворення типів. Операції із числами. Умовний оператор. Визначені та невизначені цикли. Вкладені алгоритмічні конструкції»; ітеративні обчислення; малювання багатокутників, зірок, орнаментів | PDF p. 16: «Поняття підпрограми та/або функції»; «Локальні та глобальні змінні»; «Програмні об'єкти. Властивості та методи об'єктів… Події та обробники подій. Створення програм з графічним інтерфейсом. Елементи керування…» | PDF p. 20: «Колекції даних у програмуванні»: відбір елементів колекції за простими та складеними критеріями; суми, добутки, середні; впорядкування колекції (стандартні та бібліотечні функції); операції з рядками |
| `mp-morze` | PDF p. 22: «Етапи розв'язування задач з допомогою комп'ютера. Мова програмування. Середовище програмування. Величини. Змінні. Вказівка присвоювання. Поняття про модуль. Створення графічних примітивів. Реалізація та налагодження лінійних, розгалужених та циклічних алгоритмів та їх поєднання із змінними» | PDF p. 33: «Робота з даними у мові програмування (списки, масиви, кортежі). Введення й виведення значень елементів списку/масиву. Пошук елементів за певними критеріями… знаходження суми значень… пошук елемента з найбільшим/найменшим значенням. Основні алгоритми упорядкування списків/масивів» | PDF p. 43: «Поняття об'єкта в мові програмування, його властивостей і методів. Графічний інтерфейс… Обробники подій… Програмування ігор та інтерфейсу» |
| `mp-bondarenko` | PDF p. 9–10, розділ «Алгоритми та програми»: «Етапи розв'язування задачі в середовищі програмування. Величини. Змінні. Базові алгоритмічні структури. Типи даних у програмуванні. Числові типи»; indexed values of a string and list, typical list algorithms (PDF p. 10) | PDF p. 15–16: «Сучасні мови програмування. Середовище програмування. Налагодження програмного коду. Поняття об'єкта в мові програмування… Графічний інтерфейс користувача. Властивості та методи основних елементів керування»; the goal text speaks of «подійного та об'єктно-орієнтованого програмування» | PDF p. 22: «Поняття одновимірного масиву. Уведення та виведення значень елементів масиву. Алгоритми опрацювання масивів: знаходження підсумкових величин… упорядкування» |
| `mp-hromko` | «Основи програмування» (PDF p. 13–15): мова та середовище програмування; лінійні алгоритми (graphic primitives); «Величини. Змінні та константи»; «Вказівка присвоювання»; «Вказівка розгалуження»; «Вказівка повторення»; «Синтаксичні, логічні помилки і помилки часу виконання» | «Величини, функції та графічний інтерфейс програми» (PDF p. 21–22): типи даних, логічні та рядкові; функції користувача; локальні та глобальні змінні; бібліотеки; елемент керування як програмований об'єкт; обробники подій | «Структури даних» (PDF p. 29–30): «індексовані структури даних (списки, масиви, кортежі)»; пошук за критеріями; підсумкові значення; «найпростіші алгоритми сортування»; набори тестових даних; ітеративний підхід до розробки |
| `mp-pasichnyk` | «Графічне програмування» (PDF p. 14): середовище програмування, основні команди, змінні, «лінійних, розгалужень і повторень в обраній мові програмування», «Вкладені умови. Множинне розгалуження», «Синтаксичні та логічні помилки» | «Алгоритми та їх коди» (PDF p. 21–22): «Середовища для написання коду. Транслятори… Поняття змінної. Типи даних… Логічний тип даних… Команда розгалуження. Команди повторення». «Проектування графічного інтерфейсу» (PDF p. 22–23) is UI/UX design in a vector editor (prototype), not programming | «Програмні проєкти» (PDF p. 33–36): «Списки/масиви. Алгоритми опрацювання масивів/списків: знаходження підсумкових величин… пошук у масиві за певними критеріями. Алгоритми впорядкування… Бібліотеки мови програмування… Тестування та налагодження» |

Observations on sequence: arrays/lists appear in grade 9 in five programmes (`mp-rivkind`, `mp-zavadskyi`, `mp-bondarenko`, `mp-hromko`, `mp-pasichnyk`) and in grade 8 in `mp-morze`. Subprograms/functions appear in grade 7 in `mp-rivkind`, in grade 8 in `mp-zavadskyi` and `mp-hromko`, and in grade 9 modules in `mp-rivkind`. Event-driven programs with a GUI appear in grade 8 (`mp-rivkind`, `mp-zavadskyi`, `mp-bondarenko`, `mp-hromko`) and grade 9 (`mp-morze`); `mp-pasichnyk` has no GUI-programming topic. Loops appear in grade 7 in `mp-zavadskyi`, `mp-morze`, `mp-hromko`, `mp-pasichnyk`, and in grade 8 in `mp-rivkind`.

Outcome codes for programming at topic level (only the programmes that carry codes; programming sub-groups 2.1–2.3 only). In `mp-rivkind` the programming topics of all three grades carry an almost identical block of codes (grade 7: 2.1.1-1, 2.1.1-3, 2.1.2-1…-3, 2.2.1-1…-5, 2.2.2-1…-4, 2.3.1-2, 2.3.2-1; grade 8 adds 2.1.1-2, 2.3.1-1 and 2.3.3-1; grade 9 adds 2.1.1-4), so in `mp-rivkind` the codes do not distinguish the grades.

| Programme | 7 кл. | 8 кл. | 9 кл. |
|---|---|---|---|
| `mp-hromko` | 9 ІФО 2.2.1-5, 2.2.2-2, 2.2.2, 2.3.2 | 9 ІФО 2.1.1, 2.2.1, 2.2.2, 2.3.1, 2.3.2, 2.3.3 | 9 ІФО 2.1.2, 2.2.1, 2.2.1-3, 2.2.1-4, 2.2.1-5, 2.2.2, 2.2.2-1, 2.2.2-4, 2.3.2 |
| `mp-pasichnyk` | 9 ІФО 2.1.1-1, 2.1.1-3, 2.1.2-1, 2.2.1-2, 2.2.2-2, 2.2.2-4 | 9 ІФО 2.1.1-1…-3, 2.1.2-2, 2.2.1-3, 2.2.2-2, 2.3.1-2 | 9 ІФО 2.1.1-2, 2.1.1-4, 2.1.2-3, 2.2.1-1, -2, -4, -5, 2.2.2-1, -3, 2.3.1-1, 2.3.2-1, 2.3.3-1 |
| `mp-rivkind` | see paragraph above | see above | see above |

(Codes were extracted by script from the text range of each topic; a code split across a page break may be missing, and `mp-hromko` PDF p. 29–30 was checked by hand for 2.2.1-4.)

## 6. Web, hypertext, HTML, CSS per grade

| Programme | Where | What the text says |
|---|---|---|
| `mp-hromko` | 8 кл., «Створення та публікація вебресурсів» (PDF p. 20) | «Гіпертекст та гіперпокликання. Вебсторінки та вебсайти. Мова гіпертекстової розмітки (HTML). Елементи вебсторінки та їх атрибути. Стильове оформлення… Каскадні таблиці стилів (CSS). Створення та публікація вебресурсів. Правила ергономічного розміщення відомостей на вебсторінці»; codes 9 ІФО 2.4.2, 2.4.3 |
| `mp-pasichnyk` | 8 кл., «Сайт та його верстка» (PDF p. 24–27) | «Поняття мови гіпертекстової розмітки. Тег та його атрибути. Валідація сторінок. Теги… зображень, списків, таблиць. Покликання та форми… Поняття таблиці каскадних стилів. Інструменти розробника… Модуль гнучких блоків. Макет сайту… Поняття хостингу… Система контролю версій»; codes include 9 ІФО 2.4.3-7, 2.4.3-8 |
| `mp-rivkind` | 8 кл., Тема 5 (PDF p. 18–19) | «Дизайн вебсторінок (ергономіка, композиція, кольористика)… Поняття про мову гіпертекстової розмітки. Автоматизовані засоби створення і публікації вебресурсів»; activity «Створення гіпертекстових сторінок засобами мови HTML»; «Вбудовування на вебсторінку форми опитування користувачів»; codes 9 ІФО 2.4.1-1, 2.4.2-1, -2, 2.4.3-1, -7…-11. CSS is not mentioned |
| `mp-bondarenko` | 8 кл., «Створення та публікація вебресурсів» (PDF p. 12) | «Автоматизовані засоби для створення та публікації вебресурсів. Поняття про мову гіпертекстової розмітки. Розмічання тексту. Зображення та гіперпосилання на вебсторінці. Розмічання таблиць»; «Створення HTML-документа». CSS is not mentioned |
| `mp-zavadskyi` | 9 кл., «Основи вебдизайну» (PDF p. 21–22) | «Специфікації HTML. Засоби створення HTML-документів. Структура HTML-документа… гіперпосилань, таблиць, форм, зображень та мультимедійних елементів. Форматування вебсторінок за допомогою каскадних таблиць стилів»; static versus dynamic sites; content management systems; project ideas (portfolio site, school site) |
| `mp-morze` | grade 7 section (PDF p. 21): site structure, automated site-creation tools; 9 кл. «Вебдизайн» (PDF p. 42) | «Поняття про вебдизайн. Створення вебсторінки мовою гіпертекстової розмітки. Додавання до вебсторінки графічних та мультимедійних елементів… гіпертекстових елементів». CSS is not mentioned. The overview table (PDF p. 10) lists «Автоматизоване створення вебсторінок» under grade 8 and «Вебдизайн» under grade 9, while the body puts the automated-tool topic in the grade 7 section; the programme is internally inconsistent on this |

Summary: HTML is present in all six programmes (grade 8 in four, grade 9 in two); CSS only in `mp-hromko` (8), `mp-pasichnyk` (8) and `mp-zavadskyi` (9). JavaScript is not named in any programme. The Standard's hook is 9 ІФО 2.4.3-7/-8 plus the Додаток 13 line «Веб-ресурси… мова гіпертекстової розмітки».

## 7. Candidate topics for an XAI demonstration (facts only, no scoring)

K1 = formalisable tasks with automatic checking; K2 = prerequisite structure; K3 = documented typical errors/misconceptions; K4 = measurable mastery; K5 = relevance to the grade and hours; K6 = presence across the model programmes; K7 = connection to web design (HTML/CSS).

Facts common to all clusters:
- K3 (all clusters): the sources name error categories as teaching content, not documented misconceptions. Standard: «9 ІФО 2.2.2-2 розрізняє синтаксичні, логічні помилки і помилки часу виконання, пропонує способи їх виправлення» and «6 ІФО 2.2.2-1 розпізнає типові помилки, які виникають під час запуску програмного проекту»; `mp-hromko` PDF p. 14 («Синтаксичні, логічні помилки і помилки часу виконання, способи їх виправлення»); `mp-pasichnyk` PDF p. 21 («Створення каталогу синтаксичних та семантичних помилок у програмах, а також способів їх виправлення»); `mp-morze` PDF p. 33 («Оцінює, знаходить помилки та вдосконалює програми, створені іншими, самостійно та за допомогою штучного інтелекту»). Documented student misconceptions per topic: to be researched (`materials/sources/` is still empty).
- K4 (all clusters): the Standard phrases outcomes as observable actions (see section 2). The 2026 letter (`letter-mon-2026-informatics`, PDF p. 3) recommends a «коротка усна перевірка, під час якої учень пояснює функцію цифрового продукту або фрагмент програми або модифікує їх відповідно до додаткової умови», and (PDF p. 4–5) that «контрольні роботи слід проводити без ШІ», while in projects AI use is allowed openly with a stated purpose. It also names the base skills: «аналізувати й формалізувати умову задачі; розробляти алгоритм; читати та пояснювати програмний код; тестувати програму, знаходити й виправляти помилки; оцінювати правильність і доцільність розв'язання».
- K7 (non-web clusters): see section 6; only cluster D is web content itself.

### Cluster A. Basic algorithmic structures in a programming environment (variables, assignment, branching, loops), grade 7 (8 in `mp-rivkind` for loops)
- Outcomes: 9 ІФО 2.1.1-1, 2.1.1-3, 2.2.1-1…-5, 2.2.2-1…-4 (section 2); Додаток 13 «змінні; типи і структури даних; логічні вирази і операції; лінійні алгоритми; алгоритми з розгалуженнями; алгоритми з повтореннями; вкладені алгоритмічні структури».
- K1: 9 ІФО 2.1.2-2 «добирає набори даних для перевірки правильності роботи алгоритму» and 2.2.2-1 «створює набори тестових даних»; `mp-rivkind` (PDF p. 7) names «Консольні проєкти з простими арифметичними обчисленнями» (console projects with input and output).
- K2: `mp-bondarenko` (PDF p. 9) lists stages: «Етапи розв'язування задачі в середовищі програмування. Величини. Змінні. Базові алгоритмічні структури»; `mp-zavadskyi` (PDF p. 4) states that the spreadsheet helps to understand «поняття змінної, опрацювання масивів даних, ітеративні обчислення та умовні оператори». Order differs: in `mp-rivkind` branching and subprograms are in grade 7, counter and precondition loops in grade 8.
- K5: grade 7 has 35–70 h for the whole field (section 3); each programme has one programming topic or topic group in grade 7 (`mp-rivkind` Тема 2; `mp-hromko` «Основи програмування»; `mp-pasichnyk` «Графічне програмування»; `mp-zavadskyi` «Структурне програмування. Графічне програмування»; `mp-morze` «Програмування. Прості програми…»; `mp-bondarenko` «Алгоритми та програми»); hours per topic are not given.
- K6: present in grade 7 in all six programmes (`mp-rivkind` PDF p. 7; `mp-zavadskyi` p. 11; `mp-morze` p. 22; `mp-bondarenko` p. 9; `mp-hromko` p. 13; `mp-pasichnyk` p. 14).
- K7: none directly.

### Cluster B. Arrays/lists/collections: search by condition, totals, sorting, grade 9 (grade 8 in `mp-morze`)
- Outcomes: 9 ІФО 2.1.1-2 (data types, including strings), 2.1.1-4 («пояснює основні алгоритми пошуку і сортування»), 2.1.2-3 (compare alternative algorithms), 2.2.2-1; Додаток 13 «базові алгоритми опрацювання різних структур даних».
- K1: `mp-bondarenko` (PDF p. 22) lists tasks as operations with checkable results (selection by a condition, totals, ordering); `mp-hromko` (PDF p. 29–30) lists test data sets and «Вплив зміни алгоритму, наборів вхідних даних на результат роботи алгоритму».
- K2: the 2026 letter (PDF p. 2) places the topic inside the cross-line «робота з наборами однотипних об'єктів», parallel to spreadsheet filtering and database queries; `mp-zavadskyi` (PDF p. 4) uses spreadsheets as propaedeutic for arrays; `mp-rivkind` grade 9 builds on grade-8 loops (PDF p. 15–16, 24).
- K5: grade 9 has 52,5–105 h for the field (section 3); in `mp-rivkind` the grade 9 course is 52 h with seven topics.
- K6: all six programmes (grade 9: `mp-rivkind` p. 24, `mp-zavadskyi` p. 20, `mp-bondarenko` p. 22, `mp-hromko` p. 29, `mp-pasichnyk` p. 33; grade 8: `mp-morze` p. 33).
- K7: none directly; the letter links the same operations to tables and databases (section 4).

### Cluster C. Subprograms/functions and event handlers in programs with a GUI, grade 8 (grade 7 subprograms in `mp-rivkind`, grade 9 GUI in `mp-morze`)
- Outcomes: 9 ІФО 2.2.1-2 («розробляє та реалізує програмні проекти, які обробляють події»), 2.3.1, 2.3.2-1 («розробляє рішення для окремих частин проекту у вигляді процедур чи функцій»), 2.3.3 / 2.3.3-1 (functions, libraries); Додаток 13 «об'єкт у мові програмування, його властивості і методи; поняття події та їх опрацювання; графічний інтерфейс».
- K1: the topic outputs are behaviours (reaction to an event); the stored texts do not describe automatic checking of such programs.
- K2: `mp-rivkind` (PDF p. 15) lists buttons, labels, fields, then events and handlers, then logical values and switches; `mp-zavadskyi` (PDF p. 16) lists subprograms, local and global variables, then objects and events.
- K5/K6: grade 8 `mp-rivkind` p. 15, `mp-zavadskyi` p. 16, `mp-bondarenko` p. 15, `mp-hromko` p. 21; grade 9 `mp-morze` p. 43; no programming GUI topic in `mp-pasichnyk` (its «Проектування графічного інтерфейсу» is UI/UX design).
- K7: browser events are not mentioned in the programming topics.

### Cluster D. HTML (and CSS) web page creation, grade 8 (grade 9 in `mp-zavadskyi`, `mp-morze`)
- Outcomes: 9 ІФО 2.4.3-7, 2.4.3-8 (and 2.4.1-1, 2.4.2-x, 2.4.3-10, -11 where carried by the programme); Додаток 13 «Веб-ресурси».
- K1/K4: `mp-pasichnyk` mentions «Валідація сторінок» (PDF p. 24); `mp-hromko` activities include «створення основних елементів вебсторінки та задання їх атрибутів» (PDF p. 20).
- K2: `mp-pasichnyk` order: hypertext markup, tags and attributes, validation, elements, links and forms, then CSS, flexible blocks, site layout, hosting.
- K5: web topic in grade 8 (grade 9 in two programmes), inside 52,5–105 h per year (8 кл.).
- K6: HTML in all six programmes; CSS in three (section 6); JavaScript in none.
- K7: this cluster is the web content itself.

### Cluster E. Spreadsheet calculations and data analysis (formulas, functions, sorting, filters), grades 7–9
- Outcomes: 9 ІФО 2.4.3-4, 2.4.3-5, 1.2.5-x; Додаток 13 «Електронні таблиці… формули; логічні, математичні і статистичні функції; діаграми; сортування; прості і розширені фільтри; обчислення підсумків».
- K1: formula outputs are computed values; the stored texts do not discuss automatic checking.
- K2: `mp-morze` sequence 7 «Обчислення» → 8 «Аналіз даних» → 9 «Управління даними» (PDF p. 11); `mp-zavadskyi` 7 «Моделювання в електронних таблицях» then 9 spreadsheets as a table of homogeneous objects before the database (PDF p. 3, 19).
- K5/K6: a spreadsheet line is in every programme: `mp-morze` 7–9; `mp-bondarenko` 7 and 9 (PDF p. 4); `mp-hromko` 7 and 8 (PDF p. 7); `mp-zavadskyi` 7 and 9; `mp-pasichnyk` «Збір і опрацювання даних» 8 (PDF p. 3, title only); `mp-rivkind` 8, Тема 6 (PDF p. 19).
- K7: none directly.

### Cluster F. Coding of data and number systems (binary coding, number conversion), grade 8 (grade 7 in `mp-morze`, grade 9 in `mp-pasichnyk` for encryption)
- Outcomes: 9 ІФО 1.2.4-1 («пояснює сутність методу кодування»), 1.2.4-2 («виконує кодування даних різних типів згідно з окресленими правилами»), 1.2.4-3, 1.2.4-4.
- K1: `mp-zavadskyi` (PDF p. 13): «Двійкове кодування чисел і тексту. Поняття про позиційні та непозиційні системи числення. Переведення чисел із двійкової системи в десяткову та навпаки»; `mp-rivkind` Тема 1 (PDF p. 13): «Визначення довжини двійкового коду повідомлень. Подання довжини двійкового коду повідомлень з використанням кратних одиниць».
- K2: `mp-zavadskyi` p. 4 notes that spreadsheets are used to implement conversion between number systems.
- K5/K6: `mp-rivkind` 8 (Тема 1), `mp-zavadskyi` 8, `mp-bondarenko` 8 («Кодування даних та апаратне забезпечення», PDF p. 4), `mp-hromko` 8 (PDF p. 16, codes 1.2.4-1…-3), `mp-morze` 7 (PDF p. 13–14), `mp-pasichnyk` (codes 9 ІФО 1.2.4-1…-3 in the grade 7 topic «Візуальний контент», PDF p. 10–11, and in grade 8 topics; «Кодування та шифрування даних. Системи числення» in grade 9, PDF p. 35).
- K7: none directly.

## 8. Open items

- Obtain MON's list of model programmes («Модельні навчальні програми для 5–9 класів») and check for informatics 7–9 programmes beyond the three 2023 orders (blocked by Cloudflare; the link is in `letter-mon-2026-general`, PDF p. 4).
- Compare the osvita.ua copies with the originals on mon.gov.ua; check whether the programmes were updated after постанова № 1000 від 06.08.2026.
- Misconception research for K3 is not covered by the documents obtained.
