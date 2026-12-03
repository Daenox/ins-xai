# writer-s1-2 — state

**Status: DONE** (2026-11-29)

Task: write section 1.2 (`my_thesis/chapters/ch1/s1-2.tex`, id s1-2), TikZ fig `my_thesis/figures/tikz/its-architecture.tex`, tab:learner-models. 630–700 words, ≥12 unique cites; required keys vanlehn2011, kulik2016, corbett1995, pelanek2017, khajah2016, baker2008, kazemitabaar2024, liffiton2023, denny2024, prather2023, bastani2025. No git writes. AI-log line at end.

## Done
- Read style guide, glossary, decisions (D25), sections.yaml s1-2, notes of its-sm + llm-cs, conati2018, madsen2024; s1-3 and s1-4 (not edited).
- Wrote `my_thesis/figures/tikz/its-architecture.tex` (author's schematic; no TikZ libraries).
- Wrote `my_thesis/chapters/ch1/s1-2.tex` (3 subsections, fig:its-architecture, tab:learner-models).
- Build: `python scripts/thesis/build_thesis.py` OK (58 pp., 0 overfull > 1pt, no undefined refs/cites). One failed first attempt was caused by a concurrent build of another agent (corrupt aux); cleaned `my_thesis/build/` and rebuilt.
- Check: `check_thesis.py --mode draft --section s1-2 --no-verapdf`: 0 failures; 2 spelling warnings («Ело» ×2, «підкроку»).
- Word count (own script, comments/commands/cites removed): prose 692 incl. 3 subsection headings (~675 without), table 100, caption 17.
- Unique cited keys: 19 (all required keys present).

## Findings / decisions
- No notes row supports the classic **four**-component architecture (nwana1990 not in sources). conati2018#2 (с. 21) gives three models (domain, pedagogical, student; student model = defining feature). The interface is presented as the author's addition, linked to vanlehn2011#1 (granularity of interface interaction). Caption cites conati2018 only for the three models.
- baker2008 cited only for G ∈ [0; 0,3], S ∈ [0; 0,1] (D25).
- Self-reported confidence: denny2024#9 + madsen2024#1 + author's reasoning (kazemitabaar2024#12 and zhang2020 already used in 1.4).
- LLM expanded at first use in 1.2 (subsection 1.2.3); BKT and DKT expanded in 1.2. s1-3 re-expands LLM (and ІНС) — report to main.
- Overfull box fixed by rephrasing the first sentence after the run-in heading 1.2.3.

## Citation audit (each \cite → notes row; re-read against the row)
| Line (approx.) | Claim | src |
|---|---|---|
| 1.2.1 p1 | three models, student model defining | conati2018#2 (с. 21) |
| 1.2.1 p1 | answer/step/substep tutors by interface granularity | vanlehn2011#1 (анотація) |
| caption | three models | conati2018#2 |
| 1.2.1 p2 | d = 0,76 vs 0,79; believed 1,0 and 2,0 | vanlehn2011#1, #2, #3 |
| 1.2.1 p2 | 50 evaluations; median 0,66 SD; depends on test type | kulik2016#1, #2, #3 |
| 1.2.2 | two-state, no forgetting | corbett1995#1, #2 (с. 260) |
| 1.2.2 | four params, estimated empirically per rule; 0,95 criterion | corbett1995#4, #5, #9 (с. 261) |
| 1.2.2 | BKT = special HMM, binary skill | pelanek2017#1 (розд. 4.3.1) |
| 1.2.2 | G 0–0,3, S 0–0,1 in existing tutors | baker2008#7 |
| table BKT | binary state; 4 params fitted from data; 200 params/50 skills; parameter instability | corbett1995#1; pelanek2017#2, #6; khajah2016#6; pelanek2017#14 |
| table Elo | skill & difficulty, logistic; few params; prerequisites need more | pelanek2016#1, #2, #8, #9 |
| table DKT | RNN learns latent state; output per exercise; ~250 000 params; weights uninterpretable | piech2015#1, #2; khajah2016#6, #3 |
| 1.2.2 | enhanced BKT ≈ DKT; shallow more interpretable (authors' view) | khajah2016#1, #2 |
| 1.2.2 | mastery predicted for always-wrong learner | pelanek2017#13 |
| 1.2.2 | prefer simple models | pelanek2017#15 |
| 1.2.3 | LLM can generate practice tasks, explanations (authors' view) | kasneci2023#3 |
| 1.2.3 | CodeHelp, CodeAid with guardrails | liffiton2023#1; kazemitabaar2024#1 |
| 1.2.3 | university course; 79 % of 1749 correct | kazemitabaar2024#3, #9 |
| 1.2.3 | RCT ~1000 pupils 9–11, Turkey, maths; GPT-4 chat; −17 % | bastani2025#1, #3, #8 |
| 1.2.3 | guarded version: hints w/o answer; harm removed, no positive effect | bastani2025#4, #9 |
| 1.2.3 | crutch: asking for and copying solutions | bastani2025#11 |
| 1.2.3 | novices 10–17 with Codex; 49 % unmodified | kazemitabaar2023#1, #8 |
| 1.2.3 | over-reliance most common concern; illusion of competence | prather2023#2; prather2024#1, #4 |
| 1.2.3 | need for guardrails; LLM biased to full solution despite prompt | denny2024#7; liffiton2023#5 |
| 1.2.3 | GPT Base 51 % correct; pupils didn't perceive learning less | bastani2025#12, #13 |
| 1.2.3 | plausible output blurs knowledge vs unverified info | kasneci2023#7 |
| 1.2.3 | black box; expose confidence value (secondary, «посилаючись на інших авторів») | denny2024#9 |
| 1.2.3 | convincing wrong self-explanations → unsupported confidence | madsen2024#1 |

Author-reasoning sentences (no cite): end of 1.2.2 («З цього випливає…»); end of 1.2.3 («На думку автора…», «Отже…»); non-claim sentence at end of 1.2.1.

## Remaining
- none for this agent; AI-use log line appended.
