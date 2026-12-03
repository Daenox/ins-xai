# State — lit-xai (cluster `xai-core`, literature-plan § 5.10) — DONE 2026-11-28

**BLOCKER for main session (G-1):** verify_bib.py `compare()` checks `container` against OpenAlex; for proceedings OpenAlex returns series/venue names -> false FAIL for jacovi2020, turpin2023, liao2020, lim2009, lim2009a, madsen2024. barredoarrieta2020 fails because OpenAlex splits the compound surname ('Arrieta'); Crossref gives 'Barredo Arrieta' (key stays, § 7.1). Crossref matches every field for all 7. These keys stay verified:false -> make_bib omits them (incl. required jacovi2020, turpin2023). I did NOT alter containers to pass. Fix needed in verify_bib.py (owner main/lit-scripts). Note: run-1 'EXIT 0' was tail's exit code, not verify_bib's.

Agent: lit-xai (claude-opus-5-5, effort high). Started 2026-11-27.
Brief: docs/plans/lit-agent-brief.md. Rules: no git writes; only xai-core keys; open access only.

## Goal
1. FIRST: definition-quality notes for jacovi2020, lipton2018, doshi-velez2017, miller2019, wachter2018.
2. Then the rest of § 5.10 to target 16 (must 15): rudin2019, lipton1990, barredoarrieta2020, turpin2023, liao2020, lim2009, lim2009a, phillips2021, hoffman2023, nauta2023, madsen2024 (+ reserves if needed).
3. End: verify_bib on all keys (report dir docs/logs/verify_bib/xai-core), make_bib --cluster xai-core, G-6 report here, ai_log line.

## Done
- Stored (add_source, cluster xai-core): jacovi2020 lipton2018 lipton1990 barredoarrieta2020 turpin2023 liao2020 lim2009 lim2009a phillips2021 hoffman2023 nauta2023 madsen2024.
- oa_download: VoR PDFs: jacovi2020, phillips2021, hoffman2023, madsen2024. arXiv: lipton2018 (v3 workshop, not cited), barredoarrieta2020 (v2 = accepted, AAM), turpin2023 (v2 camera-ready), liao2020 (v3 = updated 2021 bank, differs from VoR!), nauta2023 (v3 = published version + supplement). Snapshot only: lipton1990, lim2009, lim2009a.
- lipton2018: VoR HTML fetched from queue.acm.org via pw_fetch -> materials/sources/lipton2018/vor-html/ (registered in meta.files). Notes DONE (section locators).
- jacovi2020 notes DONE (VoR, pp. 4198-4202).
- verify_bib run 1 (2026-11-27): OK 8; FAIL 7 = container mismatch vs OpenAlex series names for all inproceedings (jacovi2020, liao2020, lim2009, lim2009a, madsen2024, turpin2023) + barredoarrieta2020 first_author (OpenAlex 'Arrieta' vs Crossref 'Barredo Arrieta'). Crossref matches all fields. Tool false positives -> report to main (I may not edit verify_bib.py).

- FIRST DELIVERABLE DONE (notes): jacovi2020 (VoR pp.), lipton2018 (VoR HTML, section locators), doshi-velez2017 (arXiv v2 = cited version, pp.+sections), miller2019 (arXiv v3, section locators only; VoR bronze OA on ScienceDirect blocked -> access list), wachter2018 (stored via --url + publisher PDF; container/vol/no/pages from PDF title page; verify OK local-files).

- lim2009, lim2009a: author copies of camera-ready (ACM copyright block, no printed page nos.) from https://www.cs.cmu.edu/~byl/publications/{ubi205-lim.pdf,lim_chi09.pdf} via pw_fetch -> materials/sources/<key>/file.pdf (registered). Text extracted to scratch txt/lim2009.md, lim2009a.md. ACM DL landing says 'ACM is now Open Access', but a Playwright download script was DENIED by classifier -> never retry ACM downloads.
- Advisor (2026-11-27) items to do: (a) lipton1990 closed: try PhilPapers/WebSearch; if closed, propose secondary citation via miller2019 § 2.3 (main decides); (b) liao2020: fetch arXiv v1/v2 and take question bank from version matching CHI 2020; (c) PR flags: wachter2018 law review non-PR; lipton2018 ACM Queue magazine -> flag non-PR unless refereeing found; (d) search log now; (e) cross-check wachter2018 vol/no/pages with ORA/OpenAlex; (f) phillips2021 must be final IR 8312 (2021) not 2020 draft; hoffman2023 successor of arXiv 1812.04608 confirmed from paper; (g) fetch reserves agarwal2024, lanham2023 early.

- lim2009, lim2009a notes DONE (section/table locators). FINDING: the spec list 'why, why not, what if, how to' is lim2009a (CHI), not lim2009 (UbiComp: 12 types incl. 'how (under what condition)', 'control'). Reported in notes.

- Search log created: materials/searches/2026-11-27-xai-core.md (blocks 1-3). Append further searches.
- lipton1990 notes DONE: abstract-only (Cambridge 'Extract'); fact-foil NOT confirmed; proposed access request or secondary citation via miller2019 § 2.3.

- liao2020 notes DONE: cited version arXiv v2 (camera-ready, stored arxiv-v2.pdf, registered); v3 = updated 2021 bank, not cited.

- rudin2019 notes DONE (AAM, section locators).

- phillips2021 notes DONE (final NISTIR Sept 2021; printed p = PDF p - 7). xai-design § 11 paraphrase discrepancies recorded in notes (Knowledge limits wording differs; Explanation omits 'processes').

- hoffman2023 notes DONE (VoR). Successor of arXiv 1812.04608 NOT stated in paper (same 4 authors only). Note: it swaps contrastive/counterfactual vs Miller.

- barredoarrieta2020 notes DONE (AAM arXiv v2, section locators).

- turpin2023 notes DONE: NeurIPS proceedings VoR stored neurips-vor.pdf (section locators; Curran pages not in it).

- madsen2024 notes DONE (VoR pp.).

- nauta2023 notes DONE (arXiv v3 = published+supp; section/table locators). VoR blocked -> access list (should).

- Reserves stored+notes DONE: agarwal2024 (arXiv v3; NB claims education LLMs prioritise plausibility - counterpoint flagged), lanham2023 (arXiv v1).

- wachter2018 cross-checked with OpenAlex (vol 31, no 2, p. 841) - consistent.
- verify_bib run 2026-11-28 (all 18 keys, report docs/logs/verify_bib/xai-core/verify_bib-2026-11-28.json): EXIT 1; OK 11; FAIL 7 = same tool false positives as run 1 (see BLOCKER).
- make_bib --cluster xai-core: my_thesis/bib/xai-core.bib, 11 entries (unverified 7 skipped).

- Advisor consulted (2026-11-28). Quote-length fix applied to 22 rows (scratch bin/fixq.py).

## In progress
- advisor items 1-6 DONE (quotes <=30 words verified by script; lim2009 Table 3 confirmed from page render; phillips locators fixed (abstract = p. i, Executive Summary = p. ii); G-6 counts fixed; BLOCKER fix + PR overrides written). ai_log line appended (docs/logs/ai-use/lit-xai.jsonl). DONE; reported to main.
- then reserves agarwal2024/lanham2023; then barredoarrieta2020, phillips2021, hoffman2023, turpin2023, nauta2023, madsen2024

## Next steps
- notes: rudin2019 (AAM arXiv v3 / PMC9122117 -> section locators), barredoarrieta2020 (arXiv v2 'accepted' = AAM -> section locators), turpin2023 (try proceedings.neurips.cc VoR), liao2020 (VoR closed; arXiv v3 has 2021-updated bank -> get v1/v2), phillips2021 (VoR), hoffman2023 (VoR), nauta2023 (arXiv v3 = published+supp; utwente VoR blocked), madsen2024 (VoR), lipton1990/lim2009/lim2009a (closed; search author copies).
- searches log materials/searches/2026-11-27-xai-core.md
- final: verify_bib all, make_bib, G-6, ai_log.

## Потрібен доступ
| key | DOI | why | priority |
|---|---|---|---|
| miller2019 | 10.1016/j.artint.2018.07.007 | VoR is bronze OA on ScienceDirect, but headless fetch blocked; user can download it in a browser into materials/inbox/ so locators can be checked / pages added | must |
| nauta2023 | 10.1145/3583558 | VoR hybrid OA on ACM DL / utwente portal, headless blocked; only for page locators | should |
| lipton1990 | 10.1017/s1358246100005130 | closed (Cambridge Core); needed for fact-foil definition (1.3, 2.2, glossary 'альтернатива'); else secondary via miller2019 | must |

## Findings / decisions
- Direct dl.acm.org PDF fetch: pw_fetch failed; curl with browser UA was DENIED by permission classifier -> do not retry. Use queue.acm.org, proceedings.neurips.cc, author repositories, arXiv.
- Helper (scratch): scratchpad/bin/addfiles.py <key> <note> <relfiles...> registers extra files in meta.json.


## G-6 cluster report (2026-11-28)

**Counts (18 stored):**
| measure | n | keys |
|---|---|---|
| stored | 18 | 16 of § 5.10 (all must/should except reserves guidotti2018, adadi2018, mohseni2021) + reserves agarwal2024, lanham2023 |
| verified (verify_bib OK) | 11 | agarwal2024, doshi-velez2017, hoffman2023, lanham2023, lipton1990, lipton2018, miller2019, nauta2023, phillips2021, rudin2019, wachter2018 |
| verify FAIL (tool false positive; Crossref all OK) | 7 | barredoarrieta2020, jacovi2020, liao2020, lim2009, lim2009a, madsen2024, turpin2023 |
| read in full text | 17 | all except lipton1990 |
| abstract-only | 1 | lipton1990 (Cambridge «Extract» only) |
| version read = VoR | 7 | jacovi2020, lipton2018 (HTML), wachter2018, phillips2021, hoffman2023, madsen2024, turpin2023 (NeurIPS PDF, no Curran pages) |
| preprint that is itself the cited version (arXiv only) | 3 | doshi-velez2017, agarwal2024, lanham2023 |
| AAM / author copy (section locators) | 6 | rudin2019, barredoarrieta2020, liao2020 (arXiv v2), lim2009, lim2009a (author copies), nauta2023 (arXiv v3) |
| preprint of an article with VoR (section locators; decision needed) | 1 | miller2019 (arXiv v3, 15.08.2018) |
| peer-reviewed (§ 1) | 11 | jacovi2020, miller2019*, rudin2019, barredoarrieta2020, turpin2023, liao2020, lim2009, lim2009a, hoffman2023, nauta2023, madsen2024 (*only if the VoR record is kept) |
| non-PR | 7 | doshi-velez2017, agarwal2024, lanham2023 (arXiv); wachter2018 (law review); phillips2021 (NIST report); lipton2018 (ACM Queue magazine, no refereeing stated); lipton1990 (lecture volume of the Royal Institute of Philosophy, treated as edited-volume chapter) |
| 2021–2026 | 7 | phillips2021, hoffman2023, nauta2023, turpin2023, madsen2024, agarwal2024, lanham2023 |
| Ukrainian | 0 | — |
| XAI (§ 1 rule 4) | 18 | all |

Version rows add up: 7 VoR + 3 arXiv-only + 6 AAM/author copy + 1 miller2019 preprint + 1 lipton1990 abstract-only = 18.

**PR classification overrides for the counting script (§ 1, lit_stats.py):** lipton2018 (`type: article`, ACM Queue magazine) and lipton1990 (`type: article`, Royal Institute of Philosophy Supplement = lecture volume) are counted here as **non-PR**; the script will count them as PR unless main adds them to its override list. miller2019 is PR only if the VoR record is kept.

**BLOCKER fix proposal for scripts/lit/verify_bib.py (owner main/lit-scripts):** (a) for `type: inproceedings`, compare `container` against Crossref only and record an OpenAlex venue-name difference as a flag, not a mismatch; (b) accept `first_author` when one normalised family name ends with the other ("barredo arrieta" / "arrieta") — flag it. Until fixed, the required keys **jacovi2020 and turpin2023 cannot be cited** (not in xai-core.bib); same for liao2020, lim2009, lim2009a, madsen2024, barredoarrieta2020. After the fix: re-run verify_bib on these 7 keys and make_bib --cluster xai-core (expected 18 entries).

**Must sources missing / abstract-only / blocked:**
- lipton1990 — abstract-only; fact–foil formulation not confirmed. Options: access request (inbox), or secondary citation via miller2019 § 2.3 and drop lipton1990 from the bib.
- jacovi2020, turpin2023 (required keys for intro/s1-3/s2-2/s2-4), liao2020, lim2009, barredoarrieta2020, madsen2024, lim2009a — notes complete, but not in xai-core.bib until verify_bib.py stops flagging OpenAlex container/compound-surname differences (BLOCKER).

**Findings that affect specs/text (for main session):**
1. lim2009 vs lim2009a: the spec list «why, why not, what if, how to» is from lim2009a (CHI 2009); lim2009 (UbiComp) has 12 types incl. «how (under what condition)», «control». Cite lim2009a for the 4-question list (glossary row «типи запитань» lists both — fine, but adjust wording).
2. phillips2021 vs xai-design § 11: «Knowledge limits» paraphrase differs from the official wording; «Explanation» omits «and/or processes». Exact wording in phillips2021 notes rows 1–4.
3. hoffman2023 does not state that it is the published successor of arXiv 1812.04608 (same 4 authors only) → don't claim it. It also swaps «contrastive»/«counterfactual» vs Miller → don't use it for that distinction.
4. jacovi2020 row 8: «inherent interpretability is a claim until proven otherwise» → 1.3 must back «вірне за побудовою» with F1–F4 tests, not with model class alone.
5. agarwal2024 row 5: argues educational LLM apps prioritise plausibility over faithfulness — a counter-position to cite honestly (difference: content explanations vs explanations of system decisions about the pupil).
6. lim2009a/phillips2021: «why not» explanations were less understandable than «why» (adults, lab) → no claim that E2 «чому не» by itself improves understanding.
7. wachter2018: counterfactuals describe dependence on external facts, not internal logic, and use no causal model.

**Deviations from the plan:** no key changes; no new keys; reserves agarwal2024, lanham2023 stored early; guidotti2018, adadi2018, mohseni2021 not stored (not needed yet). Discovery searches of § 5.10 not run (all candidates already identified) — logged with reason.

**Drops:** none. Rejected versions: lipton2018 arXiv (workshop version), liao2020 arXiv v3 (updated 2021 bank), typeset.io copy of lim2009, Lipton «Making a Difference» (different work).
