# wang2025

Wang, Morgenstern, Dickerson (2025). Large language models that replace human participants can harmfully misportray and flatten identity groups. Nature Machine Intelligence 7(3):400–411.

Джерело: crossref-api (метадані VoR); повний текст — arXiv 2402.01908 v3 (3 Feb 2025, коментар автора «Accepted at Nature Machine Intelligence»; OpenAlex позначає як submittedVersion). VoR на nature.com у відкритому доступі не знайдено (OpenAlex: VoR is_oa=false). Перевірено: див. meta.json (verify_bib).
Прочитано: основний текст і обговорення (PDF с. 1–11), додатки переглянуто; версія: AAM (arXiv v3, https://arxiv.org/abs/2402.01908v3) — локатори лише розділи/рисунки, сторінки VoR 400–411 не вживати.
Обмеження: 16 демографічних ідентичностей у США, 3200 учасників-людей, чотири LLM (Llama-2-Chat 7B, Wizard Vicuna Uncensored 7B, GPT-3.5-Turbo, GPT-4); відкриті відповіді про думки/досвід, пов'язані з ідентичністю; висновки стосуються підміни людей-учасників із демографічними персонами, а не експертних панелей щодо ПЗ.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | LLM із демографічними персонами схильні спотворювати групи (відтворюють уявлення про групу ззовні, а не самої групи) і «сплющувати» їх. | Abstract | "We argue analytically for why LLMs are likely to both misportray and flatten the representations of demographic groups" |
| 2 | Емпірично: чотири LLM, дослідження з 3200 учасниками-людьми за 16 демографічними ідентичностями. | Abstract | "then empirically show this on 4 LLMs through a series of human studies with 3200 participants across 16 demographic identities." |
| 3 | Спотворення (misportrayal): LLM із заданою ідентичністю радше відтворює думку сторонніх про групу, ніж самої групи. | вступ | "LLMs prompted with a demographic identity will more likely represent what out-group members think of that group, than what in-group members think of themselves." |
| 4 | «Сплющення» (flattening): функції втрат на кшталт крос-ентропії винагороджують найімовірніші відповіді й стирають різнорідність підгруп. | вступ | "This results from likelihood loss functions like cross-entropy that reward models for producing the more likely text outputs, thus erasing subgroup heterogeneity" |
| 5 | Усі чотири моделі на всіх питаннях дають відповіді, менш різноманітні, ніж у людей. | розд. «LLMs flatten groups…», рис. 4 | "all four models on all questions, and across nearly all four measures of diversity we use, generate responses that are flatter than that of humans" |
| 6 | Заходи на етапі виведення (імена, температура) зменшують, але не усувають ці шкоди. | Abstract | "we provide inference-time techniques that we empirically demonstrate do reduce, but do not remove, these harms." |
| 7 | Автори вважають, що ці обмеження зберігатимуться, доки LLM навчають на онлайн-текстах із функціями правдоподібності, тож нові моделі їх легко не усунуть. | розд. Discussion | "These limitations will likely persist so long as LLMs are trained on the current format of online text and with likelihood losses like cross-entropy." |
| 8 | Використання LLM для доповнення (напр. пілотних досліджень), а не заміни людей, автори вважають менш проблемним, хоча закликають до обережності. | вступ | "in certain cases—such as when the goal is to supple- ment rather than replace human participants (e.g., pilot studies), when study costs are otherwise prohibitive" |
| 9 | Дешеве генерування великих «вибірок» може штучно завищувати статистичну потужність досліджень. | розд. Discussion | "this ability to cheaply generate large samples can also increase the opportunity for inflating the statistical power of studies." |

Відповідь на «confirm while reading» (цитувати журнальну версію): запис — VoR (Nature Machine Intelligence 7(3):400–411, з Crossref); прочитано AAM arXiv v3, тому локатори — розділи/рисунки (§ 2.2).
