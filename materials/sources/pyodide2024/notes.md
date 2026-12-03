# pyodide2024

Pyodide contributors (2024). Pyodide documentation, version 0.26.4. https://pyodide.org/en/0.26.4/ (дата доступу 2026-11-28).

Джерело: офіційна документація проєкту; знімки сторінок (playwright-headless): `snapshot/` (головна), `snapshot-webworker/` (Using Pyodide in a web worker), `snapshot-constraints/` (сторінка обмежень Wasm; у цьому знімку виявився лише навігаційний текст, не використовується), `snapshot-changelog/` (Change Log). Перевірено: так (verify_bib, локальні файли). Рік 2024 = рік випуску версії 0.26.4 (15.11.2024, за Change Log) — це версія, яку фіксує `Project/templates/course.html` (рядок із `cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js`).
Прочитано: розділи, перелічені в таблиці (текстовий знімок сторінок); версія: документація версії 0.26.4 (URL містить 0.26.4).
Обмеження: документація не є рецензованим джерелом (non-PR); заявлена сумісність стосується браузерного середовища WebAssembly; обмеження на час/пам'ять виконання коду учня в документації не оцінюються.
Кластер: software.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Pyodide — це порт CPython на WebAssembly/Emscripten, що дозволяє виконувати Python у браузері. | головна сторінка, розд. «What is Pyodide?» | "Pyodide is a port of CPython to WebAssembly/Emscripten." |
| 2 | Документація описує виконання Python-скриптів асинхронно в веб-воркері. | розд. «Using Pyodide in a web worker» | "This document describes how to use Pyodide to execute Python scripts asynchronously in a web worker." |
| 3 | Веб-воркер виконує скрипти у власному окремому потоці. | розд. «Using Pyodide in a web worker» | "The web worker is responsible for running scripts in its own separate thread." |
| 4 | Найпростіший спосіб роздавати потрібні файли Pyodide — CDN, наприклад cdn.jsdelivr.net/pyodide. | розд. «Using Pyodide in a web worker», «Setup» | "The simplest way to serve the required files is to use a CDN, such as https://cdn.jsdelivr.net/pyodide." |
| 5 | Pyodide 0.26.0 (27.05.2024) оновив Python до версії 3.12.1; версія 0.26.4 вийшла 15.11.2024. | Change Log, версії 0.26.0 і 0.26.4 | "Upgraded Python to v3.12.1" |

## Примітки
- **Версія Python усередині Pyodide 0.26.4:** документація фіксує перехід на 3.12.1 у випуску 0.26.0; для 0.26.1–0.26.4 окремого повторення цього факту в журналі змін немає, тому в тексті писати «Python 3.12 (за Change Log 0.26.0)» — не «3.12.1 у 0.26.4» (xai-design § 6.3 стверджує 3.12: узгоджено).
- Сервер Python 3.14 (CLAUDE.md) і Python у Pyodide 3.12 — різні інтерпретатори; для `ast` у детекторах (на сервері) спирайтеся на python2026.
