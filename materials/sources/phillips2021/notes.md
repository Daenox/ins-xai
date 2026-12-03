# phillips2021

Phillips, Hahn, Fontana, Yates, Greene, Broniatowski, Przybocki (2021). Four principles of explainable artificial intelligence (NISTIR 8312). National Institute of Standards and Technology.

Джерело: crossref-api; oa-pdf https://doi.org/10.6028/nist.ir.8312 (офіційний PDF NIST, publishedVersion). Перевірено: verify_bib 2026-11-27 — Crossref і OpenAlex: усі поля збігаються.
Прочитано: анотація, «Executive Summary», розд. 2 (2.1–2.5) повністю; решта (розд. 3–8: категорії пояснень, алгоритми, людські пояснення) переглянута; версія: **остаточний** звіт NISTIR 8312, вересень 2021 (звороток титулу, PDF с. 3: «Natl. Inst. Stand. Technol. Interag. Intern. Rep. 8312, 43 pages (September 2021)»), не чернетка 2020 р. Локатори — друкована пагінація звіту: анотація — с. i (PDF с. 4), «Executive Summary» — с. ii (PDF с. 5); основний текст з розд. 1 — арабські номери (PDF-сторінка = друкована + 7).
Обмеження: звіт (non-PR за § 1 плану); принципи — нормативні орієнтири, а не обов’язкові вимоги чи стандарт; не про освіту.
Кластер: xai-core.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Принцип «Пояснення»: система надає або містить супровідні докази чи причини для своїх результатів і/або процесів. | с. 2 | "Explanation: A system delivers or contains accompanying evidence or reason(s) for outputs and/or processes." |
| 2 | Принцип «Змістовність»: система надає пояснення, зрозумілі цільовим споживачам. | с. 3 | "Meaningful: A system provides explanations that are understandable to the intended consumer(s)." |
| 3 | Принцип «Точність пояснення»: пояснення правильно відображає причину отримання результату і/або точно відображає процес системи. | с. 3 | "Explanation Accuracy: An explanation correctly reflects the reason for generating the output and/or accurately reflects the system’s process." |
| 4 | Принцип «Межі знань»: система працює лише в умовах, для яких її розроблено, і коли досягає достатньої впевненості у своєму результаті. | с. 3 | "Knowledge Limits: A system only operates under conditions for which it was designed and when it reaches sufficient confidence in its output." |
| 5 | Щоб систему вважали пояснюваною, вона передусім мусить мати пояснення; решта три принципи — фундаментальні властивості цих пояснень. | с. 3, рис. 1 | "Arrows indicate that for a system to be explainable, it must provide an explanation. The remaining three principles are the fundamental properties of those explanations." |
| 6 | Пояснення в звіті операційно визначено як докази, підтримку або міркування, пов’язані з результатом чи процесом системи. | с. 2 | "An explanation is the evidence, support, or reasoning related to a system’s output or process." |
| 7 | Принципи «Пояснення» і «Змістовність» не вимагають, щоб пояснення правильно відображало процес системи; цю вимогу додає «Точність пояснення». | розд. 2.3, с. 4 | "These two principles do not require that an explanation correctly reflects a system’s process for generating its output. The Explanation Accuracy principle imposes veracity on a system’s explanations." |
| 8 | Точність пояснення — окреме поняття від точності рішення: незалежно від того, чи правильне рішення, пояснення може точно або неточно описувати, як система дійшла висновку. | розд. 2.3, с. 4 | "Explanation accuracy is a distinct concept from decision accuracy." … "the corresponding explanation may or may not accurately describe how the system came to its conclusion" |
| 9 | Змістовність залежить від аудиторії: розробникам і кінцевим користувачам потрібні різні пояснення, тож розробники мають враховувати цільову аудиторію. | розд. 2.2, с. 3–4 | "Therefore, developers need to consider the intended audience [44]." |
| 10 | Точність і змістовність пояснення взаємодіють: детальне пояснення може точно відображати обробку, але бути менш доступним, а коротке — зрозумілим, але неповним. | розд. 2.3, с. 5 | "explanation accuracy and meaningfulness interact." |
| 11 | Межі знань: система визначає випадки, для яких її не розроблено, або коли її відповіді ненадійні, і не дає судження, коли це може бути недоречним. | розд. 2.4, с. 5 | "The Knowledge Limits principle states that systems identify cases in which they were not designed or approved to operate, or in cases for which their answers are not reliable." |
| 12 | Пояснення того, чому система повелася певним чином, може бути зрозумілішим, ніж пояснення того, чому вона так не повелася. | розд. 2.2, с. 4 | "stating why the system did behave a certain way can be more understandable than describing why it did not behave a certain way [76]." |
| 13 | Універсальних пояснень не існує: різним користувачам потрібні різні типи пояснень. | анотація, с. i (PDF с. 4) | "Because one-size-fits-all explanations do not exist, different users will require different types of explanations." |

## Відповіді на «confirm while reading» (literature-plan § 5.10)
- **Дослівні формулювання чотирьох принципів:** підтверджено — ряди 1–4 (с. 2–3; ті самі формулювання — у «Executive Summary», с. ii).
- **Звірка з перефразуваннями `xai-design.md` § 11:**
  - Explanation — «the system supplies evidence or reasons for its outputs»: **неповне** — у джерелі «evidence or reason(s) for outputs **and/or processes**» (ряд 1).
  - Meaningful — «understandable to the intended users»: **майже точне** — у джерелі «intended consumer(s)» (ряд 2).
  - Explanation accuracy — «correctly reflects how the output was produced»: **по суті відповідає**, але джерело має дві частини: «correctly reflects the reason for generating the output **and/or accurately reflects the system’s process**» (ряд 3).
  - Knowledge limits — «signals conditions it was not designed for, or when it does not know»: **відрізняється**: дослівно принцип каже, що система **працює лише** в умовах, для яких її розроблено, **і коли досягає достатньої впевненості** (ряд 4); формулювання «визначає випадки…, коли відповіді ненадійні» є в розд. 2.4 (ряд 11). Перефразування слід виправити власнику `xai-design.md`.
- **Для глосарію (українські відповідники, пропозиція):** «пояснення»; «змістовність» (meaningful — пояснення зрозуміле цільовому споживачеві); «точність пояснення» (explanation accuracy; NIST відрізняє її від точності рішення, ряд 8 — найближче до «вірності» в розумінні `jacovi2020`, але NIST не вживає терміна faithfulness); «межі знань».
- **Версія:** остаточний NISTIR 8312 (вересень 2021), не чернетка 2020 р. Звіт → non-PR.
- **Для E2 «чому не»:** ряд 12 (NIST посилається на [76] = Lim, Dey, Avrahami 2009, CHI, DOI 10.1145/1518701.1519023, тобто `lim2009a`; перевірено за списком літератури звіту) — ще одне застереження щодо зрозумілості пояснень «чому не».
