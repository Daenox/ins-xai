# State: ai-author-review-guide

Status: DONE (2026-12-01)

## Task
Write `docs/reviews/ai-use-author-review.md`: a guide for the author's approval of the AI-use log,
grouped into 8–12 themes covering every current package exactly once (`packages:` line per theme),
what to check, author-only questions (blocking vs nice-to-confirm, excluding decisions D1–D38),
review order and time estimates. Read-only otherwise; no approve; no git; no *.private.*,
no Delphi responses/transcripts. `delphi-r3-close` is listed as «pending» (agent still working).
Log one AI-use line at the end (actor ai-author-review-guide, kind review).

## Done
- First pass: status 247/244 unapproved, 90 packages with unapproved entries (main/plan fully approved).
- Read the old digest fully, decisions.md D1–D38, state-file grep for open items.
- PDF map (156 pp): title 1, declaration 2, анотація 3–4 (stubs), зміст 5–9, скорочення 10, Вступ 11–16,
  Ch1 17–39 (1.1 17–20, 1.2 21–24, 1.3 25–30, 1.4 31–37, concl 38–39), Ch2 40–67 (2.1 40–43, 2.2 44–50,
  2.3 51–54, 2.4 55–58, 2.5 59–61, 2.6 62–65, concl 65–67), Ch3 68–80 (3.1 68–73, 3.2 74–78, 3.3 79 stub,
  concl 80 stub), Висновки 81 stub, bibliography 82–94, appendices: А pubs 96–100, Б AI-use 101–105,
  В curriculum 106–117, Г errors 118–122, Д explanations 123–129, Е code 130–137, Ж artefacts 138–142,
  З traceability 143–145, И lessons 146–154, К delphi protocol 155 stub, Л delphi results 156 stub.
- Candidate author questions found (to verify still open before writing):
  - publication indexing never verified (self-notes, D11); thesis states none (FP-22) -> nice.
  - mon-ai2025 annex version identity not confirmed (notes header) but cited in intro l.21 p. 8–9 -> blocking.
  - top1430-2026 date 17.08 vs «17 липня» on mirror; MON docs only from mirrors (lit-norm) -> nice.
  - six 2023 model programmes still current after ДС 1000 / Типова 1430? not checked (lit-norm) -> nice/blocking?
  - s3-2.tex l.105 «дозволяє лише читання й запис файлів» vs SubagentHandback seen in transcripts (writer-s3-2).
  - thesisdata: specialty «А4 Середня освіта (Інформатика)», supervisor «д.пед.н., проф., старший дослідник»,
    faculty «фізико-математичний» (latex-skeleton Q-01) -> author confirms.
  - title must match rector's order (D15; order ≤ 07.12) -> fact check, not re-decision.
  - repo URL stub app-artefacts l.9; repo PRIVATE; third-party publisher PDFs committed (hattie2007, black1998,
    sweller1988, wood1976, biggs1996; lit-ped) -> before any public release.
  - «Поясни» name uniqueness (D17 says check before public use) -> nice.
  - S0 run3 responses P03,P04,P08,P11,P12 logged with sha256:None (no file) -> explain in panel theme.
  - stubs still in thesis (abstracts, 3.3, ch3 concl, Висновки, app К/Л, s2-1 l.96, s2-3 l.45, s3-1 l.110,
    s3-2 l.31 A2 date) -> not AI-logged yet; not part of this review.

## Next
- regenerate digest (author_review.py digest), status --json; map all packages to themes; check
  delphi-r3-close / new main kinds; verify a few open items; write guide; coverage script; AI-use line; DONE.

## Progress 2 (after resume)
- Digest regenerated: 261 entries, 258 unapproved, 90 packages (delphi-panel 90, main/analysis 11 now).
  delphi-r3-close: state file only, no log line yet -> «pending» in theme 11.
- Theme plan (12): T1 Вступ+Ch1 (9 pkg/12), T2 Ch2 (8/9), T3 Ch3+appendices (8/10), T4 main/review (1/15),
  T5 literature (13/16), T6 software (14/18), T7 specs (6/7), T8 tooling (5/27 + this guide), T9 Delphi design
  (10/19), T10 Delphi tooling+analysis (8/22), T11 Delphi qualitative (7/13 + pending), T12 panel data (1/90).
- Extra findings: gap screening AI-only (gap.md:4) vs s1-4 p.34 wording; conati2021 from submitted preprint;
  abstract-only cites use [анотація] (ok); bibliography legal entries render «від 2026» without date/number and
  «Acanonical» (p.83); \TestCount 520 (s2-5 p.59, app-artefacts) vs TestsProjectCollected 518 (s2-6, ch2 concl);
  self-paper numbers (8 and 9 studies, ages 15–17); S0 run3 sha None = usage-limit stops (run-log l.64).
- NEXT: write the guide file; coverage script; AI-use line; DONE.

## DONE
- Wrote docs/reviews/ai-use-author-review.md (12 themes; packages: lines verified by script
  scratchpad coverage.py: 91 packages incl. ai-author-review-guide, 0 missing, 0 dupes, 259/259 entries).
- AI-use line: docs/logs/ai-use/ai-author-review-guide.jsonl (review pending). No git, no approvals.
- delphi-r3-close listed as «pending» in theme 11 (no log line yet).
