# zhang2020

Zhang Y., Liao Q. V., Bellamy R. K. E. (2020). Effect of confidence and explanation on accuracy and trust calibration in AI-assisted decision making. In: Proceedings of the 2020 Conference on Fairness, Accountability, and Transparency (FAT* '20). ACM, 295–305. DOI 10.1145/3351095.3372852. (Сторінки — з Crossref.)

Джерело: oa_download.py → arXiv 2001.02114v1 (2020-01-07), PDF містить блок «ACM Reference Format … FAT* '20 … https://doi.org/10.1145/3351095.3372852» — версія після прийняття (camera-ready). VoR ACM — не OA. Перевірено: verify_bib FAIL лише через назву контейнера в OpenAlex («ACM Conference on Fairness, Accountability, and Transparency (FAccT)») — хибне спрацювання; Crossref збігається.
Прочитано: повний текст; версія: AAM (arXiv v1 з ACM-блоком) — локатори розділами (§ 2.2).
Обмеження: дорослі учасники Amazon Mechanical Turk (72 у першому експерименті), задача прогнозу доходу (> $50K); не освіта, не діти; не XAI-освітнє джерело (рахувати до кластера xaied як джерело про калібрування довіри — рішення main).
Кластер: xaied.

Відповідь на «confirm while reading»: існування й місце — підтверджено (FAT* '20, ACM, DOI). Висновки щодо показу впевненості: показ оцінки впевненості покращив калібрування довіри, але не покращив точність спільних рішень; локальні пояснення не дали відчутного ефекту на калібрування (розд. 3.2, 5.3). Висновки отримано для дорослих у задачі прогнозу доходу — переносити на учнів лише як аргумент, не як доказ.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Калібрування довіри — знати, коли довіряти ШІ, а коли ні, — ключ до успіху спільних рішень людини й ШІ. | анотація | "A key to their success is to appropriately calibrate human trust in the AI on a case-by-case basis" |
| 2 | Показ оцінки впевненості допомагає калібрувати довіру, але цього недостатньо для кращих рішень. | анотація | "confidence score can help calibrate people's trust in an AI model, but trust calibration alone is not sufficient to improve AI-assisted decision making" |
| 3 | У першому експерименті показ упевненості покращив калібрування довіри (H1 підтверджено). | розд. 3.2 | "results of Experiment 1 showed that displaying confidence score improved trust calibration (H1 supported)" |
| 4 | Оцінки впевненості класифікаторів не завжди відкалібровані, а числова оцінка може бути незрозумілою людям. | розд. 5.1 | "confidence scores are not always well calibrated in ML classifiers [23]. Also a numeric score may not be interpreted meaningfully by all people" |
| 5 | Локальне пояснення не дало відчутного ефекту на калібрування довіри. | розд. 5.3 | "we did not find the explanation to create perceivable effect in calibrating trust in AI predictions." |
| 6 | Учасники — 72 особи з Amazon Mechanical Turk (перший експеримент). | розд. 3.1 | "We recruited 72 participants from Amazon Mechanical Turk for this first experiment." |
