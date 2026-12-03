# appendix-code-expl — state

Status: DONE (2026-12-01)

## Goal
Write three appendices of the thesis:
1. app:code — my_thesis/appendices/app-code.tex (BKT update+trace, selector decision record, one E1 renderer, tutor output validation), listings from my_thesis/generated/code/<module>__<name>.py via scripts/thesis/gen_code_listings.py (TDD, tests scripts/tests/test_gen_code_listings.py). 4–6 pages. AI-code disclosure (app:ai-use), full code in repo (app:artefacts).
2. app:explanations — my_thesis/appendices/app-explanations.tex: E0–E4 both audiences (materials/data/examples/s2-2-explanations/), rule tutor (materials/data/examples/s2-4-rule-tutor.txt), SYSTEM_PROMPT + schema from Project/ai_tutor.py via the extractor. No real LLM responses: say so, no E5 example. ✓/✗ glyph fix.
3. app:publications — abstracts (exact, PyMuPDF) + first pages at 150 dpi into my_thesis/figures/publications/, caption with licence; keep \fullcite list; remove \stub.

Rules: no commits; TeX only via Edit/Write; build in scratchpad th-appcode; check_thesis per appendix id; AI-use log lines.

## Done
- Read brief, style guide, sty (piton: pythoncode env; \sysout), s2-2..s2-4, code modules.
- TDD: scripts/tests/test_gen_code_listings.py written first; RED = ModuleNotFoundError (collection error);
  then scripts/thesis/gen_code_listings.py; 12 passed + sync test failed until generation; after
  `PYTHONUTF8=1 python scripts/thesis/gen_code_listings.py` -> 13 passed (GREEN).
- Generated my_thesis/generated/code/*.py (14 files; LISTINGS in the script).

- Wrote my_thesis/appendices/app-code.tex, app-explanations.tex, app-publications.tex (stub removed).
- LISTINGS: Step dropped (length); 13 listing files. Babel makes " active -> \directlua uses [[...]] strings.
  Floats reset the font -> \kdpuapptextfont repeated inside the table float. piton splittable=2 for page breaks.
- Scratch build exit 0, no Missing character (fatal in this class), no undefined refs, no overfull from my pages
  (only app-errors line 5-9, not mine). Pages: publications 5, explanations 7, code 8 (~7.3 filled).
- check_thesis: app:code 0 fail, app:explanations 0 fail, app:publications 2 FAIL = FP-22 on Scopus/WoS inside
  B's verbatim abstract (false positive, reported).
- Verified: abstracts vs PDF (scratch check_abstracts.py; the one sentence split across p.1/p.2 checked by hand);
  \sysout pieces vs outputs (scratch check_sysout.py; 9 template-composed lines checked by field against JSON and
  templates/teacher_student.html).

- Full suite: 990 passed, 11 skipped, 5 deselected. AI-use log: 2 lines (code, text).

## In progress
- None. DONE (2026-12-01); final report sent to the main session.

## Next steps
1. (done) 2. (done)
3. Write app-code.tex, app-explanations.tex, app-publications.tex.
4. Build in scratch, render, check_thesis, full pytest, ai log.

## Findings
- Resumed after usage-limit reset (checkpoint a1dd201); sync test still green.
- First pages rendered: `python scripts/docs/render_pdf.py <pdf> <dir> --dpi 150 --first 1 --last 1`, then renamed to
  my_thesis/figures/publications/kharchenko2026-p1.png, kharchenko2026b-p1.png (1241 px wide).
- Licences verified from PDFs: A (Educational Dimension) CC BY 4.0, p. 374 (notes row kharchenko2026#26);
  B (Discover Education) CC BY-NC-ND 4.0, © The Author(s) 2025, p. 1 (kharchenko2026b#25). Abstract rows: A#1, B#1.
- A abstract: dehyphenate com-ponent, syn-thesizes, chal-lenges, syn-thesis, man-aging, re-search; (𝑑= 0.58) -> $d = 0.58$.
  B abstract: structured (Introduction/Methods/Results/Conclusions, en-space separators), continues on p. 2.
- FP-22 (sections.yaml) will FAIL on «Scopus and Web of Science» inside B's verbatim abstract (scope app:publications,
  no exemption). Report to main: add exempt or accept.
- Glyphs: Times New Roman and Consolas lack ✓ ✗ ∘ (fontTools check). DejaVu Sans / DejaVu Sans Mono have them.
  Plan: luaotfload.add_fallback + \newfontfamily in my appendix files (guarded), group-switch for text, local
  \PitonOptions font-command for listings (explain_mastery has ✓/✗, update docstring has ∘).
- Listing wrapper \codefile{caption}{label}{files} defined (guarded) in my appendix files (cannot edit sty).
- Examples: examples.txt teacher sections; JSON keys log/chat/teacher/student_now/e0; config hash ecaa2ede.
