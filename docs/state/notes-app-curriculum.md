# notes-app-curriculum (state)
Status: DONE (2026-12-01)
Goal: close citation gaps in my_thesis/appendices/app-curriculum.tex (notes rows + % src), MON web-page sentence.

Rows added (PDF page numbers; quotes verified against the PDF text layer by script):
- ryvkind2023#7 (PDF 6-12, 7 кл. topics), #8 (13-21, 8 кл.), #9 (22-29, 9 кл.), #10 (18, дизайн вебсторінок), #11 (19, 2.4.3-10)
- morze2023#5 (10, overview table, info literacy), #6 (10, веб: 8 кл. автоматизоване створення / 9 кл. вебдизайн, by coordinates), #7 (21, 7 кл. структура сайту)
- bondarenko2023#5 (4, табл. 2)
- hromko2023#6 (6, table start), #7 (7, table continuation)
- pasichnyk2023#7 (24, HTML topics), #8 (24, CSS/flex/макет)
- mon-letter-2026#23 (47, вебресурс only as example of digital product)

% src updated in app-curriculum.tex: lines for morze (text + table), ryvkind table, bondarenko table, hromko table, K1 (ryvkind#10;#11), K3 (pasichnyk#7;#8), K4 web (mon-letter-2026#23).
Corrections: pasichnyk2023 cite с. 24–27 -> с. 24 (pp. 26–27 are the next topic «Стиль цифрового образу»; p. 25 holds results only). K1 wording «результати щодо ергономіки…» -> «зміст теми щодо ергономіки…» (on p. 18 these are content, not results). K4 MON sentence reworded to a literal statement.
Checks: check_thesis --section app:curriculum: 0 fail; pytest -k "notes or source or cite or checker": 152 passed.
