# writer-abstracts (Task 19, plan docs/plans/2026-12-01-delphi-reporting-and-final-sections.md)

Status: DONE (2026-12-02)

## Goal
Write `my_thesis/front/abstract-uk.tex` (180–260 words) and `my_thesis/front/abstract-en.tex` (170–250 words),
content per thesis-framing §3.16, 7 keywords each, ≤1 page each, integer macros only in EN.
No commit, no git add. One AI-use log line at the end.

## Plan
1. Read brief, style guide, delphi-protocol §0.2, sections.yaml, decisions, framing §3.16, regulation spec.
2. Read intro, chapter conclusions, claims ledger, macros.
3. Write both abstracts.
4. Scratch build + render; check_thesis for both sections; C04.
5. AI-use log line; report.

## Done
- Step 1–2 read: brief, style guide, protocol §0.2, sections.yaml, D2/D43–D47, framing §3.16, intro, ch1–3 concl, ledger C11, macros.
- Findings: no English title macro; author's verified English name «Kharchenko, Oleksandr Ye.» and «Kryvyi Rih State
  Pedagogical University» from materials/sources/kharchenko2026/meta.json. EN title -> \stub + report (not invented).
  C05 literal numbers scope includes abstracts: «7–9 класів» allowlisted only before «клас»; EN uses «grades seven to nine».
  Sim macros are decimal (100{,}0) -> not in EN. Keywords split on «;» (structure.py keywords()).
  Word counts are not auto-checked (count manually).

## Next
- step 3: write both files
- 2026-12-02 resumed after usage limit (checkpoint c58c41f). Coordinator note: §8.2 reserves the «… не доказ навчального ефекту»
  sentence for 3.3 and ВИСНОВКИ -> replaced in UA by the §14.2 allowed sentence («…не замінюють оцінювання за участю людей»).
- abstract-uk.tex written; abstract-en.tex written (EN title = \stub, author «Kharchenko O. Ye.»).
- Next: word counts, scratch build, render, checks, AI-use line, report.
- First scratch build: exit 0, but too long (UA 359 words total -> pp. 3–4; EN 394 -> pp. 5–6). Page capacity measured:
  UA page ≈ 263 words incl. heading, EN ≈ 317. Rewriting: UA body ≈ 195 (total ≤ 260), EN body ≈ 190–210 (total ≤ 250).
  Word counter: scratchpad wc.py (macros expanded; header, body, keywords counted separately).
- Build 2: EN fits p. 5 (2 lines spare). UA spills 3 keyword lines to p. 4 -> cutting ~30 UA words.
- Coordinator (C09): «ITS» not in the abbreviation list -> EN rewritten without «ITS» (only LLM, XAI remain; both listed).
- UA trimmed to ≈ 176 body words; build 4 running to check the keywords fit on p. 3.
- Build 4: UA fits p. 3 (keywords included). Section checks abstract-uk / abstract-en: 0 fail (EN: C03 warn = title stub).
- Running: final build (EN without «ITS») and global draft check (no build). Then: log scan, AI-use line, report.
- Final build (scratch th-abstracts): exit 0; 0 «Missing character» / Overfull / undefined in main.log; UA = p. 3, EN = p. 4 (each one page).
- Words (scratchpad wc.py, macros expanded): UA header 39 + body 178 + keywords 21 = 240; EN header 17 (title stub) + body 220 + kw 21 = 260.
- Section checks 0 fail. AI-use line logged (docs/logs/ai-use/writer-abstracts.jsonl).
- Waiting: global draft check (C04 keywords, C09) -> then report.
- Global draft check (no build): 0 fail; C04 pass (7 keywords each), C09 pass, C03 warn = EN title stub only. Note: the run rewrote
  docs/state/thesis-checks.md (the script's report file).
- DONE. Report sent to the main session. Open: English title (stub), English specialty name omitted, word-count convention.
