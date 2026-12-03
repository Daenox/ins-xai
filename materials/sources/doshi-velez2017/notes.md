# doshi-velez2017

Doshi-Velez, Kim (2017). Towards A Rigorous Science of Interpretable Machine Learning. arXiv

Джерело: arxiv-api; oa-pdf https://arxiv.org/pdf/1702.08608 (arXiv 1702.08608v2, 2 Mar 2017). Перевірено: verify_bib 2026-11-26 і 2026-11-27 — arXiv API: назва, перший автор, рік збігаються.
Прочитано: повний текст (с. 1–9); версія: препринт arXiv v2 — це і є цитована версія (версії запису не існує), тому сторінки — це надруковані номери сторінок препринту (с. 1–9), розділи вказано додатково.
Обмеження: позиційна/оглядова робота без емпіричних даних; не рецензована (arXiv) — за § 1 плану рахується як non-PR; таксономія оцінювання запропонована для ML загалом, не для освіти.
Кластер: xai-core.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Автори визначають інтерпретованість у контексті систем машинного навчання як здатність пояснювати або подавати у зрозумілих людині термінах. | розд. 1, с. 2 | "In the context of ML systems, we define interpretability as the ability to explain or to present in understandable terms to a human." |
| 2 | Формального означення пояснення досі немає. | розд. 1, с. 2 | "A formal definition of explanation remains elusive" |
| 3 | Щодо інтерпретованості в ML немає консенсусу ні щодо того, що це таке, ні щодо того, як її оцінювати. | с. 1 | "there is little consensus on what interpretability in machine learning is and how to evaluate it for benchmarking." |
| 4 | Автори пропонують таксономію оцінювання інтерпретованості з трьох рівнів: на основі застосування, за участю людей (людино-орієнтоване) і функціональне. | с. 2; рис. 1 | "we propose a taxonomy for the evaluation of interpretability—application-grounded, human-grounded and functionally-grounded." |
| 5 | Оцінювання на основі застосування — це експерименти з людьми в реальному застосуванні (реальні люди, реальні завдання). | розд. 3.1, с. 4 | "Application-grounded evaluation involves conducting human experiments within a real application." |
| 6 | Як приклад оцінювання на основі застосування автори наводять систему підказок до домашніх завдань, яку оцінюють за тим, чи поліпшуються результати учня в посттесті. | розд. 3.1, с. 4 | "a homework-hint system is evaluated on whether the student achieves better post-test performance" |
| 7 | Оцінювання за участю людей — простіші експерименти з людьми, що зберігають суть цільового застосування (реальні люди, спрощені завдання). | розд. 3.2, с. 5 | "Human-grounded evaluation is about conducting simpler human-subject experiments that maintain the essence of the target application." |
| 8 | Серед завдань для оцінювання за участю людей — вибір кращого з двох пояснень, пряма симуляція виходу моделі та контрфактична симуляція (що змінити, щоб змінилося передбачення). | розд. 3.2, с. 5 | "Counterfactual simulation: humans are presented with an explanation, an input, and an output, and are asked what must be changed to change the method’s prediction to a desired output" |
| 9 | Функціональне оцінювання не потребує експериментів з людьми: воно використовує формальне означення інтерпретованості як замінник якості пояснення (без людей, замінні завдання). | розд. 3.3, с. 5 | "Functionally-grounded evaluation requires no human experiments; instead, it uses some formal definition of interpretability as a proxy for explanation quality." |
| 10 | Функціональне оцінювання доречне, коли клас моделей уже валідовано, наприклад, в експериментах за участю людей, або коли метод ще незрілий чи експерименти з людьми неетичні. | розд. 3.3, с. 5 | "Functionally-grounded evaluations are most appropriate once we have a class of models or regularizers that have already been validated, e.g. via human-grounded experiments." |
| 11 | Твердження дослідження має відповідати типові оцінювання. | розд. 5, с. 9 | "The claim of the research should match the type of the evaluation." |
| 12 | Глобальна інтерпретованість означає знання загальних закономірностей моделі, локальна — знання причин конкретного рішення. | розд. 4.2, с. 7 | "Global interpretability implies knowing what patterns are present in general … while local interpretability implies knowing the reasons for a specific decision" |
| 13 | Потреба в інтерпретованості, за авторами, виникає з неповноти формалізації задачі. | розд. 2, с. 3 | "the need for interpretability stems from an incompleteness in the problem formalization, creating a fundamental barrier to optimization and evaluation." |
| 14 | Не всі системи ML потребують інтерпретованості: пояснення зайве, якщо неприйнятні результати не мають значних наслідків або задача добре вивчена й перевірена. | розд. 2, с. 3 | "Not all ML systems require interpretability." |

## Відповіді на «confirm while reading» (literature-plan § 5.10)
- **Три рівні оцінювання з локаторами:** підтверджено — application-grounded (розд. 3.1, с. 4), human-grounded (розд. 3.2, с. 5), functionally-grounded (розд. 3.3, с. 5–6); таксономія — с. 2, рис. 1 (ряди 4–10).
- **Означення інтерпретованості:** підтверджено — розд. 1, с. 2 (ряд 1).
- **Статус:** лише arXiv, non-PR (за § 1 плану).
- **Для глосарію (§ 349, п. 4, «рівні оцінювання»):** назви в джерелі — "application-grounded", "human-grounded", "functionally-grounded"; на рис. 1 вони позначені як «Real humans / Real tasks», «Real humans / Simple tasks», «No real humans / Proxy tasks». Пропоновані українські відповідники: «оцінювання на основі застосування» (реальні люди, реальні завдання), «оцінювання за участю людей на спрощених завданнях», «функціональне оцінювання (без людей, на замінних показниках)» — остаточне рішення за власником глосарію. Зауваження: термін «human-grounded» автори в заголовку розд. 3.2 називають також "Human-grounded Metrics".
- **Корисне для 1.3/3.3:** ряд 11 дає змогу чесно позиціонувати оцінювання в роботі (Delphi-оцінки LLM-панелі не є ні application-, ні human-grounded оцінюванням з реальними учнями; функціональні перевірки F1–F4 — найближчі до functionally-grounded).
