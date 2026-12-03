# cite-locators (T4 of docs/plans/2026-12-02-author-revisions.md)

Status: T4 DONE (2026-12-02). T10 (apply) comes later — see «T10 later» below.
Final verification: scripts suite 1372 passed, 2 failed (not T4: test_delphi_thesis_statements TT-9 evidence line
Project/explain.py:817 and test_gen_code_listings guards__invalid_line_refs.py — both from Project/ code edits of
the R1 code lane); test_cite_locators.py 36 passed. AI-use logged: docs/logs/ai-use/cite-locators.jsonl.

## Task
Author items 2, 3: no «анотація» postnotes (→ `\cite{key}`); «розд.» → exact page `с.~N` where a stored PDF allows.
Build TDD `scripts/lit/cite_locators.py` (scan / locate / apply --csv) + `scripts/tests/test_cite_locators.py`.
Run scan+locate on the thesis → `docs/state/cite-locators.csv`; manually check low-confidence rows.
Read-only on `my_thesis/` and notes.md in T4. Never commit. khajah2016, piech2015 SKIP (T8).

## Done
- Inspected corpus. Findings: most stored PDFs are AAM/preprints whose pagination is NOT the VoR's
  (lit-plan §2.2: never attach preprint pages to a VoR record). VoR PDFs without printed bib pages but with
  PDF page count == meta `pages` length (offset method): turpin2023 (neurips-vor.pdf, 14), panickssery2024 (31),
  zheng2023 (29), sclar2024 (29), sharma2024 (35). AAM camera-ready with count match (author decision, status
  `review`): kazemitabaar2023/2024, liao2020 (arxiv-v2.pdf), lim2009, lim2009a, zhang2020. hines2024 CEUR 14 pp
  vs 48–62 (15) → keep. lipton2018: file.pdf not cited (VoR is HTML) → keep. junger2017 AAM → Box stays.
- Tests written: scripts/tests/test_cite_locators.py (fail: module missing — confirmed).

## Design (statuses in CSV)
approved (auto: annotation drop; VoR printed page, score ≥ .95) | check (low: offset etc., I verify manually)
| review (AAM camera-ready offset, needs author; `fallback_postnote` = annotation dropped, section kept)
| keep (no PDF / mismatch / not found) | skip (khajah2016, piech2015). apply rewrites only `approved`.
notes.md «Сторінка» → "с. N (розд. X)" for rows used.

- Implemented scripts/lit/cite_locators.py; 33 tests pass (incl. page-break-with-running-head match,
  «не цитується» PDF exclusion). Look-ahead for src markers removed (same line only).
- scan on thesis: 529 cites with postnote; parts: annotation 39 (25 keys), section 101 (30 keys), box_table 22
  (4 keys), page 303, legal 67, other 1.
- locate → docs/state/cite-locators.csv: 158 rows; approved 36, check 8, keep 91, review 18, skip 5.

- Added: abstract rows' page joins a compound «анотація; розд.» cite; per-row notes pages (`notes_page` =
  "row=page;…"); `locate --previous` carries «[manual]» decisions over; apply keeps CRLF/LF; 36 tests pass.
- 8 `check` rows verified by hand and approved ([manual] reason): turpin2023 #73 74954, #74 74961, #111/#126
  74953; panickssery2024 #140 68772–68773, #143 68780, #153 68772; zheng2023 #144 46598.
- 18 `review` rows checked (quotes exact on the stated pages): kazemitabaar2023/2024, liao2020, lim2009,
  lim2009a, zhang2020 — left `review` for the author (AAM camera-ready = VoR pagination?).
- Dry-run of apply on a scratch copy: 44 cites changed, 8 notes cells; 2nd run 0 changes (idempotent).
- generated/ has no annotation/section postnotes.
- Final CSV: approved 44, review 18, keep 91, skip 5 (158 rows).

## Next (T4 closing)
- Full pytest, ai_log line, mark DONE.
## T10 later
`python scripts/lit/cite_locators.py locate --out docs/state/cite-locators.csv --previous docs/state/cite-locators.csv`
after T8 (khajah2016, piech2015: re-run without --skip for them) and T9; then `apply --csv …` (author decision on
`review` rows first: approve → status approved; reject → copy fallback_postnote into proposed_postnote, approved).

## (old) Next
3. Manually verify the 8 `check` rows (turpin2023 ×4, panickssery2024 ×3, zheng2023) and the 18 `review`
   rows (page text vs claim), set statuses in the CSV, then pytest full, ai_log, DONE.
3. Run on thesis, check low rows, write CSV.
4. pytest, ai_log, mark DONE.

## T10 DONE (main, 2026-12-03)
- `locate --skip ""` (khajah2016, piech2015 included) → 158 rows; decisions set by scratch script t10_csv.py:
  18 D57 rows → approved with `fallback_postnote` (sections kept, «анотація» dropped, notes cells unchanged);
  khajah2016 ×2 approved (published EDM file, printed pages 94–101; quotes checked p. 94, 96; D59 (2));
  piech2015 ×2 approved «с.~505», «с.~508» (author D59 (1); row 31 fixed from «505, 508» to «508»).
- `apply`: 50 cites changed, 14 notes cells; second dry-run 0 changes. No row left in review/check/skip.
- C02 rule (test-first, scripts/thesis/checks/sources.py): «анотація»/abstract postnote = fail; «розд.» postnote
  for a key with a stored PDF = expected unless recorded in this CSV (keep, or approved with a section). Thesis:
  0 annotation postnotes; 71 section locators with PDFs, all recorded.
