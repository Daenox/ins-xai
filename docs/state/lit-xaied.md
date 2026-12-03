# lit-xaied — state

**Agent:** lit-xaied (claude-opus-5-5, effort high). Started 2026-11-27.
**Task:** cluster `xaied` (literature-plan § 5.11) + L-GAP gap search. Brief: docs/plans/lit-agent-brief.md.
Order: (1) khosravi2022 re-fetch + OA check + notes on XAI-ED framework; (2) L-GAP search (logged, screening CSV, counts, what gap statement may claim); (3) rest of cluster (bull2016, bull2010, conati2021, barria-pineda2021, ooge2022, abdi2020, holstein2019, swamy2023 [retire swamy2022], zhang2020, conati2018 notes; reserves if needed).
Rules: no git writes; only my files (materials/sources/<xaied keys>/, my_thesis/bib/xaied.bib via make_bib.py, materials/searches/2026-11-27-xaied.md, materials/searches/2026-11-27-gap.md, materials/data/gap/screening.csv, docs/logs/verify_bib/xaied/, this file, docs/logs/ai-use/lit-xaied.jsonl).

## Done
- khosravi2022: gold OA (CC BY-NC-ND); VoR PDF obtained from UTS OPUS (curl; ScienceDirect/Monash/HAL block bots); add_source --force --file; old block-page snapshot deleted; 2nd author fixed to «Buckingham Shum, Simon» from VoR byline; verify_bib OK; notes.md written (19 rows, XAI-ED six aspects p. 19). Full text in scratch only (pdf_text).

- L-GAP protocol written at top of materials/searches/2026-11-27-gap.md (operational definitions, fixed code order E4→E1→E2→E3→E5, top-25 window, recall check).
- L-GAP searches done and logged: S7 Consensus (25), S8 SciSpace (25), S9 Wiley (18 unique), S10 alphaXiv (15); S1–S6 OpenAlex → HTTP 429 (Retry-After ~5 h; daily anon budget) → run in Crossref as logged substitute (raw JSON materials/searches/raw/2026-11-27-crossref-gap-S1..S6.json). 233 rows in materials/data/gap/screening.csv (title/abstract stage).
- 12 records at FT stage: S7-04, S7-06, S7-13, S8-11, S9-12, S9-17, S10-06, S1-08, S1-13, S4-25, S6-02, S6-19.
- Helper scripts (scratchpad, not repo): crossref_search.py, crossref_rows.py, append_rows.py.

## Status: DONE (2026-11-28) — final report sent; open items = access list + human checks (S7-04/S7-06, barria-pineda2021, abdi2020 codes)

## In progress (historical)
- 2026-11-28 resume (coordinator): OpenAlex still 429 at resume; next: FT screening of the 12 records, recall check, PRISMA counts; retry OpenAlex S1–S6 later in the session.

## FT findings so far (2026-11-28, before writing to CSV)
- S7-04 Bartoš 2026 Discover Educ. 10.1007/s44217-026-02172-8: explainable dashboard shows KC progress, evidence, source of each recommendation (i, ii, iv pass); age never reported, 357 «learners», 4 online cohorts, ethics by Evropská akademie vzdělávání (Prague) → exclude E2 «school-age not reported», FLAG human review.
- S7-06 Cohn AAAI 2026 Inquizzitor: 104 grade-6 (11–12), Earth Science SPICE w/ block-code debugging FA; LLM explains scores to pupils → near miss; exclude E3 (science curriculum; computing embedded).
- S7-13 Cohn EDF/Copa: 33 dyads ages 15–16, C2STEM kinematics with block code; CoT traces analysed by researchers, not shown to pupils → exclude E1 (near miss).
- S9-17 Yang 2026 JCAL: SHAP+GPT-4 reports to 83 undergrads (Taiwan) → E2 near miss.
- S9-12 Gomez 2025 Shadowspect (math) → E3. S10-06 SLOW: K1–12 dataset, 7 disciplines w/o CS, offline raters → E3.
- S6-02 SAEF: ASSISTments (math), offline → E3. S4-25: middle-school at-risk prediction, no adaptive system → E4.
- S8-11, S1-08, S1-13, S6-19: no abstract available → E5 (record insufficient, no full text).

## L-GAP status 2026-11-28 (DONE pending advisor/human check)
- OpenAlex S1–S6 ran OK on 2026-11-28 (auto-log materials/searches/2026-11-28-gap.md); screened as O1-01…O6-25.
- screening.csv: 383 rows, 30 DUP → 353 unique screened; 6 FT; 0 included; 7 near misses listed in gap log; recall check: only conati2018, bull2016 retrieved.
- Gap log 2026-11-27-gap.md now has Results + «may / may not claim» section. \nGapSources candidate = 353.
- TODO: add «other sources» rows (conati2021, barria-pineda2021, ooge2022, abdi2020, swamy2023, khosravi2022) after reading them.

## Advisor round 1 applied (2026-11-28)
- S7-04 recoded E2 with locator («higher- and continuing-education settings», §1); S7-06 → borderline B-iv, human decision; S6-19 resolved from OpenAlex abstract (undergrads Lesotho, E2).
- Gap log Results rewritten: 383 → 30 DUP → 353 unique; 139 non-E4 (later 135 after recoding); 344 TA-excluded; 9 sought, 3 E5, 6 FT, 5 excluded, 1 borderline, 0 included. «May/may not claim» + wording that holds either way for S7-06.
- Created materials/searches/2026-11-27-xaied.md (khosravi2022 OA search logged).
- NEXT: cluster sources: conati2021, bull2016, bull2010, barria-pineda2021, ooge2022, abdi2020, holstein2019, swamy2023 (retire swamy2022), zhang2020; conati2018 notes. Add «other sources» rows to gap log after reading each. New keys for near misses only if 1.4 will cite them (report as proposals, do not store).

## Cluster sources progress (2026-11-28; gap Results rewrite is DONE — do not redo)
- Stored (add_source, cluster xaied): conati2021, bull2016, bull2010, barria-pineda2021, ooge2022, abdi2020, holstein2019, swamy2023, zhang2020.
- oa_download: full PDFs: conati2021 (arXiv 1912.04464v4 = «Preprint submitted to the JAI», SUBMITTED), bull2016 (Springer VoR OA), ooge2022 (Lirias AAM, title «…Adolescents' Initial Trust», ACM placeholder template), holstein2019 (JLA VoR), swamy2023 (arXiv 2212.08955v4 = «Accepted as a full paper at LAK 2023» → AAM), zhang2020 (arXiv 2001.02114v1 with FAT* '20 ACM reference block → camera-ready/AAM). Snapshots = cookie banners: bull2010, barria-pineda2021, abdi2020 (closed; abstract-only unless OA found; HAL hal-05792389 for abdi2020 bot-blocked).
- ACM DL VoR swamy2023 403; EPFL Infoscience copy = same arXiv version. ScienceDirect conati2021 VoR blocked.
- verify_bib: OK khosravi2022, conati2018, conati2021, bull2016, bull2010, barria-pineda2021, ooge2022, abdi2020, holstein2019; FAIL swamy2023, zhang2020 = OpenAlex container-name variant (same tool false positive as lit-xai/lit-novice BLOCKER; not altered).
- Decisions: swamy2023 notes from arXiv v4 (AAM) with section locators → retire swamy2022 recommended (cannot be done by me until swamy2023 verified; report). conati2021: submitted preprint only → rows from VoR abstract (OpenAlex) as «лише анотація» + preprint-detail rows flagged; VoR on access list. zhang2020, ooge2022: AAM → section locators.
- Text extracts in scratchpad: <scratch>/{conati2021,bull2016,ooge2022,holstein2019,swamy2023,zhang2020,conati2018}.md (regenerate with scripts/docs/pdf_text.py if lost).
- WebSearch hit 5-h limit at 10:15 (for OA copies of barria-pineda2021, abdi2020, bull2010) — retry later.
- NEXT: write notes for each (start with conati2018, bull2016, holstein2019, ooge2022, swamy2023, zhang2020, conati2021), then abstract-only ones; «other sources» rows in gap log; make_bib; G-6; ai_log.

## Notes written (2026-11-28)
- notes.md DONE for: khosravi2022, conati2018, bull2016, holstein2019, conati2021 (G-2 NOT passed: submitted preprint only), ooge2022 (VoR abstract rows OK; detail rows from anonymised submission), swamy2023 (AAM arXiv v4), zhang2020 (AAM arXiv v1), barria-pineda2021 / bull2010 / abdi2020 (abstract-only; snapshots of barria/bull re-fetched with --wait-selector #Abs1-content, meta.files updated).
- Tool issue found: add_source takes container-title[0] = SERIES (LNCS, Studies in Computational Intelligence) instead of book title for chapters → bib booktitle wrong for barria-pineda2021, bull2010 (Crossref container-title[1] = book). Report to main (don't edit scripts).
- NEXT: quote check script; «other sources» rows in gap log; make_bib; G-6; ai_log; final report.

## Next steps (old list, items 1–4 done)
1. FT screening (abstract/full text) of the 12 FT rows → update screening.csv decisions.
2. Recall check: are conati2021, barria-pineda2021, ooge2022, abdi2020, swamy2023, khosravi2022 retrieved? code them as «other sources».
3. Counts + gap-statement wording into gap log; then cluster sources.
4. Retry `openalex_search.py --cluster gap` for S1–S6; if it works, screen top 25 each and append rows (ids O1-xx…).
5. Extra rule from coordinator: no `git add` / nothing that touches the index.

## Findings / decisions

## Потрібен доступ
| Key | DOI | Why | Priority |
|---|---|---|---|
| conati2021 | 10.1016/j.artint.2021.103503 | required key s1-4; only the submitted arXiv v4 was read → G-2 not passed (§ 2.2); VoR needed for page locators | HIGH |
| barria-pineda2021 | 10.1007/978-3-030-78292-4_6 | required key s1-4; abstract only; course level/age and results unknown | HIGH |
| abdi2020 | 10.1145/3375462.3375520 | required key s1-4; abstract only | HIGH |
| bull2010 | 10.1007/978-3-642-14363-2_15 | definition of OLM (xai-design § 1.2); abstract only; editors/series volume unverified | MEDIUM (bull2016 covers the definition) |
| ooge2022 | 10.1145/3490099.3511140 | only an anonymised submission read; VoR needed for detail rows 5–8 | MEDIUM (abstract rows suffice for 1.4) |
| swamy2023 | 10.1145/3576050.3576147 | AAM read; VoR would allow page locators | LOW |
| zhang2020 | 10.1145/3351095.3372852 | AAM read; VoR would allow page locators | LOW |
Retry first: WebSearch for author copies (tool limit hit 2026-11-28).

## G-6 report (2026-11-28)
- **Counts (11 keys in my_thesis/bib/xaied.bib):** stored 11 / verified 11 (verify_bib exit 0, report docs/logs/verify_bib/xaied/) / read in full 8 (VoR: khosravi2022, bull2016, holstein2019; AAM: swamy2023, zhang2020; only version: conati2018; submitted only: conati2021, ooge2022) / abstract-only 3 (bull2010, barria-pineda2021, abdi2020) / PR 9 (non-PR: conati2018 workshop arXiv, bull2010 chapter) / 2021–2026: 5 (khosravi2022, conati2021, barria-pineda2021, ooge2022, swamy2023) / Ukrainian 0 / XAI-XAIED 11.
- **G-2 status:** passed: khosravi2022, conati2018, bull2016, holstein2019, swamy2023, zhang2020; ooge2022 (abstract rows 1–4 citable; rows 5–8 need VoR); abstract-only flagged (must): barria-pineda2021, abdi2020, bull2010; NOT passed: conati2021 (submitted preprint vs VoR record — main decides: obtain VoR or switch to arXiv record).
- **L-GAP:** materials/searches/2026-11-27-gap.md (protocol, S1–S10, results, may/may-not claim), materials/searches/2026-11-28-gap.md (OpenAlex auto-log), materials/data/gap/screening.csv (383 rows). 353 unique screened; 135 not E4 (after recoding S6-19, S7-01, S7-05, S7-14 to E4); 0 included; 1 borderline (S7-06 Cohn et al. AAAI 2026 — human decision); near misses listed. Recall check: 7 «other sources» coded, none meets all four criteria.
- **Key changes:** swamy2022 retired (meta cluster=retired, removed from xaied.bib) — replaced by swamy2023. No new keys. Near-miss studies have NO keys yet: if 1.4 cites them, proposed keys (first-author convention, not stored/verified): bartos2026 (10.1007/s44217-026-02172-8), yang2026 (10.1002/jcal.70206), cohn2026 (AAAI 2026, arXiv 2508.01503), cohn2026a (Copa, arXiv 2602.01415).
- **Deviations:** S1–S6 first run in Crossref (OpenAlex 429), then in OpenAlex next day — both reported; screening by one AI agent (human check pending).
- **Tool issues for main:** add_source.py stores Crossref container-title[0] (series «Lecture Notes in Computer Science», «Studies in Computational Intelligence») as booktitle for chapters → barria-pineda2021 and bull2010 bib entries have the series, not the book title («Artificial Intelligence in Education», «Advances in Intelligent Tutoring Systems»). Second author of khosravi2022 corrected by hand from the VoR byline (Crossref splits «Buckingham Shum»).
- **Quote check:** scratch script quote_check.py — all quotes found except 7 that span PDF extraction artefacts (soft hyphens, figure captions between lines, ligatures, «&» bullets); those 7 verified by eye in the extracted text.

## Final checks (2026-11-28, after coordinator message on verify_bib fix 24f92d2)
- verify_bib re-run on all 11 xaied keys (--report-dir docs/logs/verify_bib/xaied): verified 11, failed 0, exit 0 (swamy2023/zhang2020/abdi2020 container differences now flags).
- make_bib --cluster xaied (no --include-unverified): 11 entries. The earlier 12 = swamy2022 (verified seed, still cluster xaied at that time); now cluster=retired, so excluded. NB: `make_bib --cluster all` would still include swamy2022 (verified) — main must not use 'all' or must skip retired; counting script must exclude retired keys.
- Advisor round 2: S6-19, S7-01, S7-05, S7-14 recoded to E4 (fixed code order) → non-E4 = 135 (was 139); gap log tables, claim wording («до 25 перших», «потенційно стосуються адаптивних систем») updated; version determinations appended to how_obtained (ooge2022, swamy2023, zhang2020, conati2021).
- DONE.
