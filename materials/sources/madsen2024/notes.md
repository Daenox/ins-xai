# madsen2024

Madsen, Chandar, Reddy (2024). Are self-explanations from Large Language Models faithful?. Findings of the Association for Computational Linguistics ACL 2024, 295–337.

Джерело: crossref-api; oa-pdf https://aclanthology.org/2024.findings-acl.19.pdf (ACL Anthology, publishedVersion). Перевірено: verify_bib 2026-11-27 — Crossref: усі поля збігаються; OpenAlex: лише назва контейнера (серійна «Findings of ACL») — хибна тривога скрипта (див. BLOCKER у `docs/state/lit-xai.md`).
Прочитано: анотація, розд. 1, 2 (поч.), 6 (суміжні роботи, кінець), 7, «Limitations»; результати (розд. 4–5, додатки) переглянуто; версія: VoR (друкована пагінація 295–337; PDF с. N = с. 294 + N).
Обмеження: відкриті LLM 2023 р. (Llama2 70B/7B, Falcon 40B/7B, Mistral 7B); англомовні набори класифікації (IMDB, bAbI, MCTest, RTE); перевіряються лише три типи самопояснень (контрфактичні, атрибуція ознак, редагування), а не вільні текстові пояснення; не Gemini, не освітні діалоги.
Кластер: xai-core.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Переконливі, але хибні самопояснення LLM можуть створювати необґрунтовану впевненість у моделі й підвищувати ризик; тому важливо вимірювати, чи відображають вони справжню поведінку моделі. | с. 295 (анотація) | "convincing and wrong self-explanations can lead to unsupported confidence in LLMs, thus increasing risk. Therefore, it’s important to measure if self-explanations truly reflect the model’s behavior." |
| 2 | Самопояснення — пояснення, які LLM продукує сама й якими обґрунтовує власну поведінку. | с. 295 | "Because LLMs produce these explanations themselves and they provide justification for their own behavior, we term them self-explanations." |
| 3 | Вірність самопояснень залежить від типу пояснення, моделі й завдання, тому самопоясненням не слід довіряти загалом. | с. 295 (анотація) | "Our results demonstrate that faithfulness is explanation, model, and task-dependent, showing self-explanations should not be trusted in general." |
| 4 | Автори вимірюють вірність перевірками самоузгодженості: якщо модель каже, що певні слова важливі для передбачення, без цих слів вона не повинна змогти його зробити. | с. 295 (анотація); рис. 1 | "if an LLM says a set of words is important for making a prediction, then it should not be able to make its prediction without these words." |
| 5 | Вірність у розумінні інтерпретованості — чи відображає пояснення справжній процес міркування моделі — важко виміряти, бо істинна відповідь недоступна. | с. 296 | "It also doesn’t tell us if the self-explanations truly reflect the model’s reasoning process, known as interpretability-faithfulness (Jacovi and Goldberg, 2020; Doshi-Velez and Kim, 2017)." |
| 6 | За даними Chen et al. (2023), на які посилаються автори, самопояснення дуже переконливі для людей (правдоподібність), але не корелюють із симульованістю, тобто можуть вводити в оману. | с. 302 (розд. 6) | "self-explanations are very convincing to humans (plausibility) but there is no correlation with simulatability." |
| 7 | Висновок: залежність від завдання означає, що самопояснення LLM загалом не можна вважати надійними; ще менше підстав довіряти вільним поясненням, які неможливо перевірити самоузгодженістю. | с. 302 (розд. 7) | "The task dependence is concerning as it means LLM self-explanations cannot generally be trusted. There is also no reason to trust more free-form explanations where faithfulness can not be evaluated" |
| 8 | Це підвищує ризик, бо люди можуть хибно вважати, що LLM здатні пояснити самі себе. | с. 302 (розд. 7) | "individuals may have the misconception that LLMs can explain themselves (Chen et al., 2023)." |
| 9 | Обмеження авторів: метод ґрунтується на припущенні, що модель правильно інтерпретує запити, і це неможливо повністю перевірити. | с. 303 (Limitations) | "Our work is based on a fundamental assumption that the prompts are interpreted correctly by the model. This is not possible to completely verify." |

## Відповіді на «confirm while reading» (literature-plan § 5.10)
- **Знахідки та їхні межі:** ряди 3, 6–8; межі — ряди 9 і заголовок «Обмеження»: лише три типи самопояснень, п’ять відкритих моделей 2023 р., англомовні класифікаційні набори. Для `fig:faithfulness` і 2.4 джерело підтримує тезу «самопояснення LLM не можна вважати вірними за замовчуванням», а не «самопояснення завжди невірні».
- **Ряд 6** — вторинне посилання (Chen et al. 2023); цитувати як «за даними, наведеними в [madsen2024]» або не використовувати як основну підтримку.
- **Для 2.4:** вільні текстові пояснення (як поле `explanation` у «ІНС з XAI») належать саме до тих, які автори вважають неперевірюваними самоузгодженістю (ряд 7).
