# zheng2023

Zheng, Chiang, Sheng, Zhuang, Wu, Zhuang, Lin, Li, Li, Xing, Zhang, Gonzalez, Stoica (2023). Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena. In: Advances in Neural Information Processing Systems 36 (NeurIPS 2023, Datasets and Benchmarks Track), pp. 46595–46623. DOI 10.52202/075280-2020.

Джерело: crossref-api (DOI Curran 10.52202/075280-2020; знайдено в BibTeX сторінки NeurIPS); PDF proceedings.neurips.cc (VoR трека Datasets and Benchmarks), 2026-11-29. Перевірено: див. meta.json (verify_bib).
Прочитано: основний текст (розд. 1–6, PDF с. 1–9); додатки переглянуто; версія: VoR NeurIPS (PDF без пагінації Curran 46595–46623) — локатори розділи/таблиці.
Обмеження: судді GPT-4, GPT-3.5, Claude-v1 (2023); завдання — попарне порівняння відповідей чат-асистентів (MT-bench, Chatbot Arena), критерій — корисність (helpfulness); не оцінювання освітнього ПЗ і не Делфі.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Задокументовані вади LLM-суддів: позиційне упередження, упередження на користь багатослівності, самопідсилення і обмежена здатність міркувати. | Abstract | "We examine the usage and limitations of LLM-as-a-judge, including position, verbosity, and self-enhancement biases, as well as limited reasoning ability" |
| 2 | Позиційне упередження — схильність LLM віддавати перевагу певним позиціям (напр. першій відповіді). | с. 46598 (розд. 3.3) | "Position bias is when an LLM exhibits a propensity to favor certain positions over others." |
| 3 | Усі досліджені судді мали сильне позиційне упередження; лише GPT-4 давав узгоджені результати більш ніж у 60 % випадків. | розд. 3.3, табл. 2 | "we found all of them exhibit strong position bias. Most LLM judges favor the first position." |
| 4 | Упередження багатослівності — перевага довшим відповідям, навіть коли вони не кращі. | розд. 3.3, табл. 3 | "Verbosity bias is when an LLM judge favors longer, verbose responses, even if they are not as clear, high-quality, or accurate as shorter alternatives." |
| 5 | Самопідсилення — LLM-судді можуть віддавати перевагу власним відповідям; дані автори вважають недостатніми для остаточного висновку. | розд. 3.3 | "Due to limited data and small differences, our study cannot determine whether the models exhibit a self-enhancement bias." |
| 6 | LLM-судді помиляються в оцінюванні навіть простих математичних задач, бо їх «збивають» надані відповіді. | розд. 3.3 | "although GPT-4 can solve the problem (when asked separately), it was misled by the provided answers, ultimately resulting in incorrect judgment." |
| 7 | Захід проти позиційного упередження: оцінювати двічі з переставленими відповідями і зараховувати перемогу лише за збігу. | розд. 3.4 | "call a judge twice by swapping the order of two answers and only declare a win when an answer is preferred in both orders." |
| 8 | Згода GPT-4 з людьми-експертами на MT-bench (без нічиїх) — 85 %, вища за згоду між людьми (81 %). | розд. 4.2, табл. 5 | "The agreement under setup S2 (w/o tie) between GPT-4 and humans reaches 85%, which is even higher than the agreement among humans (81%)." |
| 9 | Обмеження (автори): робота зосереджена на корисності й нехтує безпекою; кілька вимірів якості зведено в одну метрику. | розд. 6 | "This paper emphasizes helpfulness but largely neglects safety." |

Відповідь на «confirm while reading» (які упередження суддів задокументовано, з локатором): підтверджено — позиційне, багатослівності, самопідсилення (не доведене), обмежене міркування; розд. 3.3 і табл. 2–3. Сторінок Curran у PDF немає, тож локатори — розділи/таблиці.
