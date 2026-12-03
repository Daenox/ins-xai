# flask2026

Pallets (2026). Flask documentation (stable; на момент доступу — версія 3.1.3, випуск 18.02.2026). https://flask.palletsprojects.com/en/stable/ (дата доступу 2026-11-28).

Джерело: офіційна документація; знімки сторінок (playwright-headless): `snapshot/` (головна), `snapshot-quickstart/` (Quickstart), `snapshot-changes/` (Changes). Перевірено: так (verify_bib, локальні файли). Рік 2026 — рік доступу до чинної («stable») версії документації; `Project/requirements.txt` вимагає лише `flask>=3.0`, тож у тексті писати «Flask 3.x (чинна документація 3.1.3)».
Прочитано: розділи, перелічені в таблиці; версія: stable, список змін до 3.1.3.
Обмеження: документація не рецензована (non-PR); сторінка «stable» змінюватиметься з новими випусками — зафіксовано датою доступу й знімком.
Кластер: software.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Flask — легкий WSGI-фреймворк веб-застосунків. | головна сторінка | "Flask is a lightweight WSGI web application framework." |
| 2 | Flask автоматично налаштовує рушій шаблонів Jinja. | Quickstart, «Rendering Templates» | "Flask configures the Jinja template engine for you automatically." |
| 3 | Автоматичне екранування в шаблонах Jinja увімкнене. | Quickstart, «Rendering Templates» | "Automatic escaping is enabled, so if person contains HTML it will be escaped automatically." |
| 4 | Сесія Flask підписує cookie криптографічно: користувач бачить вміст, але не може його змінити без секретного ключа. | Quickstart, «Sessions» | "the user could look at the contents of your cookie but not modify it, unless they know the secret key used for signing." |
| 5 | Для використання сесій потрібно задати секретний ключ. | Quickstart, «Sessions» | "In order to use sessions you have to set a secret key." |
| 6 | Версія 3.1.3 випущена 18.02.2026. | Changes, «Version 3.1.3» | "Released 2026-02-18" |

## Примітки
- Квікстарт говорить про підписані cookie-сесії, а не про серверні сховища: у `Project/` сесія зберігає лише `user_id` та CSRF-токен.
