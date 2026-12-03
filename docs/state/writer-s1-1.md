# writer-s1-1 — state

Status: DONE (2026-11-29) — reported to main session

## Task
Write section 1.1 «Зміст навчання інформатики учнів 7–9 класів, вікові особливості учнів і типові навчальні труднощі»
(`my_thesis/chapters/ch1/s1-1.tex`, id s1-1). 840–940 words (4 pp, text_share 0.85), >=14 unique cites; required keys kmu898-2020, top1430-2026,
mon-letter-2026, ryvkind2023, zavadskyi2023, morze2023, bondarenko2023, hromko2023, pasichnyk2023, kharchenko2026,
kharchenko2026b, qian2017, sorva2013, duboulay1986. Labels sec:1-1, tab:content-lines, tab:outcomes-xai; ref app:curriculum.
Task 1, claim C9. Self-reuse A/B flagged. Ownership: only s1-1.tex, this file, AI-use log line. No git writes.

## Done
- read style guide, glossary (§1, 5, 9, 11), framing T1 + §3.12 reuse sentence, curriculum-survey §1–6, claims C9, decisions (D18 topics), all notes of norm-ua (needed keys), age-novice, self, ua-sci (kobylnyk2022, semenikhina2018, morze2022).
- all keys present in bib, verified:true.

## Findings (costly to rediscover)
- s1-1.tex currently holds skeleton TEST material (stub + test tables/figure/cites); not referenced elsewhere → remove it all.
- 1.1 is first section of ch1: expand ІНС, XAI, ШІ, МОН, LLM at first use in chapter.
- MISSING notes rows (→ \stub + report): mon-letter-2026 PDF с. 46: 9th-grade trajectory «абстрагування і моделювання → структурування даних → алгоритмічне опрацювання → створення цифрового продукту → тестування, оцінювання та вдосконалення»; «наскрізну змістову лінію, як робота з наборами однотипних об’єктів» (рядки ЕТ, записи БД, елементи списку/масиву); «обґрунтуванню прийнятих рішень»; PDF с. 47 «могли пояснити послідовність дій, перевірити правильність результату». kmu898-2020: no row for 6 ІФО 1.3.1-3 (drop from table). morze2023, hromko2023: no rows on content lines / programming topics per grade; ryvkind2023 only 7 кл. topic; bondarenko2023 only line names.
- A/B caveats: A ages 15–17 vocational; B 10th grade vocational; B syntax count differs from A → cite "5 of 8" only from A; no country/sample-range numbers; transfer to programming = author's assumption sentence (style guide §7).
- kmu898 rows for tab:outcomes-xai: 1.3.1-6 #17, 1.3.2-1 #10, 2.1.2-1 #21, 2.1.2-2 #9, 2.1.2-3 #22, 2.2.2-1 #26, 2.2.2-2 #6.

## Next steps
1. draft s1-1.tex; 2. build + check; 3. word count; 4. cite audit table; 5. AI log; 6. DONE
- 2026-11-29: DRAFTED s1-1.tex (3 titled пункти, tab:content-lines with 2 stub cells (morze, hromko), tab:outcomes-xai 7 rows, 1 stub para for mon-letter p. 46). Fixes applied (grif claim dropped for hromko; inference markers). Build 1 failed: main.bcf busy (another agent building) → retry.
- 2026-11-29: added supported sentences (mon#17, semenikhina2018#2, duboulay#7, radakovic2024, A#6, kmu#3); overfull heading fixed (build 2 OK, 0 overfull). Rebuilding + check.
- 2026-11-29: build with rm -rf build (aux corrupted by concurrent builds) OK, 0 overfull in s1-1 (the 4 pt overfull is in s1-2 heading «E. Kasneci»). FP-16 «опитування учнів» rephrased. Section pp. 10–14 (~4.3 pp with stubs). Prose 861 words (no stubs/tables), tables 257; 21 unique keys. Fixes: semenikhina2018 locator с. 56, 57; pasichnyk 8 кл. cell trimmed to row claim.

## Cite → notes audit (each sentence re-read against its row; locator = row «Сторінка»; «PDF с. N» written as с.~N)
| Sentence | Rows |
|---|---|
| Standard req./Додаток 14 | kmu898-2020#2 (Стандарт, п. 1), #4 (п. 18) |
| field aim | kmu898-2020#3 (п. 18) |
| базові знання | kmu898-2020#12 (дод. 13) |
| Типова програма № 1430 | top1430-2026#1 (с. 1), #4 (с. 2) |
| hours | top1430-2026#5 (с. 12) |
| model programmes type | top1430-2026#7 (с. 35) |
| six programmes | ryvkind2023#1, zavadskyi2023#1, morze2023#1, bondarenko2023#1, hromko2023#1, pasichnyk2023#1 (с. 1) |
| choice per cycle / parallels | mon-letter-2026#4, #5 (с. 3) |
| no language / Python from 7 | hromko2023#3 (с. 34); kobylnyk2022#1 (с. 17), #3 (с. 19) |
| tab:content-lines | ryvkind2023#3 (с. 4), #5 (с. 7); zavadskyi2023#2, #3 (с. 3); bondarenko2023#4 (с. 3); pasichnyk2023#3 (с. 3); morze/hromko = \stub |
| MON status | mon-letter-2026#1 (с. 1) |
| AI as course task; risk | mon-letter-2026#6, #7 (с. 48) |
| two modes | mon-letter-2026#8, #9, #10 (с. 48) |
| 2nd mode result; error messages | mon-letter-2026#10, #11 (с. 48–49) |
| pupil explains used recommendations | mon-letter-2026#17 (с. 49) |
| tab:outcomes-xai (caption) | kmu898-2020#17, #10, #21, #9, #22, #26, #6 (дод. 14); 3rd column = author's interpretation |
| executive functions | tervo-clemmens2023#1, #2 (анотація); xu2013#1, #2 (анотація) |
| wording implications | becker2019#6 (с. 197), #7 (с. 199), #4 (с. 197) |
| interest declines | semenikhina2018#1 (с. 56), #2 (с. 57) |
| notional machine | duboulay1986#1 (с. 57); sorva2013#3 (8:3), #5 (8:4) |
| knowledge types / misconceptions | qian2017#1 (1:4) |
| typical difficulties | qian2017#3 (1:4), #6, #8 (1:5), #9, #10 (1:6), #13 (1:10) |
| box analogy; arrays | duboulay1986#2 (с. 58), #7 (с. 66) |
| populations | qian2017#14 (1:3); duboulay1986#13 (с. 69) |
| school-age | grover2017#1 (с. 267), #3 (с. 271); radakovic2024#1 (с. 47), #2, #3 (с. 50), #6 (с. 54) |
| A/B topic; 2.4.3-7 | kharchenko2026#1 (с. 374); kharchenko2026b#1 (с. 1); kmu898-2020#31 |
| HTML syntax 5/8; errors | kharchenko2026#9, #10 (с. 379) |
| overload | kharchenko2026#13 (с. 379) |
| intervention components; certainty | kharchenko2026#12 (с. 379); kharchenko2026b#17 (с. 11), #22 (с. 12) |
| samples; transfer limit | kharchenko2026#5, #6 (с. 377); kharchenko2026b#6 (с. 1) |
- Final build OK (58 pp). check_thesis --section s1-1 draft: 0 fail; warn C03 ×3 stubs (lines 28, 30, 36), C10 ×9 unknown words. AI-use log line appended. DONE.
## Hand-over (for main)
- Notes rows needed to replace stubs: mon-letter-2026 PDF с. 46 (9th-grade trajectory; «наскрізну змістову лінію, як робота з наборами однотипних об’єктів»; «обґрунтуванню прийнятих рішень»), optionally с. 47 («могли пояснити послідовність дій, перевірити правильність результату»); morze2023 PDF с. 10–11 (лінія «Вирішення проблем»: 7 Програмування. Прості програми; 8 Програми для роботи з даними; 9 Створення програм з графічним інтерфейсом та ігор); hromko2023 PDF с. 6–7 (лінія «Алгоритми та програмування» за класами). Optional: ryvkind2023 8–9 кл. topics, bondarenko2023 per-grade topics, pasichnyk 8 кл. full list; kmu898-2020 row for 6 ІФО 1.3.1-3 (dropped).
- Spell whitelist: кл, ривкінд, семеніхіної, об’єктно, причинно, інструктивно, інформатичної, інформатичній, достовірність.
- Abbreviations used: ІНС, МОН, ШІ, HTML, CSS (expanded? HTML/CSS not expanded — glossary expansion «мова гіпертекстової розмітки; каскадні таблиці стилів» to be added at first use in thesis if 1.1 is first use).
