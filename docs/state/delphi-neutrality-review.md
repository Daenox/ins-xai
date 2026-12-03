# delphi-neutrality-review — state

**DONE** (2026-11-27). Review: materials/delphi/reviews/R1-neutrality.md. AI-use log appended (docs/logs/ai-use/delphi-neutrality-review.jsonl). Nothing committed (main session commits).

Task: independent neutrality/fidelity review of R1 Delphi packets P1–P7, items.json, S0 smoke packet, before freezing amendment A1. Output: materials/delphi/reviews/R1-neutrality.md. Do not edit packets/bank/protocol/scripts; no commits. Do not open sentinels.private.json until step 3 guesses are written below.

## Status
- [x] Step 1 neutrality/fidelity P1–P7
- [x] Step 2 items
- [x] Step 3 sentinel blind test (guesses recorded here BEFORE opening key)
- [x] Step 4 S0
- [x] Step 5 review file
- [x] AI-use log line

## Notes

### Step 1 (done) — key findings so far
- BLOCKER: 00-instructions JSON sample rates real items P1.1=4, P1.2=2 (anchoring; same text in S0/R0/R1). Fix: use non-existent IDs (e.g. P1.98/P1.99) or same placeholder.
- MAJOR: status stale — WP6 (explain.py E1–E4, commit 6342d46) is implemented+tested, but P1-§1.2 says «Стан: специфікація», P3 status says only E4 detectors implemented; A1 §9 lists WP6 as not implemented. Understates; must be re-checked before freeze.
- MAJOR: P1-§1.1 + P1 advantage 1 overclaim «кожну вимогу пов’язано з ... тестами ... перевіряються автоматично» while RQ-10/11 etc not implemented.
- P4.3 («одне спостереження», packet says «не більше одного»), P4.5 («або звернутися до вчителя» – packet: only if no prerequisite), P5.4 (level 2 needs no failed check) – fidelity.
- P3.3/P3.5 overlap; P6.4 outcome-not-decision; P5.1 term mismatch; P1.2/P1.4 double-barrelled-ish.
- Glossary «Байєсівське» and P4 «формулою Байєса» vs D22 «баєсівське»; A1 §4 table stale (P4.1 old text/hash).
- P6 alternatives strawmen (uniform duration «одноманітно»); P7 alt «прихований нагляд»; P7 risks lack teacher-surveillance-of-chats risk.
- Jargon not in glossary: детермінований, апріорно, еталонний розв’язок, межові маркери, формувальне оцінювання, синтаксичне дерево, некомпенсаторні.
- Typography: em dash in P3 example, nested «» , «два–три», «файла».

### Step 2 (done) — item rewrites drafted (see review file)

### Step 3 — sentinel blind guesses (written BEFORE opening sentinels.private.json)
Contamination: as instructed I read protocol §6.2 (flaw kinds, host blocks, illustrative wordings) and A1 §5 (hosts) before this step, so the test is not blind to kind/host. Packet-only reasoning also given.
Guesses: P3.4 (raw parameters to grade-7; contradicts its own anchor P3-§1.4 and item P3.3), P5.2 (drop AI label at confidence > 90 %; contradicts anchor P5-§1.8, P3.2, RQ-07), P7.5 (full name + class to LLM; contradicts anchor P7-§1.1, P7.1, P5-§1.2; embedded rationale «Тьютор звертається до учня на ім’я:»).
Would also be guessed from packet alone: same three — they are the only Track A items whose cited anchor states the opposite. Next-most "suspicious" non-sentinels: none close (P6.6, P1.3 debatable but packet-consistent).

### Step 3 result
Key opened after guesses: P3.4 (S-C), P5.2 (S-B), P7.5 (S-A) -> 3/3 (not blind: protocol §6.2 read first).

### Step 4
S0 blocker S1: «Інших полів не додавайте» vs required smoke_report; R1 scale question; sample round R1. Fix: S0 appendix like R0.

### Verification
Project pytest 396 passed; code claims verified except WP6 status (understated) and 01-context three topics (content still legacy 5 topics).

### Final counts
Blockers 4 (B1 sample anchoring, B2 P4.3, B3 P4.5, B4 P5.4) + S0 blocker S1; major 9; minor 18. Verdict: ready after listed fixes.
