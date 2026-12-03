# lanham2023

Lanham, Chen, Radhakrishnan, Steiner et al. (2023). Measuring Faithfulness in Chain-of-Thought Reasoning. arXiv

Джерело: arxiv-api; oa-pdf https://arxiv.org/pdf/2307.13702 (arXiv 2307.13702v1, 17.07.2023; arXiv API — без journal-ref і DOI видання). Перевірено: verify_bib 2026-11-28 (див. звіт `docs/logs/verify_bib/xai-core`).
Прочитано: анотація, розд. 1, 5, 6; розд. 2–3 (методи, результати) переглянуто; версія: препринт arXiv v1 — цитована версія (non-PR); сторінки — номери препринту.
Обмеження: моделі Anthropic, донавчені з RLHF (2023), англомовні завдання з вибором відповіді; автори визнають, що не мають незалежного доступу до «справжнього» внутрішнього міркування моделі. Автори — працівники Anthropic (майже всі), що варто враховувати як можливий конфлікт інтересів у темі. Резерв (literature-plan § 5.10).
Кластер: xai-core.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Невідомо, чи є висловлене в ланцюжку міркувань (CoT) вірним поясненням фактичного міркування моделі. | с. 1 (анотація) | "it is unclear if the stated reasoning is a faithful explanation of the model’s actual reasoning (i.e., its process for answering the question)." |
| 2 | Автори перевіряють вірність, втручаючись у ланцюжок міркувань (обрізання, додавання помилок, перефразування, заміна «заповнювачами») і спостерігаючи, як змінюється відповідь. | с. 1 (анотація; рис. 1) | "by examining how the model predictions change when we intervene on the CoT (e.g., by adding mistakes or paraphrasing it)." |
| 3 | Моделі дуже по-різному залежать від CoT залежно від завдання: іноді сильно, іноді майже ігнорують його. | с. 1 (анотація) | "Models show large variation across tasks in how strongly they condition on the CoT when predicting their answer, sometimes relying heavily on the CoT and other times primarily ignoring it." |
| 4 | Що більші й здібніші моделі, то менш вірні міркування вони продукують у більшості досліджених завдань. | с. 1 (анотація) | "As models become larger and more capable, they produce less faithful reasoning on most tasks we study." |
| 5 | Висновок авторів: CoT може бути вірним за ретельно дібраних умов (розмір моделі, завдання). | с. 1 (анотація) | "our results suggest that CoT can be faithful if the circumstances such as the model size and task are carefully chosen." |
| 6 | Ключове обмеження: без окремого способу зрозуміти справжнє внутрішнє міркування моделі неможливо знати, чи вірний їй ланцюжок міркувань. | с. 9 (розд. 5) | "we do not have a separate way by which to understand the model’s real internal reasoning process" |

## Відповіді на «confirm while reading» (literature-plan § 5.10)
- **Препринт:** підтверджено (arXiv v1, без journal-ref) → non-PR.
- **Для 1.3 / `fig:faithfulness`:** резервне джерело для тези, що вірність самопояснень LLM неоднорідна й залежить від завдання і моделі (ряди 3–5); ряд 6 — для аргументу, чому в «ІНС з XAI» пояснення рішень не покладаються на самозвіт LLM (за потреби).
