# rudin2019

Rudin (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. Nature Machine Intelligence, 1(5), 206–215.

Джерело: crossref-api; oa-pdf https://arxiv.org/pdf/1811.10154 (arXiv 1811.10154v3, 22.09.2019; коментар arXiv: «Author's pre-publication version of a 2019 Nature Machine Intelligence article»; OpenAlex: acceptedVersion; та сама прийнята версія є в PMC9122117). Перевірено: verify_bib 2026-11-27 — Crossref і OpenAlex: усі поля збігаються.
Прочитано: розд. 1, 2 повністю, 3 (поч.), 6 (висновок) і фрагмент про контрфактичні пояснення; версія: AAM (arXiv v3, прийнята версія автора) → локатори лише розділи (§ 2.2), без сторінок VoR.
Обмеження: позиційна стаття; аргументи стосуються рішень з високими ставками (кримінальне правосуддя, медицина, фінанси) і переважно структурованих даних; емпіричних порівнянь у масштабі статті немає (є приклади й посилання).
Кластер: xai-core.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Внутрішньо інтерпретовані моделі дають власні пояснення, вірні тому, що модель насправді обчислює. | розд. 1 | "If we instead use models that are inherently interpretable, they provide their own explanations, which are faithful to what the model actually computes." |
| 2 | Інтерпретованість залежить від предметної галузі, тож універсального означення бути не може; зазвичай інтерпретовану модель обмежено за формою, щоб вона була корисною людині або відповідала структурним знанням галузі. | розд. 1 | "Interpretability is a domain-specific notion [4, 5, 6, 7], so there cannot be an all-purpose definition. Usually, however, an interpretable machine learning model is constrained in model form" |
| 3 | Замість «пояснюваного ML», де друга (апостеріорна) модель пояснює першу «чорну скриньку», слід проєктувати внутрішньо інтерпретовані моделі. | анотація; розд. 1 | "There is a way forward – it is to design models that are inherently interpretable." |
| 4 | Пояснення «чорної скриньки» апостеріорною моделлю не може бути цілком вірним: якби воно було цілком вірним, воно збігалося б з оригінальною моделлю. | розд. 2 (ii) | "If the explanation was completely faithful to what the original model computes, the explanation would equal the original model" |
| 5 | Апостеріорні пояснювальні методи дають пояснення, невірні тому, що обчислює оригінальна модель (ключова проблема пояснюваного ML). | розд. 2 (ii) | "Explainable ML methods provide explanations that are not faithful to what the original model computes." |
| 6 | Пояснювальна модель може збігатися з передбаченнями «чорної скриньки», але використовувати зовсім інші ознаки, тобто бути невірною обчисленню. | розд. 2 (ii) | "Even an explanation model that performs almost identically to a black box model might use completely different features, and is thus not faithful to the computation of the black box." |
| 7 | Твердження, що між точністю та інтерпретованістю обов’язково є компроміс, автор називає міфом (для структурованих даних з осмисленими ознаками). | розд. 2 (i) | "It is a myth that there is necessarily a trade-off between accuracy and interpretability." |
| 8 | Контрфактичне пояснення описує мінімальну зміну входу, що дала б протилежне передбачення; для рішень «чорних скриньок» із високими ставками автор вважає такі пояснення загалом недостатніми. | розд. 3 (i) | "A counterfactual explanation describes a minimal change to the input that would result in the opposite prediction." |
| 9 | Інтерпретованість на практиці зазвичай означає набір специфічних для застосування обмежень моделі, а для їх визначення потрібна експертиза галузі. | розд. 3 (ii) | "interpretability usually translates in practice to a set of application-specific constraints on the model." |

## Відповіді на «confirm while reading» (literature-plan § 5.10)
- **Версія:** збережений PDF — прийнята версія автора (AAM), тому локатори — розділи (1; 2 (i), (ii); 3 (i), (ii)). Сторінок VoR (206–215) не наводити, доки не прочитано VoR.
- **Для глосарію:** «інтерпретована модель (за побудовою)» і «внутрішньо інтерпретоване пояснення» узгоджуються з рядами 1–3; Rudin сама каже, що універсального означення інтерпретованості немає (ряд 2), тож у 1.3 її варто подавати як аргумент на користь моделей, інтерпретованих за побудовою, а не як джерело означення.
- **Застереження:** теза ряду 1 (вірність за побудовою) у `jacovi2020` (ряд 8) названа твердженням, яке треба перевіряти; у 1.3 варто показати обидві позиції.
