# ADR-001 — TeX engine: LuaLaTeX with the real Times New Roman

- Status: accepted (2026-11-27)
- Evidence: `scripts/setup/tex_smoke/` (smoke.tex, smoke.bib, run_smoke.py, gen_lst_cyrillic.py), report `docs/logs/tex-smoke.json`; TeX Live 2026 scheme-full at `D:\texlive\2026`; veraPDF 1.30.4 at `D:\tools\verapdf`.

## Context
The regulation names Times New Roman 14 pt (D6) and wants the e-version as PDF/A with a text layer (D8). The thesis needs Ukrainian text (і ї є ґ ’ «»), ДСТУ 8302:2015 references via biblatex `kpi-thesis-dstu` + biber, and Python listings with Cyrillic comments. The department template (Мінтій) uses pdfLaTeX + tempora.

## Test (one page: reference sentence, two citations, a Cyrillic-commented Python listing, a figure; `\DocumentMetadata{pdfstandard=a-2b, lang=uk-UA}`)

| Check | pdfLaTeX (tempora, T2A, glyphtounicode) | LuaLaTeX (fontspec: Times New Roman, Consolas) |
|---|---|---|
| Compiles (latexmk + biber) | yes, after two fixes (load tempora *before* fontenc, or T2B becomes the current encoding; listings need a literate map of every Cyrillic letter to its T2A command, `lst-cyrillic.tex`) | yes, no workarounds |
| Lost characters / undefined cites | none | none |
| Text-layer round trip of «Пояснюваний штучний інтелект (XAI) — і ї є ґ ’ «лапки» 0,95» | **FAIL**: Ukrainian «і» (U+0456) is extracted as Latin «i» (the T2A glyph is the Latin i), so search and similarity checks see mixed-script words | PASS |
| veraPDF PDF/A-2b | PASS | PASS |
| Fonts | Tempora (TNR clone), embedded | Times New Roman, Consolas, embedded |

Both engines need `hyperref` (kpi-thesis-dstu formats DOIs with `\href`).

## Decision
Use **LuaLaTeX** with `fontspec` (`\setmainfont{Times New Roman}`, `\setmonofont{Consolas}`), `\DocumentMetadata{pdfstandard=a-2b, lang=uk-UA}` first, babel `english,ukrainian`, biblatex `kpi-thesis-dstu` + biber, `hyperref`. Build with `latexmk -lualatex`. The template's look is kept by porting `kdpustyle.sty` to `kdpu-master.sty` without the pdfTeX-only font lines.

## Consequences
- The real font named by the regulation; correct Unicode text layer; PDF/A-2b validated.
- The build depends on Times New Roman and Consolas being installed (standard on Windows). On other systems, fall back to TeX Gyre Termes / DejaVu Sans Mono (fontspec) — recorded in `kdpu-master.sty` as a commented alternative.
- LuaLaTeX is slower than pdfLaTeX; acceptable.
- Checks 1 and 11 of `check_thesis.py` run the same round trip and veraPDF validation on the real thesis.

## Amendment 1 (2026-11-27, from the LaTeX walking skeleton, `docs/state/latex-skeleton.md`)
- **listings scrambles Cyrillic under LuaLaTeX** in some contexts («(і» came out as «і(»); the smoke test did not catch it. Code listings use the **piton** package (LuaLaTeX-only, Unicode-native) instead of listings.
- **`\DocumentMetadata` + titlesec:** with `\DocumentMetadata`, LaTeX 2026 replaces titlesec's mechanism, silently ignores its heading settings and forces «:» after caption labels. Headings and captions are therefore implemented with LaTeX's built-in (still experimental) templates in `kdpu-master.sty`.
- **Consequence:** freeze the TeX Live package state until the defence (no `tlmgr update`); any update must be followed by a full build + `build_thesis.py --validate` + visual check.
