# editor-ch1 — state

Status: DONE (started 2026-12-01)

## Goal
Tighten my_thesis/chapters/ch1/s1-1.tex (budget 4 pp, cut ~200–250 words) and
s1-3.tex (budget 5–6 pp, cut ~220–280 words) by editing only: remove repetition,
restatements, hedges, over-long lists. No new facts/claims/sources; keep labels,
tables, figures, required_keys, min_unique_cites, % src comments, reuse statements,
claims-ledger qualifiers. Don't commit. Build only in scratch copy.

## Baseline
- wc -w (raw .tex incl. comments): s1-1 1566, s1-3 1810
- prose words (scratchpad wc.py: no comments/floats/cites): s1-1 1011, s1-3 1287
  (sections.yaml words: s1-1 840–940, s1-3 1170–1400)
- page spans by main.aux labels: sec:1-1 p12 → sec:1-2 p17 (5); sec:1-3 p20 → sec:1-4 p27 (7)
- baseline build: exit 0, 0 overfull, 0 undefined; check_thesis s1-1/s1-3: 0 fail

## Done
- s1-1 edited: prose 1011 → 922 (within 940 max). Span now p12 → sec:1-2 p16 (4 pp);
  1.2 and 1.2.1 headings + text fit on p16 (no orphan heading). Cuts: shortened opener;
  merged Standard sentences (kmu#2,#4,#3), top1430 sentences (#1,#4,#5), programmes
  sentence (top1430#7 + six keys); MON paragraph merged/trimmed (dropped «замість
  часткового дозволу», merged two-mode sentences); tervo+xu merged; grover+radakovic
  merged; Sorva definition merged into du Boulay sentence; dropped qian2017#13 sentence
  (compiler messages) and the 9 ІФО 2.4.3-7 clause (kmu898-2020#31); dropped author
  names of semenikhina2018 (cite kept); HTML-transfer limitation merged into one sentence
  (qualifier kept: «є припущенням автора»). All required_keys kept; 20 unique keys.

- s1-3 edited (checkpointed by coordinator in c544cf7, then more cuts): intro clause cut;
  Barredo/Miller/Nauta terminology sentences restructured (dropped barredoarrieta2020#4 +
  doshi-velez2017#1 alternative-formulation clause); dropped author inference duplicating
  Jacovi (intrinsic needs checking); global/local English terms inlined; Lipton text-
  explanations clause dropped (lipton2018#8; key still cited twice); Turpin «правдоподібними,
  але оманливими» restatement dropped (turpin2023#4); figure paragraph shortened to a
  pointer without repeated cites (rudin#1, jacovi#3, turpin#6 removed — all keys still
  cited elsewhere); Nauta sentence trimmed; NIST/Phillips/Hoffman sentences tightened;
  criteria intro shortened. After first batch: prose 1193, sec:1-3 p20 → sec:1-4 p26.

- Second s1-3 batch: Barredo definition sentence shortened; Lipton post-hoc question
  clause dropped (lipton2018#3; key still cited in sentence 1); Liao «банк запитань» cite
  moved to table pointer (liao2020#2 stays in table).
- Final (fresh scratch build of repo state after c544cf7/ebc83ec): exit 0, 0 overfull,
  0 undefined. Spans: sec:1-1 p12 → sec:1-2 p16 (4 pp, was 5); sec:1-3 p20 → sec:1-4 p26
  (6 pp, was 7). Prose words: s1-1 922 (was 1011), s1-3 1118 (was 1287); raw wc 1462 /
  1631 (was 1566 / 1810). Unique keys: s1-1 20, s1-3 16; all required_keys present.
- check_thesis --section s1-1 and s1-3 (draft, no veraPDF): 0 fail, 0 warn.
- Renders: scratchpad/ed1/p12.png … p26.png (inspected p14–16, p20–26).
- Finding: p24 has ~8 empty lines because tab:xai-evaluation is pushed to p25 before
  subsection 1.3.4 (float barrier at subsections); getting 1.4 onto p25 would need ~120
  more words cut before the table — not done (would cut substance).
- AI-use log: docs/logs/ai-use/editor-ch1.jsonl (review pending).

Status: DONE (not committed, per instructions).
