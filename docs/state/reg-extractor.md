# reg-extractor state

Status: DONE (2026-11-26)

## Goal
Extract checkable requirements from materials/regulations/kdpu-kr-2026/text.md (38 pp.) into
docs/specs/regulation-requirements.md; cross-check with materials/regulations/kdpu-kr-2026-amendments.txt.

## Done
- Read text.md fully (PDF pp. 1-38; printed page numbers jump 26 -> 29 between PDF p.26 and p.27)
- Read amendments file (62 lines) and PROVENANCE
- Viewed images: page-026, 027, 029 (title form, Додаток Б), 030 (declaration, Додаток В), 038 (biblio examples)

## In progress
- (nothing)

## Next steps
1. Write spec (header, REG rules, discrepancies, ambiguities, layout table)
2. Run ai_log.py; mark DONE

## Findings (key)
- Structure (p.17): титульний аркуш; запевнення; зміст; перелік умовних скорочень (за необх.); вступ; 2-4 розділи; висновки; список використаної літератури; список джерел фактологічного матеріалу (за необх.); додатки (за необх.). No анотація, no завдання in structure.
- Volume (p.22): main text as a rule <= 70 pp for master; no lower bound; chapters 2-4; min sources not specified.
- Layout (pp.22-23): A4, TNR 14, 1.5 spacing, up to 30 lines/page; margins L>=30, R>=10, T>=20, B>=20 mm; page no. top right arabic; title counted not printed. Paragraph indent value / alignment NOT specified.
- Captions: "Рис. 1.2." under figure; "Таблиця 1.2." top-right, bold centred title above; "Продовж. табл. 1.2."; table text 12pt single; formulas "(3.1.)" right.
- Biblio (pp.19-20): alphabetical by first author/title; ДСТУ 8302:2015 OR an international style ("може"); citations [12, с. 387]; examples in Додаток Г (text erroneously says "додатку В").
- E-version (p.15): upload >= 2 weeks before defence; QES of author; PDF/A w/ text layer (as a rule); name Прізвище_Група_КР_Рік.pdf, e.g. Іванов_АП-24_КР_2025.pdf.
- Discrepancy: consolidated sect.5 AI para adds "методичними рекомендаціями випускових кафедр" (absent in amendments file).

## Completion
- Wrote docs/specs/regulation-requirements.md (REG-01..REG-77, discrepancies sect. 3, Q-00..Q-22 sect. 4, layout table sect. 5)
- Logged: docs/logs/ai-use/reg-extractor.jsonl
- Not committed (main session commits).
