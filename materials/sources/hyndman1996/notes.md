# hyndman1996

Hyndman, Fan (1996). Sample Quantiles in Statistical Packages. The American Statistician 50(4):361–365.

Джерело: crossref-api (метадані); повний текст — скан VoR із сайту першого автора (https://robjhyndman.com/papers/sample_quantiles.pdf, 2026-11-30), текстовий шар OCR (scripts/docs/ocr_pdf.py); формули звірено із зображенням сторінки 363. Перевірено: див. meta.json (verify_bib).
Прочитано: повний текст (с. 361–365); версія: VoR (скан журнальних сторінок).
Обмеження: огляд визначень вибіркових квантилів у статистичних пакетах станом на 1996 р.; сучасні пакети (R type 7 тощо) у статті не описано — відповідність «type 7» R встановлюється за нумерацією визначень, а не за цим текстом.
Кластер: delphi.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | У статистичних пакетах використовують багато різних визначень вибіркових квантилів, навіть у межах одного пакета. | с. 361 | "There are a large number of different definitions used for sample quantiles in statistical computer packages." |
| 2 | Автори закликають до єдиного стандартного визначення, щоб різні пакети давали однакові результати. | с. 361 | "We argue that there is a need to adopt a standard definition for sample quantiles so that the same answers are produced by different packages and within each package." |
| 3 | Визначення 7 (Gumbel, 1939) — модальна позиція p_k = (k − 1)/(n − 1). | с. 363 | "Definition 7. Gumbel (1939) also considered the modal position pk = modeF(X(k)) = (k − 1)/(n − 1)." |
| 4 | Автори рекомендують медіанно-незміщену оцінку (визначення 8), бо вона має більшість бажаних властивостей і не залежить від розподілу. | с. 361 | "We conclude by recommending that the median-unbiased estimator be used because it has most of the desirable properties of a quantile estimator" |

Відповідь на «confirm while reading»: у плані пунктів немає (призначення — `app:delphi`, тип IQR). Рядок 3 підтверджує формулу визначення 7; що це «type 7» у R — НЕ з цього джерела.
