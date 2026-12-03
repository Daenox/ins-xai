# sclar2024

Sclar, Choi, Tsvetkov, Suhr (2024). Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting. In: International Conference on Learning Representations (ICLR 2024), pp. 25055–25083.

Джерело: сторінка ICLR 2024 proceedings (https://proceedings.iclr.cc/paper_files/paper/2024/hash/6c0e99d736da621403018ca7b32b1a4d-Abstract-Conference.html; BibTeX: pages 25055–25083, DOI немає; snapshot/landing.html) і PDF proceedings (file.pdf), 2026-11-29. Препринт arXiv 2310.11324 (v2 — camera-ready) не цитується.
Прочитано: основний текст (розд. 1–5 і Discussion, PDF с. 1–9) та розділ Limitations (PDF с. 29); інші додатки переглянуто; версія: VoR ICLR 2024 («Published as a conference paper at ICLR 2024»; PDF без пагінації 25055–25083) — локатори розділи. Рік ключа = рік цитованої версії.
Обмеження: класифікаційні задачі з кількома прикладами (few-shot), переважно відкриті LLM (LLaMA-2, Falcon) і GPT-3.5; досліджено лише форматування (роздільники, пробіли, регістр), не зміст промпту; оцінювальні панелі не досліджено.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | LLM надзвичайно чутливі до дрібних змін форматування промпту, що не змінюють змісту: різниця точності — до 76 пунктів (LLaMA-2-13B). | Abstract | "several widely used open-source LLMs are extremely sensitive to subtle changes in prompt formatting in few-shot settings, with performance differences of up to 76 accuracy points" |
| 2 | У середньому — близько 10 пунктів точності на понад 50 задачах і кількох моделях. | розд. 1 | "∼10 accuracy points on average across 50+ tasks and several models." |
| 3 | Чутливість не зникає зі збільшенням моделі, кількості прикладів чи після instruction tuning. | Abstract | "Sensitivity remains even when increasing model size, the number of few-shot examples, or perform- ing instruction tuning." |
| 4 | Вплив форматування лише слабко корелює між моделями, що ставить під сумнів порівняння моделей за одним довільним форматом. | Abstract | "format performance only weakly correlates between models, which puts into question the methodolog- ical validity of comparing models with an arbitrarily chosen, fixed prompt format." |
| 5 | Автори радять звітувати діапазон результатів для кількох правдоподібних форматів промпту, а не для одного. | Abstract | "would benefit from reporting a range of performance across plausible prompt formats, instead of the currently-standard practice of re- porting performance on a single format." |
| 6 | Розкид через довільні рішення щодо форматування може впливати на висновки про якість моделей. | розд. Discussion | "performance spread caused by arbitrary prompt formatting choices may influence conclusions made about model performance, especially when comparing models on bench- mark tasks." |
| 7 | Водночас для побудови систем на основі LLM вибір одного достатньо доброго формату автори вважають методологічно допустимим. | розд. Discussion | "choosing a single prompt format that works sufficiently well for use in this larger system is a valid methodological choice." |
| 8 | Для GPT-3.5 медіанний розкид становив 0,064 (53 задачі). | розд. 4.4 (останній абзац, PDF с. 8) | "GPT-3.5 yields a median spread of 0.064" |

Відповідь на «confirm while reading» (опублікована версія): знайдено — ICLR 2024 (proceedings.iclr.cc, pp. 25055–25083); прочитано VoR; ключ `sclar2024`.
