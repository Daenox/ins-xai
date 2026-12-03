# writer-s3-1-rev — state

Status: DONE (2026-12-01)

## Task
Bring s3-1.tex, figures/tikz/explanation-learning-cycle.tex and appendices/app-lessons.tex in line with spec change CH-R1-04 (ПР-1/M-4: prediction only in lessons where the teacher chooses it; grade 7 oral or choice of 2–3 options; grades 8–9 written; pupils who find writing hard may use oral/choice) and CH-R1-05 (fallback (b) «без мережі або електроенергії»). Spec commits fe24020, dd6eea5.
- No Delphi mention; keep citations, % src, labels, P6 \stub; length about the same.
- Edit tool only for TeX. Scratch build in scratchpad/th-s31rev. check_thesis s3-1 and app:lessons 0 fail.
- No commit / git add. AI-use log actor writer-s3-1-rev.

## Done
(nothing yet)

## Next
1. Read three files; edit.
2. Scratch build, render, check_thesis.
3. AI log; report.

## Progress 2026-12-01
- s3-1.tex edited: outcome 2.2.2-2 sentence («у прийомі «Передбач вердикт»…»); differentiation paragraph (7: усно/вибір 2–3; 8–9: письмово, труднощі з письмом → усно/вибір); explanation-cycle paragraph split (prediction only where teacher chose the прийом). tab:lesson-flow stage 2 left as is (8th-grade table; spec §3.2 st. 2 still «on paper»). No paper fallback in s3-1.
- figure node 3 → «3. Прогноз учня за прийомом «Передбач вердикт», якщо його обрано: вердикт, тип помилки».
- app-lessons.tex edited: S1 intro (teacher chooses ПР-1), S1 stage 3, S1 formative evidence, S1/S2/S3 fallback (b) label «Без мережі або електроенергії», S2 intro (7th grade prediction form), routines ПР-1 row.
- Term «прийом» flagged by spell-check (C10) -> replaced by «вправа» (the thesis's term for routines) in s3-1 and the figure.
- Figure node 3 final: «3. Прогноз учня, якщо обрано вправу «Передбач вердикт»: вердикт, тип помилки».
- Scratch build (scratchpad/th-s31rev): exit 0, 0 undefined refs, 0 overfull. Pages 67-69, 141-147 rendered and inspected.
- check_thesis draft s3-1: 0 fail (warn: P6 \stub only). app:lessons: 0 fail, 0 warn.
- AI-use log: docs/logs/ai-use/writer-s3-1-rev.jsonl.
- No commit (main session commits).
