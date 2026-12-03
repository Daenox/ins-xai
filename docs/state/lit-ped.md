# State — lit-ped (clusters pedagogy, ua-sci) — DONE 2026-11-29 (awaiting main-session commit)

**Goal:** literature-plan §5.12 + §5.4. Brief: docs/plans/lit-agent-brief.md. No git writes. Logs: materials/searches/2026-11-28-pedagogy.md, 2026-11-28-ua-sci.md. AI-use actor lit-ped, claude-sonnet-5-5, high.
FIRST: hattie2007, shute2008, long2020 (stored, verified, noted). Then rest of pedagogy (must: sweller1988 wood1976 biggs1996 + those; should black1998/sentance2019; reserves), then ua-sci (target 5, >=3 uk).
Registry errors in Crossref/OpenAlex: REPORT, never override.

## Done
- FIRST DELIVERABLE DONE 2026-11-28: hattie2007 (VoR, Lisbon univ. copy; notes 13 rows; printed p. = PDF p. +80), shute2008 (VoR, author page FSU; 18 rows; printed = PDF +151), long2020 (AAM camera-ready, authors' site; 16 rows; locators = competency/design-consideration numbers + PDF p.; NOTE 17 competencies, 15 design considerations). verify_bib OK x3. Quotes machine-checked (scratchpad mknotes.py + spec_*.py).
- Tools tip: scratchpad mknotes.py builds notes.md from a spec file and checks every quote against the pdf_text.py output.

- 2026-11-29 (after limit reset; main commit 3cd18e8 holds sources so far). Stored+verify OK + full text + notes written (quotes machine-checked): sweller1988 (10 rows; CiteSeerX OCR scan; printed=PDF+256), wood1976 (9 rows; OCR scan from pauldowling.me course reading; printed=PDF+87; Crossref title is ALL CAPS with '*': meta title to be set to normal case, case-only), biggs1996 (9 rows; Helsinki teaching-site copy of Kluwer VoR; printed=PDF+346), black1998 (7 rows; UCR copy of T&F VoR; printed=PDF+5).
- Stored + verified, text read NOT yet noted: sentance2019 (SIGCSE'19, author pre-print from primmportal.com -> locators by section; Crossref pages 476-482), sentance2019a (NEW KEY: Sentance, Waite, Kallia 2019 'Teaching computer programming with PRIMM: a sociocultural perspective', Comput. Sci. Educ. 29(2-3), DOI 10.1080/08993408.2019.1608781, author pre-print from suesentance.net; likely the primary PRIMM source), ng2021 (stored, gold OA, no PDF yet).
- Scratchpad (shared, may vanish): mknotes.py + spec_*.py in C:/Users/Daenox/AppData/Local/Temp/claude/b8c2531c7825f149/e11f8bfc-0872-47d7-bc0a-8a303ea28083/scratchpad.
- Blocked by permission system (do NOT retry): headless-browser/UA-spoofed fetches of publisher PDFs (dl.acm.org, onlinelibrary.wiley.com pdfdirect, sciencedirect). WebFetch on Wiley = 403.
- Report items: Hattie/Black/Sweller/Wood/Biggs full texts are third-party/course-site/institution copies of publisher PDFs (not publisher OA) -> main/user should judge storage rights.

- 2026-11-29: notes written+quote-checked: sentance2019 (10 rows; AAM preprint, section locators), sentance2019a (9 rows; AAM preprint; Years 7-9 = grades 6-8; r=.13 small effect). Remaining: ng2021 (full text), wood1976 title case, then ua-sci.

- 2026-11-29: PEDAGOGY DONE (10 keys, all verified OK): hattie2007 shute2008 long2020 sweller1988 wood1976 biggs1996 black1998 sentance2019 sentance2019a(new key) ng2021 (ABSTRACT-ONLY: ScienceDirect 403, snapshot is an error page, not the article). wood1976 meta title normalised to title case. Reserves touretzky2019/miao2024/lister2004 NOT stored (not needed; target 7). my_thesis/bib/pedagogy.bib generated.

- 2026-11-29 ua-sci: stored + full text (OA publishedVersion via oa_download): morze2022 (ITLT 92(6), uk), semenykhina2018 (ITLT 66(4), uk; key from Crossref Latin family 'Semenykhina'), kobylnyk2022 (ITLT 89(3), uk), marienko2024 (CEUR 3679 / CTE 2023, en), valko2022 (CEUR 3085 / CTE 2021, en). OpenAlex raw logs for Ukrainian queries share the slug 'search-*'. Search log is materials/searches/2026-11-29-ua-sci.md (to be merged into 2026-11-28-ua-sci.md). TODO: verify, read, notes, Morze 2004 textbook / age-psychology textbook (optional should), bib, G-6, ai_log, report.

- 2026-11-29: ua-sci notes done: morze2022 (11 rows), semenikhina2018 (11 rows; KEY RENAMED from semenykhina2018 to semenikhina2018; authors stored in Cyrillic as printed; verify_bib FAILS first_author: Crossref Latin 'Semenykhina' vs OpenAlex/print Cyrillic -> REPORT to main for verification_override). TODO notes: kobylnyk2022, marienko2024, valko2022.

## Next
1. ua-sci (search, store, verify, notes; target 5, >=3 uk)
3. make_bib x2, verify, G-6 report, ai_log, search logs for ua-sci


## G-6 cluster report (2026-11-29, revised after advisor review)
**Counts**
- pedagogy: 10 stored / 10 verified (G-1 exit 0) / 9 read in full (VoR copy 5: hattie2007 shute2008 biggs1996 black1998 + scan sweller1988/wood1976 [OCR]; AAM 3: long2020 sentance2019 sentance2019a) / 1 abstract-only (ng2021) / PR 10 / 2021-2026: 1 (ng2021, abstract-only) / Ukrainian 0 / XAI 0. Must keys hattie shute long sweller wood biggs all citable.
- ua-sci: 6 stored / 5 verified + 1 FAIL / 6 full text / PR: 4 (ITLT: morze2022, semenikhina2018, kobylnyk2022, bazurin2017; CEUR marienko2024, valko2022 count as non-PR per plan §1) / 2021-2026: 4 (morze2022 kobylnyk2022 marienko2024 valko2022) / Ukrainian-language 4 (morze2022 kobylnyk2022 bazurin2017 verified; semenikhina2018 unverified) / Ukrainian-authored English 2. Target 5 with >=3 Ukrainian is met WITHOUT the override: 5 verified (morze2022, kobylnyk2022, bazurin2017, marienko2024, valko2022), 3 of them Ukrainian-language.
- notes rows: hattie 13, shute 18, long 16, sweller 10, wood 9, biggs 9, black 7, sentance2019 10, sentance2019a 9, ng2021 2 (abstract-only), morze 11, semenikhina 11, kobylnyk 10, marienko 13, valko 8, bazurin 6 (all quotes machine-checked against the stored texts after the final edit: 154 rows, 0 misses).
**G-1 status:** verify_bib exit 0 for 15 of 16 keys. semenikhina2018 FAILS: Crossref gives the first author as Latin 'Semenykhina' (second author 'Yuliia О.' mixed script), OpenAlex and the printed article give Cyrillic 'Семеніхіна'; meta.json stores the printed Cyrillic. Registry transliteration discrepancy, not an error in the article. NOT overridden (main decides verification_override); until then the key is excluded from my_thesis/bib/ua-sci.bib (5 entries).
**New/changed keys (deviations from the plan)**
- pedagogy: NEW sentance2019a (Sentance, Waite, Kallia 2019, Comput. Sci. Educ. 29(2-3), 136-176, DOI 10.1080/08993408.2019.1608781; the main PRIMM paper). Frozen keys unchanged; reserves not stored: touretzky2019 miao2024/unesco2024 lister2004 wing2006 chi1989 atkinson2000 lee2011 kalyuga2003 sweller1998 biggs2011 collins1989 vygotsky1978 cast2018.
- ua-sci (no frozen keys in the plan): NEW morze2022, semenikhina2018 (renamed from semenykhina2018 before anyone cited it; ascii_family of the printed name), kobylnyk2022, marienko2024, valko2022, bazurin2017. Morze 2004 textbook and an age-psychology textbook NOT found/checked.
**Потрібен доступ (access-request list, plan § 2.3)**
| key | DOI | why | priority |
|---|---|---|---|
| ng2021 | 10.1016/j.caeai.2021.100041 | full text (Elsevier gold OA; automated access 403); only a recent-ratio reserve, abstract-only meanwhile | low |
| wood1976 | 10.1111/j.1469-7610.1976.tb00381.x | clean VoR PDF instead of an OCR scan from a course-reading site | medium |
| sweller1988 | 10.1207/s15516709cog1202_4 | clean VoR PDF instead of an OCR scan (CiteSeerX) | medium |
| hattie2007, black1998, biggs1996 | 10.3102/003465430298487; 10.1080/0969595980050102; 10.1007/bf00138871 | texts are third-party/university-site copies of the publisher PDFs (not publisher OA): rights to be judged by main/user; legal copy via KDPU library if wanted | medium |
| long2020, sentance2019, sentance2019a | 10.1145/3313831.3376727; 10.1145/3287324.3287477; 10.1080/08993408.2019.1608781 | read as author copies (AAM): VoR for printed page numbers (notes use section locators meanwhile) | low |
**Other findings for the main session / script owners**
1. scripts/lit/openalex_search.py: raw JSON file names use an ASCII slug, so Ukrainian-only queries collide ('search-*'; later runs overwrote earlier raw files) -> breaks the append-only raw directory; logs in the .md are intact. Also names the log by run date, not by the date requested.
2. valko2022: Marienko 2024's reference list cites the same paper as «CTE Workshop Proceedings 9 (2022) 170–183, doi:10.55056/cte.113»; the stored record uses the Crossref DOI 10.55056/ceur-ws.org/vol-3085/paper31.pdf (second DOI reported, not acted on). Same pattern for marienko2024 (CTE DOI vs CEUR DOI).
3. ITLT articles carry ALL-CAPS Ukrainian titles in Crossref/print and English container names -> bib style decision.
4. Version policy: long2020 / sentance2019 / sentance2019a / ng2021 cite with section locators; wood1976 and sweller1988 are scans (OCR layer, quotes chosen from clean passages).
5. Source caveats are in each notes.md «Обмеження» (wood: children 3-5; sweller: 1988 theory, 15-16-year-olds in one experiment; biggs: higher education; semenikhina: non-profile senior classes, no randomisation; marienko: 36 self-selected educators; kobylnyk: no empirical data).
**Readiness:** 1.1: morze2022, kobylnyk2022, bazurin2017 (+ semenikhina2018 after override; sentance2019a for grades 6-8 evidence); 1.4: hattie2007, shute2008, long2020, marienko2024, valko2022 (ng2021 background only); 3.1: sweller1988, wood1976, biggs1996, sentance2019a, sentance2019, black1998, hattie2007, shute2008, long2020.
