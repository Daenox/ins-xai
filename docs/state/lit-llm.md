# State — lit-llm (cluster `llm-cs`, literature-plan § 5.9) — DONE 2026-11-29 (reported to main)

Agent: lit-llm (claude-sonnet-5-5, effort high). Started 2026-11-28. Resumed 2026-11-29 after the usage limit (main checkpoint commit 3cd18e8).
Brief: docs/plans/lit-agent-brief.md. Rules: no git writes; only llm-cs keys; open access only; registry errors REPORTED, not overridden.
Search log: materials/searches/2026-11-28-llm-cs.md. AI-use log: docs/logs/ai-use/lit-llm.jsonl. Verify reports: docs/logs/verify_bib/llm-cs/. Bib: my_thesis/bib/llm-cs.bib (12 entries).
Scratch (re-creatable): C:/Users/Daenox/AppData/Local/Temp/claude/b8c2531c7825f149/e11f8bfc-0872-47d7-bc0a-8a303ea28083/scratchpad/lit-llm (notes_lib.py verifies every quote is <= 30 words and occurs in the stored source text; n_*.py generate notes.md).

## Next steps (for main / a resumed agent)
- Decide per source whether the submitted/draft group is switched to arXiv `online` records (non-PR) or the VoR is obtained (see "Versions" below).
- Decide on `hines2024`: keep as arXiv `online` or switch to an `inproceedings` record for CEUR-WS Vol-3920 paper 03 (no DOI; pages 48-62 per volume index).
- Decide on oreopoulos2026 container: now empty (see "Registry issues").
- Run G-5 (reference-auditor, 20 % notes re-check) and G-3 build. Nothing else pending in this cluster.

## Done (all with notes.md, quotes machine-checked)
- bastani2025 (15 rows), liffiton2023 (18), kazemitabaar2024 (18), kasneci2023 (11), prather2023 (11), denny2024 (11), greshake2023 (10), kazemitabaar2023 (11), prather2024 (7), owasp2025 (11), oreopoulos2026 (12), hines2024 (11, NEW key).
- Notes headers carry a «Статус § 2.2» line (citable or not).

## Versions (§ 2.2)
| Key | Version read | Evidence | Status |
|---|---|---|---|
| bastani2025 | VoR HTML (pnas.org snapshot/text.txt) | full text, no printed pages | citable, section/table locators |
| denny2024 | arXiv v1 = AAM | «Accepted for publication in CACM… author's version» | citable, section locators |
| kazemitabaar2024 | arXiv v2 | final ACM copyright block, «ACM Reference Format», 20 pp = Crossref | citable (AAM), section locators |
| kazemitabaar2023 | arXiv v2 | same, 23 pp = Crossref | citable (AAM), section locators |
| liffiton2023 | arXiv v1 (submitted, 14 Aug 2023) | no copyright block, before Koli | NOT citable as VoR: read VoR or switch to arXiv `online` |
| prather2024 | arXiv v1 | «Manuscript submitted to ACM», DOI placeholder XXXXXXX | same |
| greshake2023 | arXiv v2 (May 2023) | AISec was Nov 2023 | same |
| kasneci2023 | LMU file «Entwurf» (draft) | mediaTUM record has no full text; ScienceDirect blocks bots | same |
| prather2023 | arXiv v1 | different DOI in header (3587103.3594206) from cited WGR record | same |
| hines2024 | CEUR VoR (and arXiv v1) | record is arXiv `online` | citable as arXiv `online` (non-PR) |
| owasp2025 | repo file of the official OWASP project (commit 93bc8b9, 2025-08-20) | site behind bot challenge | citable (non-PR) |
| oreopoulos2026 | publisher PDF (EdWorkingPaper, VERSION August 2026) | intro/sec. 1-2.1 read | citable (non-PR, working paper) |
Switching to arXiv `online` makes arXiv page locators legitimate (the plan asks for «with page» on liffiton2023 and prather2023) but drops them from the PR count.

## Registry issues (REPORTED, not overridden)
- oreopoulos2026: verify_bib FAILED once on `container`: meta had `EdWorkingPaper`, OpenAlex lists `Brown Digital Repository`. I set `container` to empty (make_bib uses `institution`=publisher for @report and ignores container; phillips2021 does the same) and the check passed; the type/publisher/number came from the publisher RIS. The DOI 10.26300/kner-hv33 is absent from Crossref (verified through OpenAlex only; flag «DOI not found in Crossref»). Main may prefer a `verification_override` instead of the empty container.
- No Crossref/OpenAlex author or title anomalies in the other keys. Only the known OpenAlex proceedings-container flags.
- G-1: `python scripts/lit/verify_bib.py --key <12 keys> --report-dir docs/logs/verify_bib/llm-cs` run WITHOUT a pipe: real exit code 0, «verified 12, failed 0» (2026-11-29; report verify_bib-2026-11-29.json). The earlier 'EXIT' printed after `| tail` was tail's code and is not evidence.

## Потрібен доступ (priority)
- MUST: liffiton2023 (10.1145/3631802.3631830) ACM VoR, Koli Calling 2023, pp. 1-11 — a must source for 2.4 and not citable as VoR until obtained.
- MUST: prather2023 (10.1145/3623762.3633499) ACM VoR, pp. 108-159 — needed for «with page» (1.2, Вступ).
- MUST: kasneci2023 (10.1016/j.lindif.2023.102274) Elsevier VoR (open access, CC BY) — blocked for bots; mediaTUM has a record without a file.
- MUST: greshake2023 (10.1145/3605764.3623985) ACM VoR, AISec 2023, pp. 79-90.
- SHOULD: prather2024 (10.1145/3632620.3671116) ICER VoR (reserve source).
- COULD: kazemitabaar2024 and kazemitabaar2023 (ACM VoR page numbers), denny2024 (CACM VoR, pp. 56-67), bastani2025 PDF/SI Appendix (pagination).

## G-6 cluster report
- **Counts:** stored 12 / verified 12 (owasp2025 local-files; oreopoulos2026 OpenAlex only; hines2024 arXiv API) / read in full text: 12 (no abstract-only source) but only parts of prather2023 (sec. 6-8 unread), greshake2023 (sec. 4 demos, appendix skimmed), prather2024 (sec. 4 skimmed), oreopoulos2026 (sec. 3-6 unread), bastani2025 (SI Appendix unread) / peer-reviewed by venue type: bastani2025 (PNAS), liffiton2023 (Koli), kazemitabaar2024 and 2023 (CHI), prather2024 (ICER), greshake2023 (AISec), kasneci2023 (LID), kasneci/prather/greshake/liffiton only if the VoR route is chosen; review status NOT checked for denny2024 (CACM) and prather2023 (ITiCSE working-group report); non-PR: owasp2025, oreopoulos2026, hines2024 (workshop version CAMLIS 2024 exists) / 2021-2026: 12 / Ukrainian: 0 / XAI: 1 partial (denny2024 sec. 3.5 proposes XAI patterns such as a confidence value; no dedicated XAI source).
- **Plan target 8 (must 7):** the 7 musts are stored and noted (kasneci2023, prather2023, denny2024, kazemitabaar2024, liffiton2023, bastani2025, greshake2023) plus kazemitabaar2023; but liffiton2023, prather2023, kasneci2023, greshake2023 are not citable as VoR (see Versions), so the number of musts that are citable today is 3 (bastani2025, denny2024, kazemitabaar2024) unless main switches records or obtains VoRs.
- **Confirm-while-reading:**
  - kasneci2023: position paper, not empirical — confirmed (notes row 1).
  - prather2023: concerns and recommendations recorded with section locators (rows 2-11).
  - denny2024: guardrails + XAI-confidence suggestion in sec. 3.5; section locators.
  - kazemitabaar2024: design choices (few-shot, pseudo-code, no fixed code), sample (2nd-year C course, ~700 university students), findings incl. 2 % short code leaks and 53 % exact solution in Help Write Code (n = 77, form unclear), no learning outcomes measured.
  - liffiton2023: pipeline of 3 prompts, 2 completions scored, code-removal LLM, avoid set, one-shot queries; evidence = 52-student pilot, self-reports, instructor-author opinion; no learning outcomes, no leak rate.
  - bastani2025: design and exact figures (practice +48 % / +127 %; exam −17 % for GPT Base, −0.054 of 1, SE 0.022; GPT Tutor −0.004 n.s.), MATHEMATICS, Turkish high school grades 9-11, nearly 1000 students, Fall 2023; GPT Tutor prompt contained teacher solutions; SI unread.
  - **greshake2023: NOT CONFIRMED** that it supports «delimiting reduces but does not eliminate injection»: the paper never tests or discusses delimiters. It supports only «data/instructions blur; effective mitigations lacking; no foolproof defence; filtering may be evaded». The claim is supported instead by hines2024 (delimiters about halve the attack success rate but are easily subverted; datamarking much better; random marking tokens suggested — matches the app's fresh random boundary) and owasp2025 item 6 (separate and denote untrusted content to limit its influence; fool-proof prevention unclear).
  - kazemitabaar2023: ages 10-17 (M 12.5), 69 learners, Codex (unguarded), no significant harm at 1-week retention, small sample; relevant age, but a code generator, not a tutor.
  - owasp2025: version label 2025; the page shows no date; the repository file's last commit is 2025-08-20.
  - oreopoulos2026: identifiers confirmed (EdWorkingPaper 26-1551, DOI 10.26300/kner-hv33, Annenberg Institute at Brown, VERSION August 2026); figures from abstract/intro only.
- **New key:** `hines2024` (arXiv 2403.14720; not in § 5.9; added for the delimiting claim). **Changed:** oreopoulos2026 DOI replaced by 10.26300/kner-hv33 (old draft DOI 404), type `report`.
- **Not added (proposals for main):** Yi et al. 2023 BIPIA (arXiv 2312.14197, tests border strings), Nie et al. 2025 «GPT Surprise» (L@S), Sheese et al. 2024 (ACE), Stone 2024 (upper-secondary ChatGPT Python, UKICER), Kapoor 2026 (ACE), Liu et al. 2023 (arXiv 2306.05499), plan reserves bernstein2025, hellas2023, leinonen2023, liu2024, lee2025, lehmann2024, ji2023, holmes2019.
- **Ready for sections** (citable today = AAM/VoR/non-PR with section locators; «blocked» = read only as submitted/draft, see Versions):
  - 1.2: citable bastani2025, denny2024, kazemitabaar2024, kazemitabaar2023, oreopoulos2026; blocked kasneci2023, prather2023, prather2024, liffiton2023.
  - 2.4: citable kazemitabaar2024, bastani2025, denny2024 (sec. 3.5), hines2024, owasp2025; blocked liffiton2023 (must), greshake2023 (supports only «injection is an unsolved problem»).
  - Вступ A1: blocked kasneci2023 and prather2023, citable denny2024. A4: bastani2025.

## Log
- 2026-11-28: first deliverable (bastani2025, liffiton2023, kazemitabaar2024) stored, verified, noted; kasneci2023, denny2024 noted.
- 2026-11-29: prather2023, greshake2023, kazemitabaar2023, prather2024, owasp2025 (official repo md; site blocked), oreopoulos2026, hines2024 stored/noted; search log merged; §2.2 status lines added to notes headers; verify 12/12 exit 0; make_bib 12 entries; ai_log line appended; advisor consulted (fixes applied).

## Follow-up 2026-11-29 (main decisions; no headless-browser fetches, no git)
Plan: (1) liffiton2023, prather2023, prather2024, greshake2023 -> arXiv `online` records of the version read (+ `vor_doi`); (2) hines2024 -> @inproceedings CEUR Vol-3920 paper 03; (3) kasneci2023 notes header; (4) oreopoulos2026 unchanged; (6) verify_bib whole cluster, make_bib, ai_log.
Progress (updated after every step):
- [ ] 1 liffiton2023  [ ] 1 prather2023  [ ] 1 prather2024  [ ] 1 greshake2023  [ ] 2 hines2024  [ ] 3 kasneci2023 header  [ ] 6 verify/make_bib/ai_log
- 1: meta rebuilt as arXiv online (add_source --arxiv --force; files kept; vor_doi/vor_note/arxiv_version added) for liffiton2023 (v1), prather2023 (v1), prather2024 (v1), greshake2023 (v2; API lookup of 'v2' fails, so meta.arxiv is unversioned, url versioned); notes headers rewritten; all locators are sections/tables. verify_bib hit arXiv HTTP 429 -> rerun later (no loops).
- 2: hines2024 meta rebuilt as @inproceedings (CEUR Vol-3920 paper 03, pp. 48-62 per index; files file.pdf (arXiv v1), ceur/camlis24-paper03.pdf, ceur/index-vol3920.html; arxiv_preprint field only, make_bib has no eprint; notes header rewritten; all quotes re-checked against CEUR text). 3: kasneci2023 notes header rewritten (LMU copy, section locators only). 4: oreopoulos2026 untouched. No headless fetches in this follow-up (curl of the CEUR index only).
- 6 (in progress): first two verify_bib attempts hit arXiv API HTTP 429 (shared rate limit); one delayed rerun running in background (output C:/Users/Daenox/AppData/Local/Temp/vb4.txt). Then make_bib + ai_log.
- 6 DONE: verify_bib on all 12 llm-cs keys, no pipe: exit 0, verified 12 / failed 0 (report docs/logs/verify_bib/llm-cs/verify_bib-2026-11-29.json; earlier attempts in this follow-up hit arXiv API 429 and a read timeout — no retry loops). make_bib --cluster llm-cs: exit 0, 12 entries. ai_log line appended.
- Final types: liffiton2023, prather2023, prather2024, greshake2023 = @online (arXiv, version in url + arxiv_version; vor_doi kept; verified via arXiv API). hines2024 = @inproceedings (CEUR Vol-3920 paper 03, pp. 48-62; verified local-files only; arxiv_preprint field not emitted by make_bib). kasneci2023 = journal article record, LMU copy read, section locators only. oreopoulos2026 unchanged (container empty, OpenAlex only).
- FOLLOW-UP DONE. NB: earlier sections of this file (Versions table, G-6, access list) describe the state BEFORE this follow-up; the four preprint keys are no longer «not citable as VoR» — they are citable as arXiv `online` (non-PR), so the PR count drops by 4 (liffiton2023, greshake2023, prather2023, prather2024) and by 0 for hines2024 (non-PR before and after). Access list unchanged (VoR copies would let the records be upgraded).
