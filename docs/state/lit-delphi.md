# State — lit-delphi (cluster `delphi`, literature-plan § 5.13) — DONE 2026-11-30

Agent: lit-delphi (claude-opus-5-5, effort high). Started 2026-11-29.
Brief: docs/plans/lit-agent-brief.md (+ adjustments from main: search log materials/searches/2026-11-29-delphi.md; do not read materials/delphi/; no git writes).

## Goal
1. FIRST: page-located notes for vondergracht2012, diamond2014, junger2017, hsu2007, dalkey1963; complete okoli2004 (exists, notes empty); scheibe1975 — is 15 % stability threshold stated, sense, page (or "not read").
2. Then LLM sources: bertolotti2025, barrett2025, argyle2023, aher2023, dillion2023, wang2025, panickssery2024, sharma2024, zheng2023, sclar2024; + linstone1975, kendall1939, cohen1968; reserves if needed.
3. End: verify_bib (report dir docs/logs/verify_bib/delphi), make_bib --cluster delphi, G-6 report, ai_log line.

## Done
- Session 1 (2026-11-29): stored via add_source (cluster delphi): vondergracht2012, diamond2014, junger2017, hsu2007, dalkey1963 (main checkpoint 66d04e4).
- oa_download: junger2017 -> AAM (Lancaster eprints, acceptedVersion) file.pdf. Others: snapshot only (vondergracht2012 = Elsevier error page, diamond2014 = landing with abstract, hsu2007 = PARE landing, dalkey1963 = Cloudflare page).
- hsu2007: VoR PDF obtained from UMass ScholarWorks bitstream (same sha as Wayback pareonline copy), registered as file.pdf (session 2). Scratch helper: scratchpad/bin/regfile.py <key> <src> <name> <how>.

- hsu2007 notes DONE (VoR, pp. 1-5; 13 rows; secondary mention of Scheibe 1975 stability without 15 %).
- junger2017 notes DONE (AAM Lancaster, Box 3 locators; 16 CREDES items; VoR not OA).
- okoli2004 notes DONE (AAM Concordia, section/table locators; 11 rows; W>=0.7 via Schmidt).
- Scratch helper: scratchpad/bin/qlen.py <keys> checks quotes <= 30 words.
- dalkey1963: VoR unreadable (INFORMS Cloudflare; no OA VoR). Notes = abstract-only (Crossref). NEW KEY dalkey1962 = RAND RM-727/1-ABRIDGED (July 1962) stored (--url rand.org, file.pdf = OCR'd scan, printed p = PDF p - 10), notes DONE (10 rows). Main decides which to cite.
- vondergracht2012, diamond2014: no OA copy (OpenAlex closed, S2 closed, WebSearch no PDF). To do: abstract-only notes + access list.
- diamond2014, vondergracht2012 notes DONE (abstract-only; diamond from publisher snapshot, vdG from FAU CRIS snapshot-cris/). Both -> access list.
- SCHEIBE FINDING: Linstone & Turoff digital edition ©2002 (editors' free PDF, Wayback of web.njit.edu/~turoff/pubs/delphibook/delphibook.pdf). Ch. IV.C Scheibe/Skutsch/Schofer pp. 257-281: 15 % stated p. 273 (stability of group vote distribution between rounds: net person-changes/participants < 15 % = stable); base oscillation ~13 % at mode p. 272; section heading p. 271. NEW KEYS linstone2002 (book) + scheibe2002 (incollection, file = chapter extract) stored instead of frozen linstone1975/scheibe1975 (version read = 2002 edition; REG-53 latest edition). Notes DONE for scheibe2002 (12 rows) and linstone2002 (8 rows; intro pp. 3-4, ch. VIII pp. 560-570).
- verify_bib (2026-11-29) okoli2004 hsu2007 junger2017 diamond2014 vondergracht2012 dalkey1963 dalkey1962 linstone2002 scheibe2002: verified 9, failed 0 (flags: hsu2007 DOI not in Crossref (DataCite?); vdG compound name). hsu2007 pages set 1-8 from VoR afterwards -> re-run verify at the end.
- Search log created: materials/searches/2026-11-29-delphi.md (block 1).
- FIRST DELIVERABLE DONE.

- bertolotti2025 stored (arXiv v1, file.pdf), notes DONE (14 rows; no published version found).

- barrett2025 stored (arXiv v1), notes DONE (13 rows; sec. 4 pp. 17-21; no published version).

- Stored (DOI): argyle2023 (VoR PDF Cambridge OA), dillion2023 (closed, snapshot), wang2025 (arXiv v3 'Accepted at NMI' = AAM), kendall1939 (Project Euclid PDF behind hCaptcha -> not read; access list), cohen1968 (closed, snapshot).
- wang2025 notes DONE (AAM, section locators, 9 rows).

- argyle2023 notes DONE (VoR pp. 337-349, 9 rows).

- dillion2023: VoR PDF from Kurt Gray lab site registered; notes DONE (12 rows, pp. 597-599).

- aher2023 stored (--url PMLR, inproceedings, PMLR 202:337-371 from PMLR BibTeX), notes DONE (9 rows).

- zheng2023 stored (DOI 10.52202/075280-2020 Curran, from NeurIPS BibTeX; VoR PDF registered), notes DONE (9 rows, section locators).

- panickssery2024 stored (NeurIPS 2024 VoR, DOI 10.52202/079017-2197), notes DONE (9 rows).

- sharma2024, sclar2024 stored (--url ICLR 2024 proceedings, BibTeX pages 110-144 / 25055-25083, VoR PDFs, landing snapshots).

- Search log block 2 appended. verify_bib 2026-11-30 (all 24 keys, report docs/logs/verify_bib/delphi/): verified 24, failed 0, exit 0. make_bib --cluster delphi -> my_thesis/bib/delphi.bib (24 entries). ai_log line appended (docs/logs/ai-use/lit-delphi.jsonl).

## G-6 cluster report (2026-11-30)
- Counts: stored 24; verified 24; read in full 18 (okoli2004 AAM, hsu2007, junger2017 AAM, dalkey1962, linstone2002 (intro + ch. VIII), scheibe2002, bertolotti2025, barrett2025 (sec. 4 + summary/conclusions), argyle2023, aher2023, dillion2023, wang2025 AAM, zheng2023, panickssery2024, sharma2024, sclar2024, hyndman1996, nobrega2025); abstract-only 5 (diamond2014, vondergracht2012, dalkey1963, cohen1968, schmidt1997); not read 1 (kendall1939). PR 19 / non-PR 5 (dalkey1962 report, linstone2002 book, scheibe2002 chapter, bertolotti2025 + barrett2025 arXiv). 2021-2026: 11. Ukrainian 0. XAI 0.
- Ready for 3.2: dalkey1962, linstone2002, okoli2004, hsu2007, junger2017, scheibe2002, argyle2023, aher2023, dillion2023, zheng2023, panickssery2024, bertolotti2025, barrett2025 (+ hyndman1996 for app:delphi; diamond2014 figures from abstract only, no page).
- Ready for 3.3: junger2017 (CREDES Box 3), dillion2023, panickssery2024 (T3), sharma2024 (T1), wang2025 (T4), sclar2024 (T6), nobrega2025.
- NOT ready: vondergracht2012 (abstract only; IQR/stability measures not confirmed), kendall1939 (not read), cohen1968 (abstract only), dalkey1963 (abstract only; read version = dalkey1962), schmidt1997 (abstract only).
- N3 bases: dalkey1963 verified but abstract-only (use dalkey1962 or obtain VoR); junger2017, bertolotti2025, barrett2025 verified + read.
- SCHEIBE: 15 % stated, scheibe2002 p. 273 (2002 digital ed.): group-level stability of the rating distribution between successive rounds (net person-changes / participants); <15 % = stable; empirical, based on ~13 % base oscillation at the mode (p. 272).

### Потрібен доступ (access list)
1. vondergracht2012 — 10.1016/j.techfore.2012.04.013 — IQR / % agreement / stability measures with pages (3.2, 3.3) — HIGH (must).
2. diamond2014 — 10.1016/j.jclinepi.2013.12.002 — full distribution of consensus definitions with page (3.2, 3.3) — HIGH (must).
3. dalkey1963 — 10.1287/mnsc.9.3.458 — VoR pages for defining features (3.2, Вступ N3) — HIGH (or cite dalkey1962).
4. kendall1939 — 10.1214/aoms/1177732186 — open on Project Euclid but hCaptcha; user can download manually to materials/inbox/ — HIGH (must, W).
5. cohen1968 — 10.1037/h0026256 — κ_w formula (3.2) — MEDIUM.
6. schmidt1997 — 10.1111/j.1540-5915.1997.tb01330.x — W interpretation table (reserve) — LOW.

### Deviations from the plan (new / changed keys)
- dalkey1962 NEW (RAND RM-727/1-ABRIDGED, the readable precursor of dalkey1963).
- linstone1975 -> linstone2002 (2002 digital edition read; REG-53 latest edition); scheibe1975 -> scheibe2002 (chapter in that edition). Book/chapter editors not output by make_bib (no editor field) -> main/lit-scripts.
- sharma2024 and sclar2024 = ICLR 2024 versions (no DOI; stored via --url with ICLR BibTeX data).
- Not stored: lorenz2026, siegel1988, feinstein1990 (reserves; not needed).

### Registry discrepancies (reported, not overridden in registries)
- hsu2007: DOI 10.7275/pdz9-th90 not in Crossref (OpenAlex only); pages 1-8 set from the VoR PDF.
- vondergracht2012: OpenAlex splits 'von der Gracht' (flag).
- kendall1939: Crossref splits 'Babington Smith' into family 'Smith', given 'B. Babington' (meta kept as registry).
- sharma2024: ICLR proceedings BibTeX omits author Newton Cheng and abbreviates names; meta uses the paper's title page (19 authors).
- nobrega2025: Crossref puts article number 294 in 'pages' (bib will show pages = 294; should be Art. 294).
- zheng2023, panickssery2024: OpenAlex container = series name (flag).
- Drops: Scribd / archives.sochara.org copies of Linstone & Turoff (unauthorised uploads).
