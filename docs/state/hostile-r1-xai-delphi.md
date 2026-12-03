# hostile-r1-xai-delphi — state — DONE (2026-12-02)

## Task
Hostile reviewer R1 (XAI / ITS / LLM tutors / Delphi). Read-only review of the thesis (my_thesis/, build/main.pdf) against Project/ code, specs, Delphi records. Output: docs/reviews/hostile-r1-xai-delphi.md (verdict + findings XD-nn, severity, page, file:line, evidence, recommendation; recomputed numbers list). Log one AI-use line at end (ai_log.py, --review pending). No edits elsewhere, no commits, never open materials/delphi/bank/sentinels.private.json, never print Project/.env.
Scratch: C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\hostile-xai

## Plan
1. Extract PDF text; page map.
2. Read thesis sections 1.3-1.4, 2.2-2.6, 3.2-3.3, conclusions, appendices.
3. Check XAI claims vs Project code (explain.py, app.py build_state, student_model, selector, ai_tutor, guards).
4. Recompute BKT worked example; check sim metrics; run sim --check, analyze --check, pytest.
5. Delphi: protocol, run-log, deviations, recompute W/kappa/IQR from records.
6. Write report; log AI use; mark DONE.

## Done
- (start) state file created.
- PDF text extracted to scratch main.txt; page map run (s1-3 pp27-32, s2-2 46-52, s2-3 53-56, s2-4 57-58, s2-6 63-65, s3-2 74-79, s3-3 80-84, concl 86-88; app:delphi 169, app:delphi-results 198).
- Read s1-3, s2-2, s2-3, s2-4, s2-6, s3-2, s3-3, ch2/ch3 conclusions, ВИСНОВКИ, intro.
- pytest Project: 518 passed, 2 skipped (matches macros).
- Recomputed Delphi (scratch scripts/recompute.py): R1 38/41 W=0.6329 chi2=303.81; R2 47/49 W=0.6727; R3 13/13 W=0.5788; retest kappa pooled 0.821 (0.69..1.00), exact .909, ±1 1.00; stability P2.6,P6.4 S=.167 -> all MATCH.
- BKT worked example recomputed by hand: 0.2->0.5765->0.8737->0.5173, dEv -0.4100, dTr 0.0536, k=2, 0.9649; L*=4/35; E1 example P(L)=0.87, delta +0.38, k=1 -> MATCH.

## In progress

## Findings so far
- F4 overclaim: sim F4 check = cited exclusion reason disappears (near-tautological), not 'decision changes'; 3 reasons (another_in_progress 10134, later_in_concept 10665, later_concept 3227 = 24026 of 462463 seen) unchecked, disclosed only in LaTeX comment (sim_tables.tex). s2-3:68 'Кожна така причина є вирішальною... змінює рішення', s2-6:32 'змінили рішення ... у 100%'.
- Multi-prereq lock: explain.reason_text concept_locked names only missing[0] (explain.py:327-329); list-filter-sum has 2 prereqs; mastering named one leaves task locked (verified scratch f4_multi.py); sim counts as holds (sim_metrics.py:163-171).
- E4 replay: /api/check diagnoses on full output (<=4000, app.py:715-738) vs stored truncated 2000 (db.py:477-492) replay attempt_diagnoses (app.py:429-437) -> can differ (scratch e4_trunc.py: RecursionError -> None; line 599 -> 528). Minor.
- E1 pupil why_not 'потрібно розв'язати ще k завдань' omits ≤3-attempt condition and pool_short (explain.py:229-235) vs E3 text. Minor.
- Conformity: ch3 concl & ВИСНОВКИ cite retest index 1.00 vs 0.00 without bases (3 changes of 152 vs 15 of 164); change share w/ feedback lower than without. Minor.
- Sim policies: adaptive 0.05 topics mastered vs fixed 0.37; 145/200 tried one concept; disclosed as stop-rule artefact (s2-6:43-44). Check wording elsewhere.

- Clause (б) intro 'відхилятиме' vs ai_tutor.py:416-430: partial invalid refs -> labelled, no refs -> shown (flag no_refs); tab:guards discloses; ВИСНОВКИ says (б) held. framing spec l.159 falsifier = 'passes unmarked'. MAJOR.
- Hint level check uses model's self-declared hint_level (ai_tutor.py:425); 2.4 'сервер перевіряє ... рівень підказки'. Minor.
- Self-preference: packets/items by claude-opus-5-5 (ai-use log delphi-items, delphi-a1-fixes); Opus = 6/12 panel (DEV-01); Opus arms highest 4-5 share (92.7/96.7 vs 86.2/89.4, td10-tiers); descriptive: non-Opus 6 -> 33/41 consensus-rule items vs Opus 6 -> 39/41 (scratch tiers.py; N=6 below min panel, descriptive only). tab:limitations lacks self-preference row. MAJOR.
- Leakage: thesis names only working-dir name; protocol §8.8 lists git-status snapshot (user name, file names, 5 commit subjects, e.g. 'Delphi R1: inputs frozen'). Minor.
- Abstracts report consensus counts but omit P4 no-consensus. Minor.
- s2-6:9 'формальне означення як замінник якості пояснення' vs Doshi-Velez condition (validated class) — minor wording.
- Sim coverage: 945/2200 learner-concepts observed; adaptive 132/200 stop at R-3 in first concept (no prereq), 145/200 one concept. Minor reporting.
- Sensitivity table omits P(L0)=0.10 invalid (C-4). trivial.

## Final
- sim --check: OK (files match), exit 0; analyze.py --track A --check: exit 0.
- Report written: docs/reviews/hostile-r1-xai-delphi.md — 0 blocker, 5 major (XD-01 F4 tautology/coverage, XD-02 multi-prereq lock, XD-03 clause (б), XD-04 self-preference, XD-05 pre-registration verifiability), 10 minor (XD-06..XD-15).
- AI-use line logged: docs/logs/ai-use/hostile-r1-xai-delphi.jsonl (--review pending).
- Nothing else edited; no commits.

## Next steps
- none (DONE). Main session: verify report and commit.
