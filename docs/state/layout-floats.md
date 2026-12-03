# layout-floats — state

Status: DONE (2026-12-02)

## Goal (D48)
Move whole floats (wording unchanged) from ch2/ch3 into existing appendices to bring main text to ~75–77 pp.
Moves: tab:topic-scores (s2-1 -> app-curriculum), tab:detectors (s2-3 -> app-errors),
tab:evidence-packet + tab:guards (s2-4 -> app-explanations), fig:er-model (s2-5 -> app-code),
tab:panel (s3-2 -> app-delphi К), td9-revisions + fd2-distribution inputs (s3-3 -> app-delphi-results Л).
Add A-37 row in tab:delphi-interpretations; A-01…A-36 -> A-01…A-37 in К.
Do not touch conclusions.tex, abstracts, sections.yaml, main.tex, generated/*, materials/delphi/*. No commit/add.

## Plan
1. Baseline build in scratchpad/th-floats-base, page_map.
2. grep TT markers on the floats.
3. Move each float + lead sentence.
4. A-37 row + ranges.
5. Build in scratchpad/th-floats, page_map, render pages.
6. check_thesis.py draft --no-build --no-verapdf; check_thesis_paths.py.
7. AI-use log line; report.

## Done
- Baseline build OK (exit 0) in scratchpad/th-floats-base; page map saved scratchpad/pagemap-base.txt:
  ch2 42–71 = 30 pp (s2-1 5, s2-2 6, s2-3 5, s2-4 4, s2-5 5, s2-6 3, concl 2); ch3 72–91 = 20 pp (s3-1 6, s3-2 6, s3-3 6, concl 2);
  conclusions 92–94 (3 pp, version copied at start: 11767 bytes, md5 de06c8a4…; working tree has since changed);
  main text 83 pp.
- TT markers: none on any moved float (checked by reading).
- Moved (working tree): tab:topic-scores -> end of app-curriculum §Етап 2 (lead added; header comment updated);
  tab:detectors -> app-errors after 1st paragraph (lead = minimal fix of existing sentence line 5: «стислий огляд правил, на який спирається підрозділ 2.3, подано в табл. tab:detectors»);
  tab:evidence-packet -> app-explanations end of §«Відповіді тьютора на правилах» (lead added);
  tab:guards -> app-explanations §«Системна інструкція…» after listings (lead added).

- Also moved: fig:er-model -> app-code intro (after AI sentence; lead added); tab:panel -> app-delphi §«Учасники симульованої панелі» (lead);
  fd2-distribution -> app-delphi-results §«Результати за раундами» before fd2-items (lead); td9-revisions -> app-delphi-results §«Відкриті відповіді…» after dispositions sentence (lead);
  header comment line 4 of app-delphi-results updated. A-37 row added; A-01…A-36 -> A-37 (comment line 3, text §Тлумачення).
- No main-text sentence changed.

- Build th-floats #1: exit 0, 0 undefined, 0 overfull; main text 83 -> 77 pp (ch2 30 -> 26, ch3 20 -> 18; s2-1 5->4, s2-3 5->4, s2-4 4->2, s2-5 5->4, s3-3 6->5, ch3-concl 2->1, s2-2 6->7 by boundary).
  Conclusions in build #1: 11792 bytes (md5 a86de210…), 3 pp in both builds.
  Pre-existing warning «Text page … contains only floats» (fd2-items) in both builds.
- Render check: main text fine. In Л, fd2-distribution pushed fd2-items 3 pp away -> moved fd2-distribution lead+input to start of §«Результати за раундами»; rebuild #2 running.
- check_thesis (draft, no-build) started in background on working tree before the fd2 reposition (rerun needed for C07).

- check_thesis run 1 (before fd2 reposition): C07 pass, C08 pass, C15 pass; C05 FAIL = generated/macros.tex stale (AiLogEntries 312->313, another actor's log line; not mine, main session regenerates);
  C12 warn uses stale my_thesis/build (81 pp) because --no-build; C03/C14/C16 warns pre-existing. paths exit 0. NB: check writes docs/state/thesis-checks.md (overwritten).
- fd2-distribution placement trials in Л: (#1) before items paragraph: items drift to 206–208; (#2) start of §Л.1: items-b drifts to 208;
  (#3) after fd2-items: Overfull \vbox 38.7pt on p.204 -> rejected; (#4, FINAL) end of Л intro (after line 9): Л.1 on p.198, items Л.2–Л.4 at 206–208, 0 overfull, 221 pp total.
- Final scratch build (#4): exit 0, 0 undefined, 0 overfull, main text 77 pp (pagemap-new4.txt).

- check_thesis run 2 (final working tree): C07/C08/C15 pass; same C05 fail (stale macros, not mine) and pre-existing warns. check_thesis_paths exit 0.
- AI-use log line written: docs/logs/ai-use/layout-floats.jsonl (review pending).

## DONE (2026-12-02). Report sent to main session. Nothing committed.
