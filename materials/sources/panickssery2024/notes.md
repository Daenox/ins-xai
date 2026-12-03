# panickssery2024

Panickssery, Bowman, Feng (2024). LLM Evaluators Recognize and Favor Their Own Generations. In: Advances in Neural Information Processing Systems 37 (NeurIPS 2024), pp. 68772–68802. DOI 10.52202/079017-2197.

Джерело: crossref-api (DOI Curran з BibTeX сторінки NeurIPS); PDF proceedings.neurips.cc (VoR NeurIPS 2024, «38th Conference on Neural Information Processing Systems»), 2026-11-29. Препринт arXiv 2404.13076 існує, але цитується опублікована версія (§ 2.2). Перевірено: див. meta.json (verify_bib).
Прочитано: основний текст (розд. 1–5, PDF с. 1–9); додатки переглянуто; версія: VoR NeurIPS (PDF без пагінації Curran 68772–68802) — локатори розділи/рисунки.
Обмеження: лише задача реферування новин (два датасети), три LLM (GPT-3.5 Turbo, GPT-4, Llama 2); причинний зв'язок самовпізнавання і самопереваги доведено лише на рівні здатності, не окремих прикладів; якість текстів не контролювали еталонною розміткою.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Самоперевага (self-preference): LLM-оцінювач ставить вищі оцінки власним текстам, ніж іншим, які люди вважають рівноцінними. | с. 68772 (Abstract) | "One such bias is self-preference, where an LLM evaluator scores its own outputs higher than others’ while human annotators consider them of equal quality." |
| 2 | Коли та сама модель і генерує, і оцінює, нейтральність оцінювача сумнівна. | с. 68772 (розд. 1) | "the same underlying LLM acts as both the evaluator and the evaluatee. As a result, the neutrality of the evaluator is in question" |
| 3 | Передові LLM (GPT-3.5 Turbo, GPT-4, Llama 2) непропорційно віддають перевагу власним рефератам. | розд. 1 (основні результати) | "LLMs (GPT-3.5 Turbo, GPT-4, and Llama 2) disproportionately favor summaries written by themselves over those by other LLMs and from humans." |
| 4 | LLM без донавчання розпізнають власні тексти: GPT-4 — з точністю 73,5 % серед двох інших LLM і людей. | розд. 1 (основні результати) | "GPT-4 is 73.5% accurate at distinguishing its outputs from those of two other LLMs and humans." |
| 5 | Сила самопереваги лінійно корелює зі здатністю до самовпізнавання (донавчання змінює обидві). | с. 68773 (розд. 1, рис. 1) | "Self-preference strength is linearly correlated with self-recognition." |
| 6 | У бенчмарках на основі моделей оцінка може завищуватися лише через подібність до моделі-оцінювача. | розд. 5.1 | "In model-based benchmarks, a model’s rating can be inflated simply because it is similar to the evaluator model." |
| 7 | Можливий контрзахід — приховування авторства (authorship obfuscation) у промптах оцінювання. | с. 68780 (розд. 5.1) | "countermeasures such as authorship obfuscation should be incorporated into standard prompting practice." |
| 8 | Обмеження (автори): лише реферування тексту; гіпотезу треба перевірити на інших задачах і моделях. | розд. 5.2 | "We focus on text summarization as a realistic problem with existing high quality data that have seen successful application of self-evaluation." |
| 9 | Обмеження (автори): якість згенерованих текстів не контролювали еталонною розміткою, доказ непропорційної самопереваги — непрямий. | розд. 5.2 | "Our existing results provide indirect evidence for disproportionate self-preference" |

Відповідь на «confirm while reading» (знайти опубліковану версію, § 2.2): знайдено — NeurIPS 2024 (Advances in NeurIPS 37, pp. 68772–68802, DOI 10.52202/079017-2197); прочитано VoR, ключ `panickssery2024` зберігається.
