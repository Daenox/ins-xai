# agarwal2024

Agarwal, Tanneru, Lakkaraju (2024). Faithfulness vs. Plausibility: On the (Un)Reliability of Explanations from Large Language Models. arXiv

Джерело: arxiv-api; oa-pdf https://arxiv.org/pdf/2402.04614 (arXiv 2402.04614v3, 14.03.2024; arXiv API — без journal-ref і DOI видання). Перевірено: verify_bib 2026-11-28 (див. звіт `docs/logs/verify_bib/xai-core`).
Прочитано: повний текст (с. 1–9 без додатків); версія: препринт arXiv v3 — це і є цитована версія (non-PR за § 1 плану); сторінки — надруковані номери препринту.
Обмеження: позиційна стаття/огляд без власного емпіричного дослідження; категоризація застосунків (рис. 6) — думка авторів, а не результат вимірювання. Резерв (literature-plan § 5.10).
Кластер: xai-core.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | LLM уміють породжувати правдоподібні самопояснення, але ці пояснення не обов’язково відповідають процесам міркування моделі. | с. 1 (анотація) | "while LLMs are adept at generating plausible explanations – seemingly logical and coherent to human users – these explanations do not necessarily align with the reasoning processes of the LLMs" |
| 2 | Прагнення до правдоподібніших, «дружніх» пояснень може відбуватися коштом їхньої вірності. | с. 1 (анотація) | "the current trend towards increasing the plausibility of explanations, primarily driven by the demand for user-friendly interfaces, may come at the cost of diminishing their faithfulness." |
| 3 | Означення: пояснення вірне, якщо точно подає міркування моделі, що лежить в основі (за Jacovi & Goldberg). | с. 4, «Definition 2» (розд. 4) | "An explanation is considered faithful if it accurately represents the reasoning of the underlying model." |
| 4 | Покращення правдоподібності має кілька підходів, а покращення вірності самопояснень залишається відкритою проблемою. | с. 1 (анотація) | "While there are several approaches to improving plausibility, improving faithfulness is an open challenge." |
| 5 | **Контрпозиція для роботи:** автори вважають, що в освітніх застосунках LLM правдоподібність пояснень цінніша за вірність, а в застосунках із високими ставками вірність є обов’язковою. | с. 6 (розд. 5.2); с. 8, рис. 6 | "In such educational applications, generating explanations that align with human reasoning and sound convincing are more valuable than explanations that truly tell how the model reasons." |
| 6 | Правдоподібні, але невірні пояснення можуть спричиняти недоречну довіру й надмірну залежність від моделі. | с. 6 (розд. 5.2) | "Misplaced Trust and Over-reliance: When LLMs provide plausible but unfaithful explanations, there’s a significant danger of making erroneous decisions in high-stakes environments" |
| 7 | Вибір між вірністю і правдоподібністю, на думку авторів, залежить від сценарію використання та кінцевих цілей користувача. | с. 7 (розд. 5.4) | "what makes an explanation valuable is determined by the user’s end goals." |

## Відповіді на «confirm while reading» (literature-plan § 5.10)
- **Препринт, non-PR:** підтверджено (arXiv v3, без journal-ref).
- **Застереження для 1.3/2.2 (важливо):** ряд 5 прямо суперечить можливій тезі «в освіті потрібна передусім вірність пояснень». Якщо робота аргументує, що рішення навчальної системи (оцінка опанування, вибір завдання) мають пояснюватися вірно, варто чесно навести цю протилежну позицію і пояснити різницю: Agarwal et al. говорять про **пояснення змісту навчального матеріалу** LLM-тьютором (де мета — зрозумілість), а «ІНС з XAI» пояснює **рішення системи щодо учня**. Ця відмінність — аргумент роботи, не твердження джерела.
- Резервне джерело для `fig:faithfulness` (ряди 1–3).
