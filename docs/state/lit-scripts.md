# State — lit-scripts (Task 2.5) — DONE 2026-11-27

**Goal:** scripts/lit/{openalex_search,add_source,oa_download,make_bib,verify_bib}.py built test-first (tests in scripts/tests/test_lit_*.py, fixtures scripts/tests/fixtures/lit/), then end-to-end on 10 seed sources (cluster "seed") -> my_thesis/bib/seed.bib + materials/searches/2026-11-26-seed.md. No git writes. No personal e-mail anywhere. UA "kharchenko-thesis-tools/0.1".

## Done
- Orientation: read CLAUDE.md, pw_fetch.py, conftest, kpi-thesis-dstu.bbx (types: article, book, inproceedings->incollection, report, thesis, online, legal; fields: journaltitle, volume, number(№), issue(Вип.), pages, publisher, location, year, doi, url, urldate, langid).

## In progress
- nothing: DONE

- DONE: add_source.py + test_lit_add_source.py (15 green); tests/lit_helpers.py (fake_http_get from fixtures)

- DONE: openalex_search.py (7 green), make_bib.py (9 green)

- DONE: verify_bib.py + test (24 green). All lit tests so far: 85 green offline (2026-11-27 resume).

- DONE: oa_download.py + test (9 green offline + 1 network test not yet run).

## Next steps
1. oa_download (TDD: pdf magic+ctype, HTML rejected -> snapshot into snapshot/ subdir so meta.json is not overwritten, version recorded, fallback locations, idempotent)
2. e2e seeds (add_source x10 with own PDFs, verify_bib network, oa_download, make_bib seed), searches log materials/searches/2026-11-26-seed.md
3. network tests; full pytest; ai_log line; mark DONE
(fixtures + helpers: scripts/tests/lit_helpers.py, OpenAlex fixture has best_oa version: Rudin acceptedVersion arxiv pdf; Miller sciencedirect pdf (likely HTML) + arxiv 1706.07269 location)

## Findings
- Fixtures recorded (21 files) by scripts/lit/record_fixtures.py. All 10 seed identifiers resolve to the expected works (Crossref/arXiv).
- DONE: scripts/lit/common.py (+scripts/tests/test_lit_common.py, 22 green): http_get, translit_uk, make_key/suggest_key, clean_text.
- Advisor guidance adopted: oa_download must NOT let pw_fetch overwrite meta.json (snapshot to subfolder); verify DOI entries against Crossref AND OpenAlex (Miller 2019 vs 2018 flag); arXiv entries verified against arXiv API (2212.08955 is merged in OpenAlex into LAK'23 ACM 10.1145/3576050.3576147 - report, keep arXiv record); record OA version (Rudin pdf = arXiv preprint); html.unescape before TeX escape; map Crossref issue->biblatex number; langid on every entry; check local PDF page 1 contains title; modules call common.http_get (monkeypatchable).
- Crossref article-number (Discover Education 59) -> meta.article_number; make_bib prints note "Art. N" when no page range.
- e2e: add_source done for all 10 seeds (own PDFs title-confirmed). next: oa_download (8), verify_bib, make_bib, searches log
- oa_download run for 8 non-own seeds. Findings: Miller PDF ligature false negative fixed (NFKC in _norm_alnum, test added); khosravi2022 and corbett1995 have NO OA PDF -> landing-page snapshot only (khosravi snapshot is a cookie banner = not content); rudin PDF = arXiv accepted version. next: verify_bib network, make_bib, searches log
- fixed: forced re-download duplicate how_obtained (test added, inner sep ','). Re-running oa_download --force for 8, then verify, make_bib, rewrite searches log. Pending: wait for lualatex bg compile (optional), full pytest, network tests, ai_log

- FINAL: full suite `-m 'not network'` 169 passed; my 3 network tests pass. 10/10 seeds verified (flags: miller year 2019 vs OpenAlex 2018; arXiv comments conati/swamy). seed.bib 10 entries; compiles with biber+lualatex under kpi-thesis-dstu. AI-use log line appended. Open: khosravi2022/corbett1995 no OA PDF (snapshot only); verification checks first author only; arXiv given names split by last token.
