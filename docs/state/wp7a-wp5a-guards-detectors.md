# WP7a + WP5a — guards.py і misconceptions.py (агент wp7a-wp5a-guards-detectors)

Статус: DONE (не закомічено; комітить головна сесія після перевірки)

## Завдання
- WP7a: `Project/guards.py` (чистий, stdlib) + `Project/tests/test_guards.py` — software-spec SDD-5 «WP7a», xai-design §§7.4–7.7.
- WP5a: `Project/misconceptions.py` (чистий, stdlib) + `Project/tests/test_misconceptions.py` — SDD-5 «WP5a», xai-design §6.
- TDD; володію лише цими 4 файлами; без git-записів.

## Зроблено
- TDD: заготовки з NotImplementedError → тести червоні з правильної причини (30 / 48 failed) → реалізація → зелене.
- Project/guards.py, Project/tests/test_guards.py — 30 passed.
- Project/misconceptions.py, Project/tests/test_misconceptions.py — 50 passed.
- Детектори: M-ASSIGN-01, M-IND-01, M-SYN-01, M-NAME-01, M-RANGE-01, M-RUN-01, M-OUT-01.
- Весь набір `cd Project && python -m pytest -q`: 247 passed (39 с).
- AI-лог: docs/logs/ai-use/wp7a-wp5a-guards-detectors.jsonl (human_review: pending).

## Відхилення від специфікації / знахідки
- V-2: регекс специфікації `рядк\w*\s+(\d+)` не ловить «рядок 7» (приймальний тест цього вимагає) → `\b(?:ряд(?:ок|к\w*)|lines?)\s+(\d+)`; `\b` прибирає хибні збіги «порядку 5», «inline 3».
- Додано до інтерфейсу misconceptions: `student_text(diag | dict)` (шаблони E4; explain.py не може імпортувати misconceptions — глю app.py вкладе текст), `is_passed(sub)`, `CLASS_PREFIX`, словники підказок; `classify_output_diff` повертає ("equal", 0) для однакових виводів; порядок класів: whitespace → case_only → number_format → missing_lines → extra_lines → different.
- M-IND-01: невідоме повідомлення → kind "other", підказка «перевір відступи» (не хибна конкретна).
- M-SYN-01 спрацьовує на кожну SyntaxError (не на відступи), тож іде разом з M-ASSIGN-01 (як у приймальному тесті).
- M-RUN-01 / M-NAME-01 / M-OUT-01 / M-RANGE-01 мовчать, якщо код має синтаксичну помилку або браузер повідомив SyntaxError.
- M-RUN-01 без розпізнаного типу винятку → «програма зупинилася з помилкою»; повідомлення винятку в доказах не зберігається (може містити приховані вхідні дані).
- Докази M-OUT-01 / M-RANGE-01 не містять ні очікуваного, ні фактичного виводу (запис іде в JSON учня у WP6).
- Клас, пріоритет і джерела — лише з каталогу; у модулі citekeys немає (кандидати §6.3 — лише в коментарі як «cand: … — to verify»). У тестовому каталозі — слаги `cand:qian-lehman-2017` тощо (проходять V-C-12). Жодного з кандидатів немає в materials/sources/.
- G-3: багаторядковий вивід шукається цілими рядками (після strip), однорядковий ≥ 10 символів — як підрядок.
- redact_pii не змінює кількість рядків (роздільники телефонів лише пробіл/таб/дефіс/дужки).
- Python 3.14: нульовий байт → SyntaxError; "(" * 100000 → SyntaxError «too many nested parentheses»; "-"*100000+"1" → MemoryError; "a"+".b"*100000 → RecursionError (усі обробляються).

- Після поради advisor: M-ASSIGN-01 додатково вимагає «'=='» у повідомленні Python 3.14 (інакше «=» іменованого аргументу в рядку без двокрапки давало хибну підказку; тест test_m_assign_01_negative_keyword_argument_in_broken_condition); G-1 не рахує вкладені пункти списку з відступом («    - …», «    2) …») кодом (план рівня 4); додано test_m_out_01_negative.

## Наступні кроки (для головної сесії)
- Перевірити й закомітити 4 файли + цей стан + AI-лог.
- WP6: у глю app.py додавати `misconceptions.student_text(d)` до записів E4; WP2a: content.validate_content звіряє каталог з `misconceptions.DETECTORS`.
