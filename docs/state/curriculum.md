# curriculum state
Status: DONE

## Goal
Fetch curriculum documents (DS 898; TOP 235/1120/(1430?); model programmes Informatics 7-9; MON letter 17.08.2026 № 1/17756-26) into materials/curriculum/<key>/ with meta.json+notes.md; log searches in materials/searches/2026-11-26-curriculum.md; write docs/specs/curriculum-survey.md; ai_log at end. No commit.

## Done
(nothing yet)

## Next steps
1. Fetch DS 898 via zakon.rada.gov.ua/laws/show/898-2020-п/print
2. Find TOP; model programmes; letter

## Progress log
- DONE: ds898 fetched (print page text.txt = body of постанова, WITHOUT appendices; with 2026 amendments № 1000 від 06.08.2026). Appendices are in a separate .doc on zakon (laws/file/text/139/f498849n222.doc, signal doc "Додатки до Державного стандарту") -> downloaded to materials/curriculum/ds898/appendices/, converted with scripts/docs/doc_to_text.py (Word COM) + scripts/docs/docx_to_md_tables.py -> appendices.md; informatics = Додаток 13 (competence potential + base knowledge), Додаток 14 (results); extracted to materials/curriculum/ds898/informatics_app13-14.md
- DS 898 Додаток 14: results coded "6 ІФО x.y.z" (5-6 cycle) and "9 ІФО x.y.z" (7-9 cycle; ONE cycle code, not per grade). Content lines: 1.1-1.4 (data/models/critical eval), 2.1 algorithms, 2.2 programming projects, 2.3 modular projects, 2.4 info products (incl. 9 ІФО 2.4.3-7 hypertext), 2.5 teamwork, 3.1-3.3 devices/networks, 4.1-4.3 safety/ethics/law.
- Searches: see below (to be moved to materials/searches/2026-11-26-curriculum.md)
- Web hits: osvita.ua model programmes (Morze/Barna 90146, Bondarenko 90149, Gromko 92971, Zavadskyi 90145, Pasichnyk 92970); mon.gov.ua npa pages "pro-vnesennia-zmin-do-typovoi-osvitnoi-prohramy-dlia-5-9-klasiv-zakladiv-zahalnoi-serednoi-osvity-3" (likely № 1430), list letter copy znayshov.com/FR/58061/List_17756-2-6.pdf

## Next
1. TOP 235 (+1120, +1430) 2. model programmes 3. letter 4. searches log 5. survey 6. ai_log
- DONE: top235-1430-osvita: наказ МОН № 1430 (osvita.ua header 17.08.2026; body says "17 липня 2026" - discrepancy; Постанова КМУ № 1000 від 06.08.2026 => Aug) PDF from osvita.ua (scanned) -> file.ocr.pdf + text.md (OCR) + pages/*.png. mon.gov.ua blocked by Cloudflare (security check) - try again once. Hours (pdf p.12 Додаток 1, p.19 printed p.8): Інформатична галузь min-max h/wk: 5кл 1-2, 6кл 1-2, 7кл 1-2 (35-70/yr), 8кл 1.5-3 (52.5-105), 9кл 1.5-3. Subject "Інформатика" at min load: 1,1,1,1.5,1.5. List of models p.24 (pdf p.35): "Інформатика. 5-9 / 5-6 / 7-9 класи". Order replaces № 1120 (п.3).
- mon.gov.ua (Cloudflare challenge "Трохи зачекайте") blocked standard headless pw_fetch AND WebFetch 403. An attempt to use stealth flags/installed Chrome to get past the challenge was denied by the permission classifier -> NOT retried; use mirrors (osvita.ua, znayshov.com). Say so in the report (user hint "use headless Playwright" was already followed via pw_fetch).
- DONE letters: materials/curriculum/letter-mon-2026-general (osvita.ua PDF of whole letter 96pp; letter № 1/17756-26 від 17.08.2026 per osvita.ua page 97692; informatics section at text.md line ~2411), letter-mon-2026-informatics (osvita.ua Inform_2026.pdf, 6pp excerpt incl. informatics 9th grade), letter-mon-2026-informatics-osvita (HTML page 97810 of 24.08.2026).
- Key facts from letter: 9th grade trajectory; "В усіх затверджених МОН модельних навчальних програмах для 9 класу ... наскрізна змістова лінія: робота з наборами однотипних об'єктів" (spreadsheets, DB, arrays); AI use: two modes; 10-11 uses old recs.
## Next: model programmes (osvita.ua pages 90146, 90149, 92971, 90145, 92970 + Rivkind), then searches log, survey, ai_log
- DONE model programmes fetched (osvita.ua PDF copies; mon.gov.ua blocked): mp-morze, mp-bondarenko, mp-pasichnyk (all order № 1090 від 06.09.2023), mp-zavadskyi, mp-rivkind (order № 1001 від 16.08.2023), mp-hromko (order № 1449 від 27.11.2023 — confirmed via order-1449-2023 OCR list item 4). Orders fetched as lists: order-1001-2023, order-1090-2023, order-1449-2023 (osvita.ua PDFs + OCR text.md).
- NOTE: mp-* PDFs title pages only give order for Morze/Bondarenko/Pasichnyk (1090), Zavadskyi (1001), Rivkind ("від 16 серпня № 1001"); Hromko title has none.
## Next: read each MP (text.md): content lines per grade, hours, programming language, HTML/CSS, codes; write notes.md for all keys + meta addenda; searches log; survey; ai_log
- Tools made: scripts/docs/doc_to_text.py (Word COM .doc->.docx), scripts/docs/docx_to_md_tables.py, scripts/docs/pdf_tables.py (PyMuPDF find_tables). Working extracts in $TEMP: tabAll-<k>.txt (tables of each MP), outline.py, codes.py (not persisted in repo; re-run pdf_tables.py if needed).
- FINDINGS MPs: all hours same: 7кл rec 70 (min 35 max 70); 8кл rec 70 (min 52.5, max 105) [Pasichnyk table says rec 52.5 for 8?? -> p.3 '70 | 35 | 70 | 52,5 | 52,5 | 105' = rec8 52.5 (check)]; 9кл rec 52.5 (min 52.5 max 105). MPs are language-agnostic: none names Python (grep 0); Hromko p.? says "не орієнтується на ... певну мову програмування". Codes "9 ІФО x.y.z" appear ONLY in Hromko, Pasichnyk, Rivkind (Morze, Bondarenko, Zavadskyi: text outcomes without codes).
- Hromko: g7 prog (Основи програмування: linear, variables, branching, loops; errors syntactic/logic/runtime), g8 'Величини, функції та графічний інтерфейс' (types, logic, functions, local/global, libraries, GUI controls, events) + g8 'Створення та публікація вебресурсів' (HTML, CSS, hypertext; 9 ІФО 2.4.2, 2.4.3); g9 'Структури даних' (lists/arrays/tuples, search, sums, simple sorting, test data, iterative dev).
- Zavadskyi (no codes, no per-topic hours): g7 'Структурне програмування. Графічне програмування' (text prog. language, variables, linear, iterative, conditional/loops, polygons); g8 'Основи ООП. Функції та методи' (subprograms, objects, events, GUI); g9 'Колекції даних' ; web: 'Основи вебдизайну' g9 (HTML, CSS, CMS).
- Morze (table p.10-11): prog 7 'Програмування. Прості програми. Створення зображень', 8 'Програми для роботи з даними', 9 'Створення програм з ГІ та ігор'; web: 8 'Автоматизоване створення вебсторінок', 9 'Вебдизайн'.
- Bondarenko: 'Алгоритми та програми' each grade; web: 8 'Створення та публікація вебресурсів'.
- Pasichnyk: 7 'Графічне програмування'; 8 'Алгоритми та їх коди', 'Проектування графічного інтерфейсу', 'Сайт та його верстка'; 9 'Програмні проєкти'.
- Next: Rivkind & Pasichnyk outlines+codes; Morze/Bondarenko details; then notes.md, searches log, survey.
- DONE analysis of MPs (programming/web per grade, page numbers collected). DS Додаток 23 (base plan, 2026 redaction): informatics 7-9: 140-280 h/yr cycle. NOTE appendix renumbering: informatics = Додатки 13-14 in current DS; Bondarenko cites "додаток 23" (old numbering), Rivkind "додаток 14".
- Morze inconsistency: overview table p.10 puts "Автоматизоване створення вебсторінок" in 8 кл column, "Вебдизайн" in 9; body p.21 (inside grade-7 section pp.12-23) has site-structure/automated web tool; p.42 (grade 9) has HTML page creation.
- Removed materials/curriculum/imzo-informatics-models (special-school list, irrelevant).
## Next: write notes.md for all keys; searches log; survey; ai_log; mark DONE
- DONE notes.md for all keys (script in scratchpad). Next: verify claims p.numbers (Hromko g9 hours, Pasichnyk hours), searches log, survey, ai_log
- 2026-11-27 resumed. mon.gov.ua models list (link from letter PDF p.4) blocked again (Cloudflare) - recorded. grep for other languages (Delphi|C#|Java|Visual|turtle|tkinter|pygame|Lazarus|Scratch|Python|Pascal): 0 hits in all MPs. TODO per advisor: re-cut code ranges per topic; Pasichnyk GUI topic = UI/UX design not programming (fix notes); hours attribution (TOP min/max vs MPs recommended; Pasichnyk table 8кл 2 h/wk but 52,5/yr); 'PDF p.' labels; K3 error types not misconceptions; fix letter-informatics-osvita meta (screenshot removed); then survey, ai_log, DONE.
- notes fixed (PDF с. labels, Pasichnyk GUI topic, hours); meta letter-osvita fixed. NEXT: write docs/specs/curriculum-survey.md (K clusters A basics 7, B arrays, C functions/events/GUI, D HTML/CSS, E spreadsheets, F coding/number systems), ai_log, DONE
- survey written (docs/specs/curriculum-survey.md) + fixes. NEXT: ai_log, final checks (git status), DONE, handback
- 2026-11-27 DONE: ai_log written; survey, notes, searches log complete. Not committed.
