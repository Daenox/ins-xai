# barrett2025

Barrett, Fox, Krook, Mondal, Mylius, Tlaie (2025). Assessing confidence in frontier AI safety cases. arXiv:2502.05791 [cs.CY].

Джерело: arXiv API; PDF https://arxiv.org/pdf/2502.05791 (v1, 9 Feb 2025; 48 с.). Опублікованої версії не знайдено (arXiv v1 — єдина версія, без journal_ref/DOI; OpenAlex 2026-11-29 — лише запис arXiv). Перевірено: див. meta.json (verify_bib, arXiv API).
Прочитано: повний текст розд. 4 (с. 17–21: LLM-Делфі, валідація), анотація, Executive Summary (с. 2–3) і висновки (с. 42–43); решта (Assurance 2.0, safety case щодо кібер-зловживань) переглянута побіжно. Версія: препринт arXiv v1. Не рецензовано (non-PR).
Обмеження: LLM-Делфі тут — інструмент ймовірнісних прогнозів (бінарні події Metaculus) для safety cases, а не оцінювання освітнього ПЗ; одна модель (GPT-4o-mini), одна валідація на 100 питаннях; тенденція «більша дисперсія — частіше хибно» має p = 0,053 (не досягає 0,05); автори вдалися до LLM-експертів, бо не мали доступу до людей-експертів.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Автори пропонують метод Делфі, повністю реалізований на LLM, для відтворюваної і прозорої ймовірнісної оцінки впевненості. | с. 1 | "We introduce a method for better enabling reproducibility and transparency in probabilistic assessment of confidence in argument leaf nodes through a purely LLM-implemented Delphi method." |
| 2 | Реалізація: 50 віртуальних експертів — екземплярів GPT-4o-mini, кожному призначено одну з 40 попередньо визначених ролей (циклічно). | с. 17 | "We configured a panel of 50 virtual experts, each assigned to one of 40 predefined roles spanning diverse domains relevant to forecasting and foresight." |
| 3 | До п'яти раундів; у кожному експерт отримує сценарій і підсумок попередніх раундів та дає ймовірність 0–100 %. | с. 18 | "Our implementation (Fig. 5 A) takes place over a maximum of five iterative rounds per scenario, or until consensus is achieved" |
| 4 | Висока температура (t = 1,5) для різноманіття думок; крайні значення дають непридатні (t = 2) або надто схожі (t = 0) відповіді. | с. 18 | "extreme values yield either useless responses (t = 2) or too similar ones (t = 0)." |
| 5 | Критерій консенсусу — стандартне відхилення оцінок експертів менше 10 %; інакше наступний раунд. | с. 18 | "If the standard deviation in the predictions across experts is below the consensus threshold (σ < 10%), we terminate the process early" |
| 6 | Підсумкова ймовірність — середнє, зважене оберненим стандартним відхиленням відповідей експерта між раундами. | с. 18 | "The weights are inversely proportional to the dispersion of each expert’s responses, measured as the inverse of its standard deviation across rounds" |
| 7 | Валідація на 100 розв'язаних бінарних питаннях Metaculus після межі знань моделі; LLM-Делфі дав менш поляризовані ймовірності і кращу калібрувальну оцінку. | с. 18 | "we found that the former features less polarised probabilities than the latter, thus yielding a better calibration score" |
| 8 | Сценарії з більшою дисперсією відповідей частіше виявлялися хибними (тенденція, p = 0,053, n = 100). | с. 18 | "(p = 0.053, Mann-Whitney U-test; n = 100 scenarios) by which those scenarios featuring responses with higher variance (less consensus) are more likely to be incorrect." |
| 9 | Обмеження (автори): межа знань LLM — модель не враховує недавніх змін, що збільшує розкид прогнозів. | с. 20 | "A key limitation is the LLM’s knowledge cutoff, leaving it reliant on patterns from prior data and unable to fully account for recent changes or emerging trends." |
| 10 | Автори вважають, що метод можна покращити поєднанням людей і LLM-експертів. | с. 19 | "We believe that our LLM-based Delphi elicitation could be significantly enhanced by using a mix of human-LLM experts." |
| 11 | Мотив (автори): LLM-експертів використали, бо не мали доступу до людей-експертів або часу на їх залучення. | с. 43 | "We initially took this approach because we wanted to explore the Delphi approach, but did not have access to, or time to engage actual human experts." |
| 12 | Обмеження (автори): потрібні подальші дослідження, чи стійко LLM прогнозують на рівні людей; надалі очікують людей-експертів, можливо з LLM-підтримкою. | с. 43 | "In the interim however, we would foresee that human experts would be used in a Delphi process either on their own or augmented with AI/LLMs." |
| 13 | Автори стверджують, що температура як параметр розкиду підвищує відтворюваність підходу (твердження авторів, не перевірене незалежно). | с. 17 | "making use of LLM instances as experts for the Delphi method provides the advantage that variability can be parametrically tuned (through the temperature parameter)." |

Відповідь на «confirm while reading» (як реалізовано Делфі лише на LLM): підтверджено — розд. 4.1–4.2, с. 17–19, рис. 5 (рядки 2–6). Опублікованої версії не знайдено; цитувати як препринт arXiv (non-PR).
