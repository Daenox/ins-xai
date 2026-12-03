# State — lit-its (claude-sonnet-5-5, effort high) — IN PROGRESS

**Task:** literature agent for clusters its-sm, methods, software (docs/plans/lit-agent-brief.md; docs/specs/literature-plan.md § 5.6-5.8).
FIRST DELIVERABLE: notes for corbett1995, baker2008, pelanek2017 answering A-BKT-1..5 and C-3 (docs/specs/xai-design.md § 4.3); report answers with locators.
No git writes. Targets: its-sm 11 (must 9), methods 2, software 3.

## Done
(none yet; started 2026-11-27)

## Next
1. read xai-design § 4.3 + Project/student_model.py parameters
2. corbett1995 full text (search author copy), baker2008, pelanek2017 -> store, verify, notes
3. remaining its-sm / methods / software keys

## Findings

## Progress log
- 2026-11-27: stored corbett1995 (file.pdf = OCR of scanned VoR from act-r.psy.cmu.edu; printed pp. 253-278, header "4: 253-278, 1995. (c) 1995 Kluwer"; printed page = PDF page + 252), baker2008 (file.pdf = author corrected manuscript BCA2008W from learninganalytics.upenn.edu/ryanbaker; 10 pp, NOT LNCS pagination -> section locators), pelanek2017 (author accepted manuscript fi.muni.cz/~xpelanek/publications/umuai-overview.pdf, 44 pp). Scratch text: scratchpad/dl/*.md
- Corbett findings: 0.95 mastery criterion p.261 (also p.275 "0.95 mastery criterion"); params p(L0),p(T),p(G),p(S) defined p.261 Fig.4; no forgetting p.260; Eq.1 p.261, Eq.2 p.263; NO numeric parameter values found (estimated empirically per rule, held constant across 21 rules in Exp.1 p.264).
- Baker findings: theoretical degeneracy = G>0.5 or S>0.5 (sect. Challenges); bounded approach: G in [0,0.3], S in [0,0.1] "in existing tutors" (sect. Three Prior Approaches) -> project C-3 S<0.2 NOT matching (source says 0.1; default S=0.1 sits at the bound); 95% mastery mention sect 1.1; empirical degeneracy tests N=3, M=10.
- notes done: corbett1995, baker2008 (quotes machine-checked vs text dump with scratchpad/tools/qcheck.py); next pelanek2017 notes, verify_bib

## FIRST DELIVERABLE DONE (2026-11-27): BKT answers (notes in materials/sources/{corbett1995,baker2008,pelanek2017}/notes.md; verify_bib OK x3)
- A-BKT-5 (0.95): Corbett & Anderson 1995 p.261: "That mastery criterion in the tutor is a knowledge probability of 0.95." (also p.276 "0.95 mastery criterion"); Baker 2008 sect.1.1: Cognitive Mastery assigns tasks for skills "less than 95% probability of knowing"; Pelanek 2017 sect.3.2: "common stopping criterion" is "95 % chance that a learner knows the next item". It is the criterion of one tutor (Lisp), "common" per Pelanek -> convention, not a norm.
- A-BKT-1..4 typical values: NOT given in Corbett (params estimated per rule, p.261, p.264), NOT in Pelanek (only definitions + EM fitting + parameter instability p.28), NOT in Baker except bounds G in [0,0.3], S in [0,0.1]. So P(L0)=0.2, P(T)=0.1 have no source; label as author's assumptions.
- A-BKT-3/4 + C-3: Baker sect."Three Prior Approaches": "Generally, in existing tutors, the guess parameter is bounded to be between 0 and 0.3, and the slip parameter ... between 0 and 0.1". G<0.3 matches; S<0.2 does NOT (source 0.1); S=0.1 sits on the bound. 
- C-2 (G+S<1) not in literature; Baker: theoretical degeneracy = G>0.5 or S>0.5 (sect.Challenges, PDF p.3); empirical tests N=3,M=10.
- A-OBS-1 (one opportunity per item): Pelanek has no such statement.
- Year: article prints 1995; Springer says 1994.

## Remaining
its-sm: pelanek2016, khajah2016, piech2015, vanlehn2011, kulik2016, doignon1999 (must); + 2 should of beck2013/aleven2016/crow2018/abdelrahman2023; reserves only if needed. methods: hevner2004, kaser2024. software: pyodide, flask, python-ast.
Search log: materials/searches/2026-11-27-its-sm.md (TO CREATE), -methods.md, -software.md
- 2026-11-28 RESUME: Baker+Pelanek notes were already DONE (coordinator message said 'about to write Baker' - stale). Do NOT git add. Next: store pelanek2016 (elo.pdf AAM), hevner2004 (th-nuernberg VoR pp.75-105; DOI 10.2307/25148625), khajah2016 (EDM paper_144.pdf VoR), piech2015 (NeurIPS pdf VoR); abstracts for paywalled; notes; software; search logs.
- 2026-11-28: stored+verified pelanek2016 (AAM elo.pdf), hevner2004 (VoR pp75-105 th-nuernberg copy), khajah2016 (arXiv 1604.02416), piech2015 (arXiv 1506.05908). Abstract-only (no OA): vanlehn2011, kulik2016, doignon1999, beck2013, crow2018, kaser2024; aleven2016 + abdelrahman2023 have PDFs. verify_bib title-subtitle issue crow2018/kulik2016 (Crossref main title only vs OpenAlex full). Next: write notes for all, search logs, software, make_bib, ai_log.
- notes done 2026-11-28: hevner2004 khajah2016 piech2015 pelanek2016 aleven2016. todo notes: abdelrahman2023, abstract-only (vanlehn2011,kulik2016,doignon1999,beck2013,crow2018,kaser2024), software keys, search logs, make_bib
- 2026-11-28 notes written for ALL 12 its-sm/methods keys (abstract-only: vanlehn2011 kulik2016 doignon1999 beck2013 crow2018 kaser2024; abdelrahman2023=arXiv preprint only). Quote check done. Next: software keys (pyodide, flask, python ast), search logs 3 files, verify all, make_bib x3, G-6 report, ai_log. verify_bib FAIL crow2018/kulik2016 = script limitation (Crossref subtitle separate; OpenAlex container name)
- 2026-11-28: software keys stored+verified (pyodide2024 v0.26.4 docs; flask2026 stable=3.1.3; python2026 docs 3.14.10 ast). sw_notes.py written (scratchpad/tools) -> run it, qcheck. Then search logs x3, make_bib x3, verify all, G-6, ai_log.

## STATUS: DONE (2026-11-28) — G-6 cluster report
Clusters: its-sm, methods, software. Search logs: materials/searches/2026-11-28-{its-sm,methods,software}.md. Bibs: my_thesis/bib/{its-sm (11 entries), methods (2), software (3)}.bib. Scratch tools (not in repo): scratchpad/tools/{qcheck,pg,abstracts,abs_notes,sw_notes}.py.
Counts (18 stored): verified by verify_bib 16 (+2 FAIL = tool limitation, see below); read in full 9 + 3 docs (corbett1995 VoR scan+OCR; baker2008, pelanek2017, pelanek2016 AAM; khajah2016, piech2015, abdelrahman2023 preprints; aleven2016 VoR; hevner2004 VoR; pyodide2024/flask2026/python2026 docs); abstract-only 6 (vanlehn2011, kulik2016, doignon1999, beck2013, crow2018, kaser2024); peer-reviewed 12; 2021–2026: abdelrahman2023, kaser2024 (+ software docs, non-PR); Ukrainian 0; XAI 0.
its-sm targets: 11 target / 9 must: all 9 stored; 4 should stored (aleven2016, abdelrahman2023, beck2013, crow2018). Must abstract-only: vanlehn2011, kulik2016, doignon1999; methods must abstract-only: kaser2024.
Potrібен доступ: vanlehn2011 (10.1080/00461520.2011.611369, ITS effect size with page; must), kulik2016 (10.3102/0034654315581420; must), doignon1999 (book, 10.1007/978-3-642-58625-5; definition page; must), kaser2024 (10.1007/s40593-023-00337-2; purposes of simulated learners with page; must; maybe EPFL Infoscience 304101), beck2013 (10.1007/978-3-642-39112-5_44; exact definition; should), crow2018 (10.1145/3160489.3160492; should), abdelrahman2023 VoR (10.1145/3569576; or switch to arXiv 2201.06953), corbett1995 optional clean PDF of VoR (current = OCR of scan, fine). Fallbacks (reserve, not stored): ma2014, steenbergen-hu2013 for ITS-effect context.
Deviations/issues for main session:
 1. verify_bib FAIL crow2018, kulik2016: Crossref stores title and subtitle separately (compare() checks only the main title vs Crossref, but OpenAlex has the full title); crow2018 also container name mismatch vs OpenAlex. meta.json holds the correct full title (as Crossref title + subtitle). Fix needed in scripts/lit/verify_bib.py (compare title+subtitle) — then re-run; until then make_bib skips them. 
 2. Version policy: khajah2016, piech2015 are arXiv records (non-PR; EDM/NeurIPS versions opened but not stored, no DOI); abdelrahman2023 read only as preprint (VoR paywalled) -> section locators only; baker2008, pelanek2016/2017 read as AAM -> section locators.
 3. corbett1995: article prints 1995 (Springer says 1994); meta year 1995 correct. Read from OCR of scan; quotes checked.
 4. kaser2024 cluster set to methods (was added as its-sm). Crossref publisher field says "Elsevier BV" (dubious; unused).
 5. software keys: pyodide2024 (docs 0.26.4, year = release 2024), flask2026 (stable 3.1.3), python2026 (3.14.10 ast) — type online, non-PR.
 6. python2026 meta.json edited by hand (snapshot page.html/text.txt; pw_fetch screenshot timed out on long page).
BKT answers: see "FIRST DELIVERABLE" above. Extra: pelanek2017 does not give typical parameter values; C-3 S<0.2 not matched by Baker (S<=0.1).
