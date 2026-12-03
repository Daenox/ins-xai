# piech2015

Piech, Bassen, Huang, Ganguli, Sahami, Guibas, Sohl-Dickstein (2015). Deep Knowledge Tracing // Advances in Neural Information Processing Systems 28 (NIPS 2015) / eds. C. Cortes, N. Lawrence, D. Lee, M. Sugiyama, R. Garnett. Curran Associates, Inc., 2015. P. 505–513. (Препринт: arXiv:1506.05908, де другий автор — Jonathan Spencer.)

Джерело: опублікована версія NeurIPS (https://proceedings.neurips.cc/paper_files/paper/2015/file/bac9162b47c56fc8a4d2a519803d51b3-Paper.pdf, `file.pdf`, 9 с.; сторінка збірника `neurips/landing.html`, BibTeX збірника `neurips/bibtex.bib`); препринт arXiv v1 (19.06.2015) збережено як `preprint-arxiv.pdf`. Перевірено: так (2026-12-02, bib-r1: ручна звірка з офіційною сторінкою та BibTeX збірника; verify_bib — local-files). Сторінки 505–513 офіційна сторінка не наводить (поле pages порожнє); їх дають OpenAlex (W650350307) і Semantic Scholar, що узгоджується з 9 сторінками PDF.
Прочитано: повний текст. Версія: з 2026-12-02 цитується опублікована версія NeurIPS (REG-53, R1-037); до цього — препринт arXiv v1. Цитати звірено з текстом NeurIPS 2026-12-02: рядки 1, 3, 5, 7, 8 збігаються дослівно; рядок 4 у NeurIPS сформульовано інакше (цитату замінено); рядок 2 у NeurIPS стоїть у розд. 3.1 (підпис до рис. 2), а не в розд. 1.1 препринту; у табл. 1 NeurIPS для симульованих даних DKT = 0,75 (у препринті 0,82; рядок 6 виправлено).
Сторінки: власна нумерація PDF NeurIPS 1–9; у рядках подано сторінки збірника (с. 504 + номер сторінки PDF), напр. с. 1 PDF = с. 505.
Обмеження: набори даних — симульовані студенти, Khan Academy (математика 8 класу), Assistments; метрика — AUC; про інтерпретовність: автори стверджують «straightforward interpretation» лише щодо структури впливу вправ, а не окремих вузлів прихованого шару.
Кластер: its-sm.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Глибоке відстеження знань (DKT) застосовує рекурентні нейронні мережі, «глибокі» в часі, до задачі відстеження знань; латентний стан знань навчається з даних, а не задається вручну. | с. 505 (розд. 1, с. 505) | "allows the latent variable representation of student knowledge to be learned from data rather than hard-coded." |
| 2 | Вхід моделі — послідовність пар «тег вправи, правильність відповіді»; вихід — імовірність правильної відповіді на кожну вправу набору. | с. 508 (розд. 3.1, рис. 2, с. 508) | "the prediction (yt) is a vector representing the probability of getting each of the dataset exercises correct." |
| 3 | Автори заявляють про 25 % приросту AUC над найкращим попереднім результатом на еталонному наборі та про те, що експертні анотації умінь не потрібні. | розд. 1, с. 505 | "A 25% gain in AUC over the best previous result on a knowledge tracing benchmark." |
| 4 | Автори описують BKT як найпоширеніший підхід, що моделює латентні знання набором бінарних змінних (одна на поняття), а початкова модель не допускає забування. | розд. 2.1, с. 506 | "The original model formulation assumed that once a skill is learned it is never forgotten." |
| 5 | Автори вказують обмеження BKT: бінарне подання розуміння може бути нереалістичним, а значення прихованих змінних і їх зв'язок із вправами можуть бути неоднозначними. | розд. 2.1, с. 506 | "the binary representation of student understanding may be unrealistic." |
| 6 | Результати AUC: на Assistments DKT 0,86 проти 0,67 (стандартна BKT) і 0,69 (найкращий результат у літературі); на Khan Math 0,85 проти 0,68; на симульованих даних 0,75 проти 0,54. | розд. 5, табл. 1, с. 510 | "DKT is the result of using LSTM Deep Knowledge Tracing." |
| 7 | Для оцінювання автори симулювали віртуальних студентів і віртуальні поняття (синтетичні дані як контрольоване середовище). | розд. 5, с. 510 | "We simulate virtual students learning virtual concepts and test how well we can predict responses in this controlled setting." |
| 8 | Автори вважають, що навчена модель дозволяє відкривати залежності між вправами (передумови) через вплив J_ij. | розд. 4.2, с. 509 | "dependencies captured by the RNN recovers the pre-requisites associated with exercises." |

## Відповіді на «confirm while reading» (literature-plan § 5.6)
- **Версія NeurIPS:** з 2026-12-02 запис бібліографії — опублікована версія NeurIPS (inproceedings, т. 28, с. 505–513, без DOI); звірку рядків і сторінки див. у заголовку.
- **Що саме таблиця `tab:learner-models` може стверджувати про DKT:** вхід/вихід (рядок 2), навчання з даних без експертних анотацій (рядки 1, 3), недоліки BKT з погляду авторів (рядки 4, 5). Про те, що DKT «непрозорий», у цій статті прямо не сказано; для цього використовувати Khajah та ін. (2016, розд. 1, рядок 3).
