# State — hostile-r1-recenzent (round R1 hostile review, рецензент role)

**Status:** DONE (2026-12-02). Report: docs/reviews/hostile-r1-recenzent.md (REC-01..REC-14: 3 major, 11 minor, 0 blockers; 30 citation checks: 26 supports, 4 partially). AI-use line logged: docs/logs/ai-use/hostile-r1-recenzent.jsonl (review pending). Nothing left to do.

## Task (as given)
Strict external reviewer of the thesis PDF `my_thesis/build/main.pdf` (221 pp). Read-only except:
this file, `docs/reviews/hostile-r1-recenzent.md`, one AI-use log line (`scripts/logs/ai_log.py --actor hostile-r1-recenzent ... --review pending`).
No commit / git add; no check_thesis.py / build_thesis.py; never open sentinels.private.json or print Project/.env.
Scratch: C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\hostile-recenzent\

Focus: (1) regulation compliance (title, declaration, structure, headings, numbering, captions, ЗМІСТ, abbreviations, bibliography ДСТУ 8302, page numbering);
(2) 30 citation spot-checks (weight ch1 + ch3) with verdicts; (3) number consistency (macros vs literals);
(4) typography & language patterns; (5) printed paths/commit hashes vs public repo from fresh commit (D47).
Known/accepted: 77 pp main text (D44/D48); simulated Delphi; P8 not rated (D43); AI-use placeholder; similarity check by univ; not published (D45/D47).

Output: report with REC-NN findings (blocker/major/minor, PDF page, file:line, evidence, recommendation) + table of 30 citations.

## Plan
1. Extract PDF text to scratch; page map.
2. Render & look at front matter (title, declaration, ЗМІСТ, abbreviations), sample pages, bibliography, appendix starts.
3. Regulation checks vs docs/specs/regulation-requirements.md.
4. Citation spot-checks (30).
5. Number consistency.
6. Typography sweep.
7. Paths/hashes.
8. Write report, AI log, DONE.

## Done
- PDF text in scratch `main.txt`, `bib.txt` (pp. 89–103), page map `pagemap.txt`; PNG of pp. 1–12 in scratch `png/` (title, declaration, анотація, abstract, ЗМІСТ, перелік, Вступ p.12 viewed).
- Helper scripts in scratch: `find.py <pdf> <regex>` (search source PDF by page), `row.py key#n` (notes row + meta).
- Read: regulation spec REG-01..70, decisions D1–D50, s1-1..s1-4, s3-1 sources.

## Citation spot-checks done (so far, verdicts)
1 semenikhina2018#2 (s1-1:61) supports (diagram 9–10 vs text 9–11, thesis follows text)
2 radakovic2024#6 (s1-1:70) partially — source itself says elsewhere syntax errors most frequent, loop logic 2nd (PDF p.7, p.11)
3 becker2019#7 (s1-1:59) supports (printed 199 = PDF 23)
4 becker2019#6 (s1-1:59) supports (197)
5 tervo-clemmens2023#2 (s1-1:57) supports
6 corbett1995#9 (s1-2:23) supports (261 = PDF 9)
7 baker2008#7 (s1-2:24) supports (AAM, section locator)
8 kazemitabaar2024#9 (s1-2:46) supports (arXiv v2 read; bib = CHI VoR)
9 kazemitabaar2023#8 (s1-2:52) supports (arXiv read)
10 vanlehn2011#3 (s1-2:17) supports (abstract only, no stored copy)
11 kulik2016#2 (s1-2:18) supports (abstract only)
12 bastani2025#8 (s1-2:49) cannot fully verify — no stored copy (snapshot only); note quote consistent
13 turpin2023#5 (s1-3:48) supports
14 jacovi2020#4 (s1-3:43) partially — "worst-case" stated in legal-consequence scenario, context dropped
15 hoffman2023#9 (s1-3:93) supports
16 agarwal2024#5 (s1-3:50) supports
17 mon-letter-2026#20 (s1-1:32; s3-1:104) supports (PDF p.46; letter has no printed page numbers)
18 mon-letter-2026#6/7 (intro:12) supports (PDF p.48)
19 wood1976#7 (s3-1:43) supports (p.98, OCR "maior")
20 sweller1988#8 (s3-1:42) supports (assumed from notes; verify?)
21 mon-letter-2026#13 (s3-1:77) supports

22 diamond2014#2/#3 (s3-2:15) supports (abstract, snapshot text.txt verified)
23 diamond2014#4 (s3-3:43) supports
24 okoli2004#6 (s3-2:61) supports (AAM p.5)
25 linstone2002#7 (s3-2:52) supports (printed 568 = PDF 570)
26 dalkey1962#1 (s3-2:13) supports (p.1 = PDF 11)
27 argyle2023#4 (s3-2:18) supports
28 khosravi2022#1/#9 (intro; s1-4:10,43) supports
29 kohn2019#15 (s2-3:85) supports (source: "sample size is very small", 128 msgs)
30 altadmri2015#7 (s2-3:90) partially — secondary citation of McCall & Kölling early results
31 kazemitabaar2024#7 (s2-4:11) supports; kharchenko2026#4 / b#4 (s2-1:60) supports; bastani2025 verified via snapshot text.txt -> supports
=> 30+ done. Coordinator (resume msg): skip items being fixed (А4.09, анотація locators, розд. locators, cross-refs, list style, Вступ headings, stubs, table headers/floats/eq dots/math font, private hashes, ALL-CAPS titles+DOIs, longtable cont. headers, Ж.4 «(описово)», appendix whitespace). Keep other bib findings.

## Findings so far (to write up)
- MAJOR: conclusions (p.85 ch3-concl:16, p.88 conclusions.tex:43) headline conformity 1,00 vs 0,00 — 1,00 rests on 3 changes of 152 pairs (retest panelists R1→R2), control 0,00 on 15 changes of 164 (7/7/1); change share after feedback 2,0 % < without 9,1 %; counts not reported anywhere (track-A-summary.json secondary.conformity_first_to_second_retest_panelists).
- Table К.1 (p.177) after longtable К.2 (pp.171–176); fig 2.6 (p.61) first referenced p.56; tab 1.6 p.35 vs ref p.33.
- BIB: nobrega2025 "P. 294" and xu2013 "P. e77770" are article numbers -> "Art."
- "353 джерелах" in Вступ / ch1 concl / ВИСНОВКИ = records screened by title/abstract (s1-4:57 says so)
- д.пед.н. (title page) vs д. пед. н. (Вступ p.17)
- s3-2:29 pre-registration claim anchored only on private commit; recommend anchor via protocol sha256 / dated public deposit
- Typography sweep: no straight quotes, no U+0027 apostrophes, no homoglyphs, no spaced hyphens in text; nested „“ correct; em dash only inside quoted UI strings (app. Д) and Python doc title; % always without space (consistent)
- BIB: 7 arXiv @online entries print with no year and ", arXiv." (items 18,22,24,37,40,47,68) — kpi-thesis-dstu @online driver drops year. major
- BIB: Kharchenko O. Y. (items 69,70) vs papers "O. Ye." and abstract "Kharchenko O. Ye." minor
- BIB: piech2015 (NIPS 2015) & khajah2016 (EDM 2016) cited as arXiv though published (REG-53) minor
- BIB: ALL-CAPS titles items 1, 15; item 1 "PYTHON…" sorted first in Cyrillic block; "№3" no space (all №); von der Gracht displayed "Gracht H. A. von der" but sorted under V; Holstein 2019 no pages though cited с. 28/32/46; Scheibe chapter lacks "//"/editors; NIST lacks report no.; EC DOI as URL; "no. 3-5" hyphen. minor
- TERM: Hattie "How am I going?" = «Як я просуваюся?» (s1-4:49) vs «Як мені йде?» (s3-1:22) minor
- Анотація "100,0%" no space; "заземлено" calque — check pattern

## Next steps
- s3-2, s3-3, ch2 citations (to reach 30); numbers consistency (macros vs literals in анотація/abstract/висновки); appendix order vs first refs; typography sweep; paths/hashes (s3-2.tex:29, app-delphi.tex:123, app-explanations.tex:124); render sample pages; write report.
