# Writer brief: chapters 2 and 3 (shared by every section writer)

Main session, 2026-11-30. Each writer's spawn prompt names the section and adds what is specific to it. This brief holds everything that applies to all writers. Where it conflicts with the style guide, the style guide wins; tell the main session about the conflict.

## 1. Read first
1. `CLAUDE.md`. Its rules bind you, especially: state on disk, no commits, no Claude attribution, no invented facts.
2. `docs/specs/style-guide.md`, in full. Its §0 checklist and §13 hand-over are your procedure.
3. `docs/specs/glossary.md`: terms, the abbreviation policy (§1.1), and the internal identifiers (E0–E5, K1–K7, RQ-…, F1–F4, C1–C11).
4. Your entry in `my_thesis/specs/sections.yaml`, plus the global forbidden phrases in the same file: words, pages, minimum unique citations, required keys, labels, appendix references, reuse flag and content.
5. `docs/specs/thesis-framing.md`, `docs/specs/claims-ledger.md` (your claims) and `docs/specs/traceability.csv`.
6. The specs your section describes: `xai-design.md`, `software-spec.md`, `topic-criteria.md`, `curriculum-survey.md`, `lesson-methodology.md` or `delphi-protocol.md`.
7. The code in `Project/` that your section describes, and its tests.
8. Chapter 1 is written (`my_thesis/chapters/ch1/s1-1.tex` … `s1-4.tex`). Refer back to it with `\ref{sec:1-x}`, `\ref{tab:requirements}` and similar, and do not repeat it. The requirements RQ-01…RQ-13 are in `tab:requirements` (1.4).

## 2. Evidence
- **No support → no sentence.**
  - Every sentence with `\cite` gets a trailing `% src: <key>#<row>` comment pointing to a row of `materials/sources/<key>/notes.md` (style guide §9).
  - Cite only keys that have a verified `meta.json` and a `notes.md`.
  - Do not add new sources and do not edit `notes.md` files. If you need a source or a notes row that does not exist, write `\stub{потрібне джерело: …}` and report it.
- **Describe only what exists:**
  - Describe the software only as implemented and tested (gate G2), with the tense following the feature's status (style guide §8.3).
  - If a spec describes something the code does not do, describe the code, and report the mismatch.
- **Real outputs only:**
  - Examples of explanation texts, decision records, BKT traces and tutor replies must come from running the real code in `Project/` (for example `cd Project && python -c "…"` with `PYTHONUTF8=1`, or a test fixture).
  - Record the command in your state file.
  - Never write an example by hand and present it as system output.
  - LLM replies: `materials/data/llm-samples/` is empty, so show the rule-based fallback tutor or a mocked-schema example, and say so in the caption.
- **Numbers:**
  - A number that has a macro in `my_thesis/generated/macros.tex`, `sim_macros.tex` or the tables there must be typed with the macro.
  - Never retype it as a literal.
  - Ask the main session for a missing macro.
- **Labels:**
  - Synthetic, simulated, illustrative and AI-generated material is labelled as such (style guide §8.1).
  - Simulated-Delphi results are **not** reported in chapter 2 or in 3.1/3.2: the rounds are still running. Where your spec asks for a Delphi rating, write `\stub{результати симульованої експертизи (P…) – після завершення раундів}`.

## 3. Files you may touch
- **Edit only:**
  - your section file;
  - new figure files you create in `my_thesis/figures/tikz/<descriptive-name>.tex`;
  - your state file `docs/state/writer-<id>.md`;
  - your AI-use log line.
- **Do not edit shared files:**
  - `front/abbreviations.tex`, `spell-whitelist.txt`, `bib/*.bib`, `sections.yaml`, `kdpu-master.sty`;
  - `generated/*`, other sections, appendices, `main.tex`.
- List what you need in your report: abbreviations, whitelist words, macros, appendix content, sources.
- **Abbreviations:**
  - Those already in `front/abbreviations.tex` were introduced in chapter 1, so use them unexpanded.
  - Expand only an abbreviation that is new to the thesis, at its first use in your section, and report it.
- **Write TeX only with the Edit or Write tools.** Never write TeX through shell heredocs, `sed` or Python string literals. The Bash tool collapses `\\` to `\`, which broke a table on 2026-11-30.

## 4. Build and check (several writers work in parallel)
- **Never build in `my_thesis/build`.** Concurrent builds corrupt it.
- After each draft:
  1. Copy the thesis to your own scratch directory: `rm -rf <scratch>/th-<id> && cp -r my_thesis <scratch>/th-<id> && rm -rf <scratch>/th-<id>/build`.
  2. Build there: `export PATH="/d/texlive/2026/bin/windows:$PATH"; cd <scratch>/th-<id> && latexmk -lualatex -interaction=nonstopmode -halt-on-error main.tex`.
  3. Require: exit 0, and no undefined references or citations, no overfull boxes and no lost characters from your section (grep `build/main.log`).
  4. Look at your pages: render them with PyMuPDF to PNG at about 60 dpi and read the images. Check the tables, figures and equations.
- Then run `PYTHONUTF8=1 python scripts/thesis/check_thesis.py --mode draft --section <id> --no-verapdf` from the repository root. It skips the build in section mode. Target: 0 fail.
- Allowed warnings:
  - stubs you could not avoid, with the reason reported;
  - unknown words, reported as candidates for the whitelist.
- **Word count:**
  - Prose words must be within the `words` range of your entry. Count with `scripts/thesis` tools if they offer it, otherwise detex and count; tables do not count.
  - The page span must stay within `pages` plus 1.

## 5. State, log, hand-over
- **State file** `docs/state/writer-<id>.md`:
  - create it before you start, with the task, the plan and your reading list;
  - update it after every meaningful step (reading done, outline, each draft, each build or check, decisions);
  - mark it DONE at the end;
  - sessions can be cut off at any moment, so keep it current.
- **AI-use log line** at the end: `PYTHONUTF8=1 python scripts/logs/ai_log.py --actor writer-<id> --model <model id you run as> --effort <effort> --kind text --inputs "<specs, code, notes used>" --outputs "<files>" --review pending`.
- **Do not commit or `git add`.** The main session reviews and commits.
- **Final report** (concise):
  - prose words and page span;
  - unique citations;
  - check result;
  - stubs left and why;
  - commands that produced each system output shown;
  - needed abbreviations, whitelist words, macros or sources;
  - spec–code mismatches found;
  - open questions.
