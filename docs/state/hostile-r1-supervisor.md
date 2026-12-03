# hostile-r1-supervisor — state

Status: DONE (2026-12-02)

## Task
Hostile reviewer R1 (supervisor persona) of the thesis PDF `my_thesis/build/main.pdf`.
Focus: structure/logic (object/subject/aim <-> 8 tasks <-> sections <-> chapter conclusions <-> ВИСНОВКИ),
working assumption (а)(б)(в) and honest reporting of its testing, novelty/practical significance
(no «уперше»), methodology (methods in Вступ actually used), argumentation gaps, repetition,
author vs AI vs cited contribution, readability after D48 (tables/figures moved to appendices).
Read-only; own files only: this state file, `docs/reviews/hostile-r1-supervisor.md`, AI-use log line.
No commits, no check_thesis.py/build_thesis.py. Scratch: %TEMP%/claude/.../scratchpad/hostile-supervisor/.
Known & accepted: 77 pp main text; simulated Delphi; AI-use placeholder; similarity check by univ; thesis not published.

## Plan
1. Extract PDF text to scratch; page map.
2. Read specs (framing, claims ledger, sections.yaml, decisions D1–D50 relevant), checklist REVIEW_FULL.md.
3. Read Вступ; map tasks -> sections -> chapter conclusions -> ВИСНОВКИ.
4. Read chapters 1–3 for logic, methods, assumption testing, repetition, D48 references.
5. Write report; AI-use log line; mark DONE.

## Done
- Step 1: PDF text -> scratch/main.txt; page map -> scratch/pagemap.txt (intro 12-18, ch1 19-41, ch2 42-67, ch3 68-85, concl 86-88).
- Read sources: intro.tex, all ch1/ch2/ch3 .tex, conclusions.tex.

## Findings so far (candidate, to verify/finalise)
- Working assumption (а),(б) are true by construction (design spec, not hypothesis); (б) tested only with mocked LLM; s2-4:34 says 'відхилено або позначено' vs assumption 'відхилятиме'.
- No real LLM output anywhere in thesis (s2-4 comment line 5); E5/tutor never run against real model.
- Intro:66 'оприлюднено у відкритому репозиторії' though repo publication is later (D45/D47) - check.
- Особистий внесок (intro:73-74) covers only the two articles; nothing on author's own contribution to THIS work vs AI (AI used at all stages).
- Gap claim 'проаналізованих 353 джерелах' (intro:24, ch1-concl:21, concl:21) - actually title/abstract screening, English-only, top-25, one coder with AI; limitations omitted in Вступ/висновки.
- Novelty #1 (criteria for selecting demo content) weak/trivial; K6 tied to prototype.
- Appendix А title 'Публікації здобувача за темою дослідження' while papers are on HTML/CSS web design, not on thesis topic.
- Domestic literature thin (REG-20 requires вітчизняна і зарубіжна) - check bib.

## Next steps
- Check PDF values pp.63-67, 80-88; D45/D47; D48 references to appendix tables; bib domestic count; sections.yaml/claims ledger; write report.
- VERIFIED: conformity index in ch3-concl:16 and concl:43 uses retest-only 1,00 which rests on 3 changes of 152 (fig. Л.5 p.209), vs control 0,00 (15 of 164); 3.3 uses all-participant 0,58 (19/456). Conclusions pick the dramatic figure without n. -> major.
- Read PDF pp.63-67 (tests 518/2/0; sim 100% everywhere), pp.80-82 (Delphi 38/41, 47/49).
- VERIFIED (major): assumption (б) 'відхилятиме' contradicts design tab:guards (app-explanations.tex:208-209): part of ids missing or empty used_evidence -> only 'мітка для учня', not rejection; so concl:28 'заземлено' and concl:34 '(б) справдився з імітованими' overstate. app-explanations.tex:216 confirms no real LLM responses ever obtained.
- D45/D47: repo Daenox/ins-xai created at end after hostile review -> intro:66 'оприлюднено' only minor pre-submission check.
- D48 readability: s2-4:32 guards described only by pointer to табл. Д.6; s2-4:38 'У прогоні з табл. Д.5' presupposes appendix.
- VERIFIED: domestic research lit = Кобильник2022 [1], Семеніхіна2018 [15], Marienko2024 [80] (+own [69,70]); REG-20 requires вітчизняна → major.
- Novelty vs subject: subject = XAI means + methodology; novelty = criteria, expl. model, Delphi-simulation (outside subject); no methodology novelty → major.
- Practical significance 'можуть використовувати вчителі' vs s2-5:61 (no login limiting/HTTPS → not usable in school as is) → major.
- Author contribution: intro:73-74 only articles; AI declaration lists AI at all stages incl. text generation; KDPU AI policy p.3.5, 4.1, 5.6 → blocker (text-only fix, author must write from facts; D1 says author reworks text).
- AI appendix В: tab В.2 raw kinds 'delphi-inputs/delphi-revisions/notes/text-edit' with '–'; orphan 'Продовж. табл. В.3' header p.125 → minor.
- ВИСНОВКИ item 1 omits typical difficulties (task 1) → minor.
- Methods named in Вступ but not described: systematic search (only gap search), spec-based design (never in ch2), TDD one sentence → minor.
- Repetition of mandatory qualifiers (style-guide 207) → minor readability.
- D48 refs: s2-1:38 legend of appendix table in main text; s2-4:32, :38 → minor.
- VERIFIED (major): pre-registration evidence = private commit 844da06 (s3-2:29) + round commits in tab К.5 (app-delphi.tex:98); D47(4) public repo = fresh single commit -> commits unverifiable; no independent registry; novelty cites 'попередня реєстрація'.
- VERIFIED: code ai_tutor.py:415-430 rejects only if no valid ref (non-empty list) / bad line / hint level; mixed or empty refs only flagged.
- e2e: 2 skipped in reported run; state wp10 shows INS_E2E=1 2 passed earlier; thesis doesn't report -> minor.
- Delphi results reported in ch2 (s2-1:69-70, s2-3:45-47) and 3.1 (112-117) before method in 3.2 -> major (presentation logic + repetition).
- P-4 (no decimals) justified by 'вікові особливості (1.1)' but 1.1 has no claim about numbers -> minor.
- 'емпіричний симульований' method label -> minor.
NEXT: write report docs/reviews/hostile-r1-supervisor.md; then AI-use log; mark DONE.
- RESUMED after usage reset (coordinator msg): author fixes in parallel: А4.09, locators, fewer cross-refs in Вступ/concl, list style, Вступ headings (Робоче припущення -> Гіпотеза; Внесок інших осіб removed), stubs/approvals closed, table headers/float placement/eq numbers/math font, NO private commit hashes, bibliography, longtable continuation headers, Ж.4 heading, appendix spacing. Drop findings that only restate these; keep substance. Orphan 'Продовж. табл. В.3' dropped; pre-registration finding reframed (hash removal leaves claim unsupported); proposals avoid cross-refs.
- Now writing report.

## Final
- Report written: docs/reviews/hostile-r1-supervisor.md (1 blocker SUP-01, 7 major SUP-02..08, 12 minor SUP-09..20).
- AI-use line logged: docs/logs/ai-use/hostile-r1-supervisor.jsonl (review pending).
- No project files edited besides own three; no commits, no builds.
DONE.
