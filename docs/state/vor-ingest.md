# vor-ingest (literature agent) — state
Goal: switch kasneci2023, greshake2023, prather2023, liffiton2023, prather2024 to version of record from materials/inbox PDFs; re-check notes locators; make_bib llm-cs (+ verify_bib --report-dir docs/logs/verify_bib/llm-cs); build_thesis; list .tex locator changes (no .tex edits). No git writes.
Status: DONE
Scratch: text dumps + checker in session scratchpad (chk.py: quote->page check; may be gone; rerun via PyMuPDF `python -I -X utf8`).

## Identification (all 5 CONFIRMED from first page: title/authors/DOI/venue)
- kasneci2023: Elsevier LID 103 (2023) 102274, 9 pp (printed pp 1-9), article no 102274, "Commentary"; OA LMU copy was a different layout (13 pp, "position paper"), NOT same pagination.
- greshake2023: AISec'23, doi 10.1145/3605764.3623985, pp 79-90, PDF = "Corrected Version of Record V.1.1 published Jan 10 2024". pdf page n = printed 78+n.
- prather2023: ITiCSE-WGR 2023, 10.1145/3623762.3633499, pp 108-159; printed = pdf+107. VoR section numbering DIFFERS from arXiv (VoR: 2 lit review [2.3.4,2.6.1], 3 survey, 4 curriculum interviews [4.3.1], 5 ethics, 6 integrity, 7 benchmarks, 8 conclusions).
- liffiton2023: Koli Calling'23, 10.1145/3631802.3631830, pp 1-11; printed = pdf page; sections as arXiv; figure numbers differ (usage chart = Fig. 11 not 9).
- prather2024: ICER'24 Vol.1, 10.1145/3632620.3671116, pp 469-486; printed = pdf+468; sections as arXiv.
Crossref (checked) gives: inproceedings, publisher ACM, container + pages as in vor_citation of old meta; kasneci: article, Elsevier BV, vol 103, article_number 102274.

## Notes-row findings (quote found in VoR unless stated; pages = printed VoR pages)
kasneci2023 (sections renumbered in VoR): r1 CHANGED: VoR calls itself "Commentary" not position paper; new quote "This commentary presents the potential benefits and challenges of educational applications of large language models, from student and teacher perspectives." p1; r2 p1; r3 p2 (1.1); r4-6 p5 (4.3); r7 p7 (4.11); r8,r9 p5 (4.2 bias); r10 p6 (4.8); r11 p8 (5.1) (hyphen join check only). Header limitation text "position paper" must change.
greshake2023: r1 quote changed "We show that LLM-Integrated Applications blur the line between data and instructions" p79; r2 "enable adversaries to remotely (i.e., without a direct interface) exploit LLM-integrated applications by strategically injecting prompts into data likely to be retrieved at inference time" p79; r3 "effective mitigations of these emerging threats are lacking" p79; r4 "We tested the attacks on local HTML files to avoid public injections." p88 (Limitations: Setup; Bing Chat/synthetic apps: abstract p79); r5 quote OK p83 (sec 4 Attack Prompts) + not-quantified p88; r6,r7 p88 (sec 5 Mitigations); r8 quote changed "Other potential defenses include processing the retrieved inputs to filter out instructions." p88; r9 "In conclusion, it is unfortunately hard to imagine a foolproof solution" p88; r10 DROP (sentence about users/sub-operation absent in VoR; arXiv-only).
prather2023: r1 p108; r2 p146 (sec 8 item 1); r3 p116 (2.6.1, was 3.6.1); r4 quote changed -> "One paper presents a tool to help students with issues without revealing the full solution [127] and reports positive feedback from both students and instructors." p115 (2.3.4); r5 quote changed -> "approximately 54% of the time on average, noting that this performance is not good enough for using the model directly with students" p114 (2.3.4); r6,r7 p147 (sec 8 item 2); r8 p147 (item 3); r9 quote changed -> "LLMs should be used as nudgers, hint-givers, or help-givers, but not oracles" p130 (4.3.1, was 5.3.1); r10 p147 (item 4); r11 p146 (item 1).
liffiton2023: r1 p1; r2,r3,r4,r5 p4 (3.2); r6 pp4-5 (quote spans page break); r7 p5; r8 p6 (3.3); r9 p3 (3.1); r10,r11 p7 (4); r12 p7 (5); r13 p8 (5.1) figure is Fig. 11 (p9) not 9; r14 p9 Table 1 + 95% p8 (5.2); r15 p9 (3) and p8 (5 students) ; r16 p9 (5.3); r17 p10; r18 p10 (7).
prather2024: r1 p469; r2 p471 (3.2); r3,r4 p469; r5 p483 (5.2); r6 p484 (6); r7 quote changed "socioeconomic" (VoR spelling) p484 (6).

## Next steps
1. Per key: mv PDF to materials/sources/<key>/file.pdf (kasneci: keep OA copy as oa-lmu.pdf? -> keep old file.pdf renamed `oa-lmu-copy.pdf`; prather2023: keep arxiv/ dir, put VoR at file.pdf; others keep old arXiv PDF as arxiv-preprint.pdf), rewrite meta.json (type inproceedings/article, doi, container, pages, publisher ACM/Elsevier, sha256, accessed 2026-11-29, how_obtained «копія, надана автором роботи (VoR)», preprint_arxiv/vor note keeping arXiv id), rewrite notes.md header + rows.
2. python scripts/lit/verify_bib.py --key K ... --report-dir docs/logs/verify_bib/llm-cs
3. python scripts/lit/make_bib.py --cluster llm-cs; python scripts/thesis/build_thesis.py
4. grep my_thesis for \cite uses of the 5 keys with locators; list changes (no .tex edits).
5. ai_log line; mark DONE; final report.

## Done
(nothing written to sources yet)
- [step 1 DONE] PDFs moved out of inbox to materials/sources/<key>/file.pdf; old preprints kept as arxiv-preprint.pdf (prather2023: arxiv/file.pdf); kasneci old OA copy -> oa-lmu-copy.pdf; meta.json rewritten for all 5 (verified:false until verify run). Script was in scratchpad (apply.py). NEXT: verify_bib, then rewrite notes.md (headers+rows), make_bib, build, grep .tex.
- [step 2,3 DONE] verify_bib OK for all 5 (report in docs/logs/verify_bib/llm-cs); notes.md rewritten for all 5 (scratchpad notes_all.py). NEXT: re-run chk on new notes, make_bib, build, grep .tex, ai_log.
- [notes verified vs VoR text DONE]
- [DONE 2026-11-29] make_bib llm-cs regenerated (4 ACM keys now @inproceedings with DOI/pages; kasneci unchanged); build_thesis exit 0 (52 pp). .tex uses of the 5 keys: only my_thesis/chapters/ch1/s1-4.tex:115 `\cite[анотація]{liffiton2023}` -> `\cite[с.~1]{liffiton2023}` (not edited). AI-use log written.
Status: DONE
