# bib-r1 (Task T8, plan docs/plans/2026-12-02-author-revisions.md)

Status: DONE (2026-12-02). pytest scripts -m "not network": 1372 passed, 2 failed during the run
(test_evidence_lines_exist, test_committed_listings_match_project_code: other agents' concurrent edits; both pass on
rerun). Report handed back to main.

## Goal
Item 20 (DOIs for 9 URL-only non-web entries; URLs point to the work), R1-012 (arXiv year/comma), R1-035 (initials O. Ye.),
R1-036 (article numbers), R1-037 (khajah2016, piech2015 -> NeurIPS/EDM published versions; re-verify notes rows),
R1-038 (№ spacing, von der Gracht sort, Holstein pages, Scheibe container, NIST number, «3-5», Python sorttitle).
Owned: materials/sources/*/meta.json, my_thesis/bib/*.bib (make_bib only), scripts/lit/make_bib.py + test, notes of khajah2016/piech2015.
No commits, no .tex edits, no thesis build.

## Done
- Baseline: all 13 bib files == make_bib output (no hand edits).
- Item 20 DOI search (spotcheck_metadata.py ct+t, scratch cand.txt): the 9 = aher2023, dalkey1962, ec2026, hines2024,
  linstone2002, scheibe2002, sclar2024, sharma2024, wachter2018. No acceptable DOI for any: only arXiv DOIs of
  preprints (aher, hines, sclar, sharma), SSRN preprint (wachter), Mgmt Sci 1963 journal version (dalkey; different
  publication), no RAND 10.7249 DOI for RM-727/1 (404s). ec2026: DOI 10.2766/7967834 is real (doi.org RA = "OP",
  EU Publications Office), not in Crossref/OpenAlex -> verify_bib would fail; URL already = doi.org link. Keep.

- R1-037 files stored: piech2015/file.pdf = NeurIPS PDF (sha 49b12f51…; 9 pp. numbered 1–9), neurips/landing.html,
  neurips/bibtex.bib (official: Bassen not Spencer; editors Cortes, Lawrence, Lee, Sugiyama, Garnett; Curran Associates,
  Inc.; vol 28; pages EMPTY -> 505–513 from OpenAlex W650350307 biblio + Semantic Scholar journal.pages);
  khajah2016/file.pdf = EDM paper_144.pdf (sha 80913bec…; printed pp. 94–101), edm/edm2016_frontmatter.pdf (editors
  T. Barnes, M. Chi, M. Feng; contents p. 94), edm/proceedings.html. Old arXiv PDFs -> preprint-arxiv.pdf in both.
  (git mv was used by mistake and immediately unstaged with git reset -- paths; index clean.)
- Quote check vs published: khajah all 9 rows found verbatim (pp. 94 r1-3, 95 r4,5,9, 96 r6, 100 r7,8; sections same).
  piech: r4 wording differs in NeurIPS («The original model formulation assumed…», 2.1 p.2); r2 is in 3.1 «Model»,
  Fig. 2 caption, PDF p.4 (arXiv said 1.1) -> thesis s1-2.tex:34 \cite[розд.~1.1]{piech2015} must change;
  r6 Table 1 Simulated-5: NeurIPS DKT 0.75 (arXiv 0.82), Marginal «?»; thesis does not use these numbers.

- khajah2016, piech2015 meta.json -> inproceedings (editors, pages, publisher, url, arxiv_preprint; files list) and
  notes.md updated (header, pages per row, piech r2/r4/r6 corrected).
- make_bib.py TDD (tests in scripts/tests/test_lit_make_bib.py, 29 pass): arXiv online -> @misc howpublished;
  editors; sortname; sorttitle; place->location; pagetotal; article issue range en dash; digraph initials via biber
  extended name format given-i (the {\relax Ye} trick does NOT work with biber: tested in scratch).
- meta edits: nobrega2025, xu2013 (article_number), holstein2019 (pages 27-52), phillips2021 (NISTIR 8312,
  Gaithersburg MD, 43), vondergracht2012 (sortname Gracht), kobylnyk2022 (sorttitle Пайтон…), scheibe2002 (editors),
  linstone2002 (authors -> editors), dalkey1962 (place Santa Monica, CA).
- All 13 bib files regenerated via make_bib (8 changed).

- Scratch biber render (scratchpad/bibtest, thesis sourcemap + kdpualpha): no biber warnings; arXiv entries print
  «arXiv:ID. YEAR. URL…»; «Kharchenko O. Ye.»; Gracht sorted under G; kobylnyk under П; NIST «NISTIR 8312.
  Gaithersburg, MD : …, 2021. 43 p.»; Scheibe «/ ed. by H. A. Linstone, M. Turoff»; Dalkey «Santa Monica, CA : RAND».
- Main checkpoint 07d4e19 committed the above. verify_bib on 21 keys: verified 21, failed 0
  (report docs/logs/verify_bib-2026-12-02.json). make_bib rerun: bib files unchanged.

## In progress
pytest scripts -m "not network" (running, background). ai_log DONE (2 lines in docs/logs/ai-use/bib-r1.jsonl:
literature + code). Then final report.

## Next steps
1. R1-037 fetch + notes re-verify; meta -> inproceedings (editors, pages, publisher).
2. make_bib TDD: arXiv online -> @misc howpublished=arXiv:ID (R1-012); editors field (Scheibe, linstone?);
   useprefix (von der Gracht); sorttitle (kobylnyk2022 «Python…»); report number/location/pagetotal (NIST);
   digraph initials «Ye.» -> {\relax Ye}. (R1-035); issue «3-5» -> «3--5».
3. meta edits: nobrega2025, xu2013 pages -> article_number; holstein2019 pages 27-52 (verify); phillips2021.
4. Regenerate clusters; verify_bib --key per changed key; pytest -m "not network"; ai_log.

## Findings
- R1-038 #1 «№» spacing: PDF render shows «№ 3» with a visible space (style has \addnbspace); only the text
  layer lacks the char (nbsp glue, same for body text «№~1556-р»). Not a bib issue; class/text-layer matter.
