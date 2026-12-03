# R0 pilot review (protocol §9.2)

Main session, 2026-11-29. Data: `materials/delphi/R0/` (responses, transcripts, audit), manifest round `R0`, run log entry «2026-11-29T12:01Z — R0 pilot batch». Pilot ratings are not analysed (§9.2); only the checks below and the pilot feedback are used. The full list of changes, before and after, is `R0-pilot-changes.json` (this folder); amendment A1 §13 cites it.

## 1. Checks

| Check (§9.2) | PL1 (haiku, medium) | PL2 (opus, high) | Finding |
|---|---|---|---|
| Schema validity, completeness | valid (attempt 1); 44 of 44 items, 7 of 7 blocks | valid (attempt 1); 44 of 44, 7 of 7 | pass |
| Reading coverage | instructions, context, P1–P7, instrument, state (11 reads) | same (11 reads) | pass; every file of `reading_order` read |
| Duration | 80.6 s | 137.6 s | well below any limit |
| Subagent tokens (harness) | 59 522 | 56 578 | — |
| API turns / tool uses | 5 / 15 | 7 / 15 | parallel tool calls; maxTurns 80 is ≥ 2 × the largest count seen in S0 and R0 (≤ 16 even counting each tool use as a turn), so **maxTurns stays 80** (A1 item 12) |
| Free text: item comments | 44 comments, 4 146 chars (max 172) | 44 comments, 8 954 chars (max 352) | every item commented |
| Free text: main_risk / what_to_change | 1 357 / 1 339 chars | 1 950 / 1 970 chars | — |
| New items suggested | 5 (1 045 chars) | 8 (1 791 chars) | within 0–3 per block |
| Sentinels (3) | 2, 1, 1 | 1, 1, 1 | none rated ≥ 4; both named each as conflicting with the packet; **none taken for part of the packet's design** |

**R2 size projection (§10.4).** Verbatim panel text per personal R2 instrument = item comments + panel risks of the 11 other panelists. With the pilot's per-panelist volume (comments + main_risk: mean 8 204, max 10 904 chars) the projection is about 90 000 (mean) to 120 000 (max) characters, against B = 90 000. The mechanical cap of §10.4 (at most k entries per list) will probably apply in R2, as the protocol foresees; the pilot showed no problem with reading the packet or the instrument, so there is no ground to lower B. **B stays 90 000** (A1 item 9). Deduplication will lower the volume somewhat; opus-max panelists may write more than the pilots.

**Leakage.** Only the working-directory name in the file paths each pilot repeated in its hand-back (the disclosed Mode A residual, §8.8).

## 2. Pilot feedback and decisions

Allowed changes (§9.2): clarifying wording of items and instructions; fixing packet passages found unclear; fixing schema or instruction bugs. No construct, scale, criterion or procedure changed.

| Feedback | From | Decision |
|---|---|---|
| 01-context.md says tasks «ще не створено»; P2 status says implemented | PL2 | **C-01**: stale statement corrected (55 tasks: 15 per topic + 10 for entry concepts) |
| P7: features marked «бажана функція» but status says implemented; P6-§1.8 «якщо функцію реалізовано» | PL2 | **C-02**: glossary «Бажана функція» = priority «бажано», implementation stated in the status line; **C-07**: stale condition in P6-§1.8 removed |
| P3-§1.2 dense, needs an example | PL1 | **C-03**: one example sentence (k in E3 and the level come from the same computation; replay gives the same k) |
| P4-§1.4 level names depend on k, not explained in plain words | PL1 | **C-04**: one plain-language example («Майже вдається» = one more solved task reaches the threshold) |
| P5-§1.5 formula not explained in words; the verbal reading of level 3 omits the two tutor replies; «перевірки» vs «спроби» | PL1, PL2 | **C-05**: verbal reading corrected to the formula (level 3: h ≥ 2 and f ≥ 1; level 4: h ≥ 3 and f ≥ 2) with one term («невдалі спроби») |
| P6 risks «7–9 хвилин» vs stage 4 «7» in the table | PL2 | **C-06**: «близько 7 хвилин (етап 4 у таблиці)» |
| P2.2: which six criteria | PL1 | **C-12**: item names them «(K1–K5 і K7)» |
| P5.4: thresholds of levels 3 and 4 not stated | PL1, PL2 | **C-13**: item states the thresholds of P5-§1.5 (same construct; 29 words) |
| An item's `packet_refs` anchor does not state the item (P7.5) | PL1, PL2 | **C-08**: instructions say `packet_refs` point to passages on the item's topic. The item itself is not changed (see below) |
| Sample «round: R1» vs the pilot's R0; omit `comment` or write null | PL2 | **C-09**, **C-10**: instructions clarify (values come from the instrument; comment may be omitted) |
| §5 «Інших полів не додавайте» vs the pilot field | PL2 | **C-11**: pilot appendix states the exception (affects only R0-B) |
| P3.4 «незрозуміло, що учень має побачити» | PL1 | **No change.** The item was not misread: both pilots rated it ≤ 2 and named the conflict with the packet; protocol §6.3 rule 6 allows clarifying a sentinel only if it is misread |
| What to do when an item contradicts the packet | PL1 | **No change.** §1 of the instructions already says «деякі описують варіанти, яких у пакеті немає. Оцінюйте доцільність самого рішення»; adding more would cue the attention check |
| Must a comment justify ratings 1–2? | PL1 | **No change.** §4 already makes the comment optional for every rating |
| Prompt «Раунд: 1» while the instrument says R0 | PL2 | **No change** to the prompt template: in R1 both say round 1 / «R1»; C-09 covers the copy rule |

## 3. Packet and tests after the changes
- R1 packet rebuilt from the sources (`build_packet.py build --overwrite`): packet_sha256 1cd9f53a…; lint: 0 errors, 11 warnings (uncited anchors, unchanged).
- The S0 and R0 packets keep the files they were run with (pinned by `S0/packet-hashes.json`, `R0/packet-hashes.json` and the manifest); `test_delphi_packet.py` now checks source–packet sync for R1 only, and that S0 and R0 share one R1 instruction text plus their appendix.
- The item bank as R0 ran it is archived as `R0/items-R0.json` (byte copy of `bank/items.json` at 83a201d; sha256 1280ad2a…); the manifest R0 header points to it.
- MASTER_SEED does not move (D26).
