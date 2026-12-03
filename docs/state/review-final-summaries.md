# review-final-summaries (Task 20) — state

Goal: read-only review of абстракти (uk/en) and ВИСНОВКИ for consistency with Вступ, ch1–3 conclusions, 3.3; numbers via macros; clause (в)/P4.N1; English fidelity; style. Output: docs/reviews/final-summaries-review.md. No edits elsewhere, no commits, no AI-use log.

## Done
- Read all target texts, macros, specs (framing 3.16, style 8.2, ledger C4/C10/C11, protocol 0.2/11.7/14.2, sections.yaml, D43/D45/D49).
- PDF text extracted to scratchpad main.txt (current build 11:23, newer than abstract-uk.tex 11:06).

## Findings so far (to write into report)
1. MUST: анотація spills: keywords alone on p. 4, ABSTRACT on p. 5 (aux: sec:abstract-uk p3, sec:abstract-en p5). Cause: main's D49 +«аналіз джерел» (178->180) after writer's fitting build. Fix: \looseness=-1 or save a line; testing in scratch build (scratchpad/th/).
2. SHOULD: conformity comparison whole-panel 0,58 vs control 0,00 (control = 4 retest panelists, R1->R1-RT); like-for-like = \delphiAnalysisATrackConformityRetestIndex (1,00) vs Control (protocol 11.7b). ВИСНОВКИ l.93 («всієї панелі») and ch3 concl l.59.
3. SHOULD: «тож P4 не є підтриманою» attached to P4.N1 clause; P4 unsupported because P4.2/P4.4 (track-A-summary.json: P4 5/7=0.714<0.75; P4.N1 counts as consensus). ВИСНОВКИ l.92, ch3 concl l.58.
4. EN: tests (0 failed) hides 2 skipped; «agents (Claude models…)»; «not P8»; «designs»; practical significance differs (EN adds lesson scenarios).
5. UA: nested parens; «Учасники…(моделі…)»; «крім P8»; «(\SimLearners)»; «518 із 520» hides skipped.
6. nits: «прогноз учня» ambiguous (ВИСНОВКИ l.93, ch3 l.59); «складені правилами»; «в обох раундах» -> «своїх».

## Next
- scratch build to test UA fix; write report; DONE.

## DONE (2026-12-02)
- Coordinator update handled: UA overflow fix must save a line (180 floor soft); EN title now \thesistitleen (D50).
- Scratch builds (scratchpad/th/my_thesis): \looseness=-1 does NOT help; text fix F1 fits p. 3 (body 176); full scratch build 221 pp, 0 overfull: abstract-uk p3, abstract-en p4, ch3-concl p85 (1 page), ВИСНОВКИ pp. 86–88.
- Report written: docs/reviews/final-summaries-review.md (1 must-fix F1; should-fix F2–F7; nits F8–F11).
