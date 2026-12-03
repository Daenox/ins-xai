# State: spec-methodology (task T7, thesis §3.1, Delphi P6)

Status: DONE (2026-11-27)

## Goal
Write docs/specs/lesson-methodology.md: aims/principles, lesson-flow model, 3 lesson
scenarios (Розгалуження 7 кл., Повторення 7–8 кл., Списки 9 кл.), formative assessment
notes, P6 decision list (6–10), limitations, candidate literature. No commits. AI-use log
line at end (scripts/logs/ai_log.py --actor spec-methodology ...).

## Done (inputs read; findings)
- decisions.md (D16, D18, D20, D21), thesis-framing T7 row, sections.yaml s3-1:
  5–6 pp; labels tab:lesson-flow, tab:ai-modes, fig:explanation-learning-cycle;
  required keys stored:mon-letter-2026, stored:ds898, own:kharchenko2026ed/de,
  cand:hattie2007, shute2008, sweller1988, wood1976, biggs1996, bullkay2016.
  Forbidden: effectiveness / learning gains / «учні використовували» etc. (FP-01..20).
- curriculum-survey: hours 7 кл. 1 h/wk min (35–70/yr), 8–9 кл. 1,5 (52,5–105) (§3);
  9 ІФО codes (§2, §5); MON letter 9-grade line table (§4 end).
- MON letter informatics excerpt (materials/curriculum/letter-mon-2026-informatics/text.md,
  PDF pp. 4–5): two modes «Самостійна робота без ШІ» / «Відкрита й регламентована робота
  із ШІ»; sequence: own idea+first version → AI → keep history → check → explain what used
  → modify by extra condition; контрольні без ШІ; coротка усна перевірка (p. 3); no PII to AI.
- xai-design: E0–E5 table §3; levels §4.6 (Ще не розпочато / Ще вчуся / Майже вдається /
  Опановано); selector R-T/R-3/R-1/R-2 §5; E4 classes syntax/runtime/logic §6.2;
  hint ladder 4 levels §7.5; labels §7.8; rule-based tutor §7.10; teacher views §10.3–10.4.
- software-spec: NO per-class AI on/off switch exists (LLM on iff env key+models). Override,
  CSV export = *should* (WP8). → methodology must treat «режим без ШІ» as organisational
  + optional future feature (open question), not claim it.
- delphi-protocol §2.4, §4.2 template, §4.5 N1–N10, §5.5 I1–I12, P6 target 6 items (5–7);
  P7 already covers notice/override/PII → avoid duplicates.
- supervisor course lecture headings scanned (02 constructivism/CLT/notional machine;
  03 Biggs alignment; 05 no-AI sprint, phased access model, explain-then-verify;
  06 formative, oral verification, verification quiz, detectors not basis of policy).

- Lecture 05 §4 (no-AI sprint: explicit closure, narrowed task, product fixed in writing
  before access, named purpose; 4–8 min; course's own term), §7–9 (phase-gated access,
  explain-then-verify = expectation BEFORE asking the tool; weak evidence named honestly).
  Lecture 06 §2–3 (no AI detectors as basis; assess what pupil shows without tool), §9
  (oral verification needs written alternative of same content — accessibility).
  These are orientation only (sections.yaml: cite supervisor materials only if published).
- Publications: A = materials/sources/kharchenko2026 (ED 14:374–388), §4.2–4.3 pp. 382–383 (printed):
  CLT, worked examples, progressive complexity, immediate feedback, constrained projects with
  checkpoints + formative assessment, offline environments, pair programming for device
  shortage. B = kharchenko2026b (Discover Education 5:59), Table 5 p. 11 (scaffolded
  instruction, real-time syntax checking), §4.3–4.4 pp. 13–14 (progressive complexity, peer
  review, formative assessment via peer review + automated feedback, flexible pathways).
  Both are about HTML/CSS → transfer to programming = author's inference, flag.
  KEY MISMATCH: sections.yaml uses own:kharchenko2026ed/de; stored keys are kharchenko2026,
  kharchenko2026b → open item.
- Supervisor research (ai-in-cs-education.md): Lee et al. 2025 (CHI) effort shift;
  Bernstein et al. 2025; Chung 2026 — candidates only.

- Advisor consulted (constraints: no AI switch → tab:ai-modes 3 columns + OQ; two fallbacks
  (no LLM / no network, unplugged); tag features [must]/[should]/[немає]; P6 ≠ P3/P5/P7;
  no projection of matrix; time = lesson types not counts; verbatim codes only).
- WRITTEN docs/specs/lesson-methodology.md §0 header, §1 (aims, M-P1..P8, alignment table
  with verbatim ds898 codes incl. 1.4.1-1/-3, 2.2.1-3/-5), §2 tab:ai-modes (decision M-2:
  no chat in «без ШІ» segments), §3 (lesson types Л0–Л3, 6-stage flow 4/7/12/7/10/5,
  routines ПР-1..ПР-8, figure content, LLM rules + «аркуш перевірки ШІ»).

- WRITTEN §4 scenarios 1–3 (tables, risks, fallbacks a/b). (Note: bash heredoc append
  failed on quoting; use Edit anchored on last line «…ПР-8: … (ілюстративно).» of §4.3.)

- WRITTEN §5 assessment, §6 P6 decisions M-1..M-10 (recommended set M-1, M-2, M-4, M-6,
  M-8, M-10; reserve M-3, M-5, M-7, M-9), §7 limitations, §8 OQ-1..OQ-5 + key mismatches,
  §9 candidate literature. Fixed pub page refs (A pp. 382–383 printed; B Table 5 p. 11,
  §4.3–4.4 pp. 13–14); fixed cross-refs (§2 rule = M-3; no-projection = M-7).
- AI-use log appended: docs/logs/ai-use/spec-methodology.jsonl (2026-11-27T08:52:28Z).

## Next steps
0. DONE. Final advisor fixes applied: M-11 (C6 teacher oversight) added to recommended set (7 items; drop M-4 to stay at 6); routine count = 1 (7 кл.) / 2–3 (8–9 кл.); removed misattributed Lee 2025 cand in §1.6; trace-view wording in §2; status-string note in §6. Awaiting main-session approval + commit before Delphi A1.
1. (done) Skim lecture text parts (05 §4,7–9; 06 §2–3,6,9; 02 §6; 03 §2–4), docs/research
   ai-in-cs-education + ukrainian-context, library bibliography, publications A/B.
2. Write docs/specs/lesson-methodology.md. 3. AI-use log. 4. Mark DONE.
