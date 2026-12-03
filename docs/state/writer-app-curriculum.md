# writer-app-curriculum state

Status: DONE (2026-12-01)

## Final result
- Appendix printed pp. 95–106 (12 pp) in scratch build; build exit 0, 0 undefined refs/cites, no over/underfull in my span (scratch copy used git HEAD app-explanations.tex because the in-progress one breaks the build: missing ✗ U+2717 glyph).
- check_thesis --section app:curriculum: exit 0, 0 fail; C10 warn: «Ривкінда» (5×), «Смарттехнології» (1×) -> whitelist request.
- Stage-table cells verified twice (visual + script) against topic-criteria §6.1/§7.
- AI-use log written (docs/logs/ai-use/writer-app-curriculum.jsonl).
- Layout: no floats (all longtable); \clearpage before stage-2 table was replaced by moving summaries; \needspace{17\baselineskip} before stage-2 table, none before stage 1.

## Goal
Write my_thesis/appendices/app-curriculum.tex (label app:curriculum), «Аналіз навчальних програм і оцінювання змістових ліній за критеріями», 5–8 pp:
1. table content lines × grades 7/8/9 × six model programmes with page refs; 2. K1–K7 full 0–3 scales + thresholds;
3. Stage 1 (12 lines, all values, S + 4 variants); 4. Stage 2 (T-a..T-f); 5. short rationale per line/topic (from topic-criteria.md).
K5 PROV values marked with asterisk (as in 2.1). Must agree with tab:criteria / tab:topic-scores in s2-1.tex and s1-1.tex.
Rules: only existing verified keys, `% src: key#row` after each \cite sentence; build in scratch copy; check_thesis --section app:curriculum; no commit; AI-use log at end.

## Done
- Read sections.yaml entry, curriculum-survey.md, topic-criteria.md, s1-1.tex, s2-1.tex, notes of all cited keys.
- Wrote my_thesis/appendices/app-curriculum.tex (tables tab:curr-lines, tab:curr-scales, tab:curr-stage1, tab:curr-stage1-why, tab:curr-stage2, tab:curr-stage2-why; all longtable).
- Build in scratch copy <scratchpad>/th-appcurr: exit 0, 0 undefined, no over/underfull in my span. NOTE: app-explanations.tex (another agent, in progress) breaks the build (✗ U+2717 missing in font) -> in scratch copy replaced by git HEAD version.
- Layout fixes: programme names moved into first cell (header rows separated from their block); stage tables as longtable (floats were reordered B.4 before B.3); \needspace before stage 1, \clearpage before stage 2 (needspace there produced a stray «Продовж. табл.» head).

## Next steps
- None (report delivered). Open items for the main session: see Findings.

## Progress log
- Verified sums/variants/knock-outs of topic-criteria §6.1/§7 by script: all consistent; s2-1 tab:topic-scores equals them.
- Keys (all in my_thesis/bib/*.bib, meta verified): ryvkind2023 zavadskyi2023 morze2023 bondarenko2023 hromko2023 pasichnyk2023 kmu898-2020 mon-letter-2026 (norm-ua.bib); qian2017 sorva2013 duboulay1986 radakovic2024 kohn2019 swidan2018 grover2017 ettles2018 (age-novice.bib); kharchenko2026 kharchenko2026b (self.bib).
- Checked overview tables against stored PDFs (materials/curriculum/mp-*/text.md, renders): Ryvkind topics 7 кл. PDF pp. 6–12, 8 кл. 13–21, 9 кл. 22–29; Hromko pp. 6–7 has FIVE lines (survey §4.5 merged «Цифрові пристрої і апаратне забезпечення» into line 1); Pasichnyk p.3 full line names.

## Findings (for the report)
- tab:topic-scores (s2-1) numbers match topic-criteria §6.1/§7 exactly; knock-out lists consistent (L8: K1,K2,K4,K6).
- Mismatch: survey §4.5 shows Hromko with 4 lines; the programme p. 6–7 has 5 (separate «Цифрові пристрої і апаратне забезпечення»). Survey §4.6 shortens Pasichnyk line names.
- Mismatch: topic-criteria §6.3 «margin of at least 5 points under S» holds only among lines passing knock-outs (L9 = 15 is 3 below L5).
- Mismatch: T-c placement in topic-criteria lists 5 programmes (no Bondarenko), but K4 = 3 rationale says «present in all six»; survey §5 Bondarenko grade 7 only «Базові алгоритмічні структури».
- Mismatch: topic-criteria L11 K4 says HTML in one grade each; Morze overview table puts web topics in grades 8 and 9 (survey §6 notes the inconsistency). Appendix words it from the table.
- Notes rows missing for page refs used (from survey): ryvkind 6–29 and 18–19, morze 10 and 21, bondarenko 4, hromko 6, pasichnyk 24–27; kmu898-2020 has no row for Додаток 13 «автоматизоване створення запитів» (verified in materials/curriculum/ds898/informatics_app13-14.md).
- Uncited author claim kept: «рекомендації МОН не виокремлюють їх (вебсторінки) як пріоритет» (topic-criteria L11 K4; no notes row).
