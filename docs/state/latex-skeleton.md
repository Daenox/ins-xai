# latex-skeleton (Task 2.1 — LaTeX walking skeleton)

Status: DONE (2026-11-27). Not committed (the main session reviews and commits).

## Task
Master plan Task 2.1: my_thesis/main.tex + kdpu-master.sty + front/ forms + stubs + generated/macros.tex + latexmkrc;
scripts/thesis/build_thesis.py, scripts/thesis/gen_stubs.py with tests. Verify build, refs, veraPDF 2b, text layer,
rendered pages. No git writes. Own my_thesis/ (except specs/, bib/seed.bib) and the two scripts + tests.

## Files written
- my_thesis/main.tex — \DocumentMetadata{pdfstandard=a-2b, lang=uk-UA}; extreport 14pt oneside; biblatex kpi-thesis-dstu,
  sorting template `kdpualpha` (presort, name, year, title) + sourcemap (Cyrillic presort=aa; keywords=selfpub for
  kharchenko2026, kharchenko2026b by entrykey); labels «1.»; source counter only inside the main list (toggle); hyperref
  + PDF metadata; inputs of all front/chapter/appendix files (11 appendices in sections.yaml order).
- my_thesis/kdpu-master.sty — options draftmode/finalmode (or \thesisfinal defined before \documentclass); geometry
  L30/R10/T20/B20; fontspec TNR + Consolas (commented fallback TeX Gyre Termes / DejaVu Sans Mono); \setstretch{1.4118}
  (24 pt); indent 1.25 cm; fancyhdr page number top right; headings via kernel templates; tocloft TOC; captions;
  equations (1.1.); piton code environment `pythoncode{caption}{label}`; \stub; appendices with letter counter
  (А Б В Г Д Е Ж З И К Л М Н П Р С Т У Ф Х Ц Ш Щ Ю Я) and ДОДАТКИ separator page; counters \thesisTotalPages (lastpage),
  \thesisMainPages, \thesisFigures, \thesisTables (totalcount), \thesisSources, \thesisAppendices, \thesisChapters (totcount).
  Macros: \structchapter, \structchapternotoc, \kdpuchapter, \chapterconclusions, \kdputableofcontents, \tablecontinued{n},
  \kdpuappendices, \appendixsection, \mainmatterstart, \mainmatterend.
- my_thesis/front/{thesisdata,title,declaration,abstract-uk,abstract-en,abbreviations}.tex; chapters/{intro,conclusions}.tex;
  generated/macros.tex (placeholder); latexmkrc ($pdf_mode=4, out_dir/aux_dir=build).
- gen_stubs output: chapters/ch{1,2,3}/ch{n}.tex wrappers, 13 section stubs, 3 chapter-conclusion stubs, 11 appendix stubs.
  TEST MATERIAL in chapters/ch1/s1-1.tex (marked; remove when 1.1 is written): reference sentence, 70x filler paragraph,
  3 cites, a пункт, figure, 80-row longtable, equation, piton listing. app-publications.tex has a \fullcite list.
- scripts/thesis/gen_stubs.py + scripts/tests/test_gen_stubs.py (11 tests) + fixture scripts/tests/fixtures/thesis/sections_min.yaml.
  Schema used: chapters[] {n,label,file,title}; sections[] with `chapter` -> \section (id *-concl -> \chapterconclusions);
  appendices[] {label,file,title}; front/back skipped; paths must be under my_thesis/, Latin-only. Never overwrites.
  NOTE: chapter wrappers are not regenerated if sections are added later — add the \input by hand.
- scripts/thesis/build_thesis.py + scripts/tests/test_build_thesis.py (12 tests). latexmk -g (always run, so a mode change
  is not skipped); --final via -usepretex=\def\thesisfinal{}; --validate (veraPDF + text layer); --reference TEXT; report
  my_thesis/build/report.json; copy to my_thesis/Харченко_Ім-25_КР_2026.pdf.
- docs/logs/ai-use/latex-skeleton.jsonl — one entry.

## Verification (2026-11-27, final files)
- `python scripts/thesis/build_thesis.py --validate --reference "<і ї є ґ test sentence>" --reference "<listing comment>"`:
  exit 0, 31 pages, 0 undefined refs/cites, 0 lost chars, 0 overfull > 1 pt, 0 biber WARN, veraPDF PDF/A-2b PASS,
  text layer PASS for all three references.
- `--final`: fails as intended on the first \stub (front/abstract-uk.tex:6).
- Lines per full text page: 30 (p. 10), baselineskip 24.0 pt; left text edge 30.0 mm, right edge 200.0 mm; page-number
  baseline 14.4 mm from the top (inside the top margin; Q-09).
- TOC contains the test пункт (1.1.1), «Висновки до розділу N», ВИСНОВКИ, list, ДОДАТКИ and all 11 appendices.
- Вступ counter sentence prints real numbers (3 розділи, 5 джерел, 11 додатків, 31 / 11 сторінок, 1 рис., 1 табл.).
- selfpub: main.bbl has \keyw{selfpub} on kharchenko2026 and kharchenko2026b (the sourcemap needed `append`;
  `appendstrict` silently did nothing because the entries have no keywords field).
- Sorting test (scratchpad, fake bib): biber locale uk-UA; order Абетка… Г Ґ Е Є И І Ї Я, then Latin; 4+ authors sort
  by title — correct, no sortlocale override needed.
- pytest scripts/tests -m "not network": 194 passed, 5 deselected.
- Pages viewed: title (vs page-029.png), declaration (vs page-030.png), ЗМІСТ, РОЗДІЛ 1 start, пункт, figure, continued
  table, listing, chapter conclusions, bibliography, ДОДАТКИ, Додаток А.

## Findings (costly to rediscover)
- Bash heredocs in this environment collapse `\\` to `\`: write TeX/Python with Write/Edit (or a .py file).
- TeX Live 2026 + \DocumentMetadata always loads latex-lab-testphase-latest: titlesec is EMULATED and \titleformat /
  \titlespacing are ignored; \@makecaption is redefined at begindocument with a hard «: ». Fixes: headings via
  \EditInstance/\DeclareInstance (heading/headformat templates) and \DeclareDocumentCommand\chapter/\section/\subsection
  -> \ParseLaTeXeHeading (also stops the first \chapter* from entering the TOC via \secdef); captions:
  \AddToHook{begindocument/end}{\let\@makecaption\caption@makecaption}.
- listings under LuaTeX reorders chars > U+00FF («(і» -> «і(»); literate does not help -> piton.
- microtype protrusion pushed glyphs 0.8 mm into the margins -> disabled.
- Regulation headings: «СПИСОК ВИКОРИСТАНОЇ ЛІТЕРАТУРИ», «ПЕРЕЛІК УМОВНИХ СКОРОЧЕНЬ» (REG-38), used verbatim.

## Deviations / open questions (for the main session)
- File names follow sections.yaml (front/title.tex, abstract-uk/en.tex, chapters/intro.tex, chapters/conclusions.tex),
  not the task text (titlepage.tex, annotation.tex, front/intro.tex).
- Title page: Додаток Б has no signature field, so none is printed (conflicts with the D13 wording). Supervisor as
  «д.пед.н., проф., старший дослідник Семеріков С. О.» (form asks for initials; Q-01). «Факультет фізико-математичний»
  fills the form blank — confirm wording. «Кривий Ріг – 2026» uses an en dash (form shows a hyphen; the regulation cover uses –).
- Declaration: date line is a D13 addition (not in the form); masculine forms chosen.
- Heading spacing «не менше двох рядків» read as two blank lines (48 pt) after structural headings; bold headings (Q-22).
- Main-text page count does not subtract full-page floats (REG-17); figures/tables totals include appendices.
- Math font is Latin Modern (regulation silent); unicode-math not used (icomma compatibility).
- Bibliography numbering «1.» (Додаток Г style) instead of kpi's «1)».
- ЗМІСТ now has the same two-line gap as other structural headings; the declaration heading has a one-line gap (form).
- Layout relies on latex-lab testphase internals (\ParseLaTeXeHeading, heading templates, caption hook) tied to
  \DocumentMetadata: avoid `tlmgr update` before the defence. piton replaces listings (ADR-001's smoke test missed the
  listings reordering) — ADR-001 owner should note it.
- REG not fully implemented: REG-17 (full-page floats not subtracted); REG-59 (appendix order set by hand in main.tex,
  not computed from first reference); REG-62/Q-13 (appendix sections print «А.1.», figures «Рис. А.1.», regulation shows
  «А.2» and «Рис. Д. 1.2.»); REG-41 only approximated with \needspace; REG-35 indent 1.25 cm is an image observation.
- selfpub keyword is set by a sourcemap in main.tex; scripts/lit/make_bib.py should emit keywords=selfpub later.
- Default text-layer references in build_thesis.py: only the declaration sentence (permanent). The і ї є ґ sentence lives
  in the test material; pass it with --reference until a permanent sentence exists.
