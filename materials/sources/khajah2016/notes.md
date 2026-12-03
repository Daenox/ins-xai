# khajah2016

Khajah, Lindsey, Mozer (2016). How Deep is Knowledge Tracing? // Proceedings of the 9th International Conference on Educational Data Mining (EDM 2016) / eds. T. Barnes, M. Chi, M. Feng. International Educational Data Mining Society, 2016. P. 94–101. (Препринт: arXiv:1604.02416.)

Джерело: опублікована версія у збірнику EDM 2016 (https://educationaldatamining.org/EDM2016/proceedings/paper_144.pdf, `file.pdf`, 8 с., друковані сторінки 94–101 у колонтитулі); препринт arXiv збережено як `preprint-arxiv.pdf`. Перевірено: так (2026-12-02, bib-r1: ручна звірка з титульною сторінкою статті, front matter збірника `edm/edm2016_frontmatter.pdf` і сторінкою збірника `edm/proceedings.html`; verify_bib — local-files).
Прочитано: повний текст. Версія: з 2026-12-02 цитується опублікована версія EDM 2016 (REG-53, R1-037); до цього — препринт arXiv. Усі дев'ять цитат нижче знайдено дослівно в тексті EDM (2026-12-02); номери розділів у версії EDM ті самі. Сторінки — друковані сторінки збірника.
Обмеження: порівняння BKT і DKT на чотирьох наборах даних (Assistments, Synthetic, Spanish — 182 учні середньої школи, Statics — коледж); показники — AUC на тестових вибірках; висновки про «індистингвабельність» стосуються розширених варіантів BKT (забування, відкриття умінь, латентні здібності).
Кластер: its-sm.

| ID | Твердження (як у роботі, українською) | Сторінка | Цитата (дослівно, мовою джерела, ≤ 30 слів) |
|---|---|---|---|
| 1 | Автори показують, що розширений BKT досягає якості прогнозу, що не відрізняється від глибокого відстеження знань (DKT). | анотація, с. 94 | "BKT achieves a level of performance indistinguishable from that of DKT." |
| 2 | На думку авторів, відстеження знань може бути галуззю, що не потребує «глибини»: неглибокі моделі на кшталт BKT можуть працювати так само добре та дають більшу інтерпретовність. | анотація, с. 94 | "shallow models like BKT can perform just as well and offer us greater interpretability and explanatory power" |
| 3 | У глибоких моделей неможливо інтерпретувати окремі ваги й активації; це різка протилежність параметричним моделям. | с. 94 (розд. 1, с. 94) | "interpreting individual weights and individual unit activations in a network is pretty much impossible." |
| 4 | BKT має чотири параметри: P(K0=1), перехід «не опановано → опановано», вгадування (guess) і помилка (slip) після опанування. | розд. 1.2, с. 95 | "the probability of answering incorrectly due to a slip following skill mastery." |
| 5 | Стандартна BKT припускає відсутність забування, бо її зазвичай застосовують на коротких інтервалах. | розд. 1.2, с. 95 | "the model assumes no forgetting, i.e., K cannot transition from 1 to 0." |
| 6 | DKT із 200 прихованими LSTM-вузлами і 50 уміннями має близько 250 000 вільних параметрів проти 200 параметрів BKT для 50 умінь. | с. 96 (розд. 1.2, с. 96) | "DKT has roughly 250,000 free parameters (connection strengths). Contrast this number with the 200 free parameters required for embodying 50 different skills in BKT." |
| 7 | Автори виявили свідчення того, що DKT і BKT у вихідній роботі оцінювали за різними процедурами, що зміщувало порівняння проти BKT. | розд. 4 «Discussion», с. 100 | "different procedures may have been used to evaluate DKT and BKT in [22], leading to a bias against BKT." |
| 8 | Після усунення зміщення DKT усе ж має реальний виграш над базовою BKT; розширення BKT (забування, латентні здібності, відкриття умінь) виграш нівелюють у середньому за чотирма наборами даних. | розд. 4 «Discussion», с. 100 | "the enhanced BKT achieved a level of performance on average indistinguishable from that of DKT over the four data sets tested." |
| 9 | Піч та ін. повідомляли про 25 % приросту AUC над найкращим попереднім результатом на Assistments. | розд. 1, с. 95 | "DKT achieves a reported 25% gain in AUC (a measure of prediction quality) over the best previous result on the Assistments benchmark." |

## Відповіді на «confirm while reading» (literature-plan § 5.6)
- **Порівняння BKT і DKT:** підтверджено (рядки 1, 7, 8). Важливо: це не доводить, що BKT «краще» за DKT; автори кажуть про відсутність відмінності після розширень BKT і про вищу інтерпретовність (рядки 2, 3).
- **Версія EDM у збірнику:** з 2026-12-02 запис бібліографії — опублікована версія EDM 2016 (inproceedings, с. 94–101, без DOI); збірник верифіковано вручну (див. заголовок), друковані сторінки внесено в рядки 1–9.
