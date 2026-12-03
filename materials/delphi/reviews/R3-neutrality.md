# R3 neutrality review (Track A, R2 → R3)

Reviewer: `delphi-r3-neutrality` (fresh general-purpose agent; claude-opus-5-5, effort high), 2026-12-01. Plan `docs/plans/2026-12-01-delphi-r3.md`, Task 9a; protocol §4.6, §10.2 step 7.
State file: `docs/state/delphi-r3-neutrality.md`.

**Inputs read:**
- protocol §4.5–§4.6, §5.5, §6.3, §10.2 (steps 5–8), §10.3, §10.5; §17 A1 and `docs/specs/delphi/amendment-A1.md` §2 (bank format) and §11 (mechanical diff rule);
- run log: «R2→R3 pre-specification» (A-15…A-27, R3 change policy), «R3 tooling … reviewed and in force», «Gate A (author): R2→R3 revision records approved»;
- `R2/packet/*` and `R3/packet/*` (byte comparison of every file, full `diff` of the two that differ);
- `revisions/R2-to-R3.csv`, `revisions/R2-to-R3-items.json`;
- `R2/items-R2.json`, `R3/items-R3.json` (field-by-field comparison by script);
- `scripts/delphi/feedback.py` (how the feedback source is chosen for each `origin`) and the `build_instrument.py` public-field list;
- `reviews/R2-neutrality.md` (format model).

**Not opened:** `bank/sentinels.private.json` or any `*.private.*` file, `analysis/*`, any `responses/`, `transcripts/` or `instruments/` directory, `R*-dispositions.csv`, `R*-new-item-*.csv`, worksheets, the scratchpad, A1 §5. No attempt was made to identify sentinels; no item is named as one below.

**Mechanical results:**
- `cmp` / sha256: `01-context.md` and `P1.md`…`P7.md` are byte-identical in R2 and R3 (e.g. `01-context.md` 71935f89…, `P6.md` 0cf9dee2… in both). Only `00-instructions.md` (R2 5e8a96af… → R3 382a59d6…) and `changes.md` differ. The packet holds the same ten files.
- `lint_packet.py R3/packet --bank R3/items-R3.json --track A` (without `--key`): exit 0, `errors: 0; warnings: 39` (all `uncited-anchor`, expected with 16 items), 6 865 words in the track (unchanged from R2).
- `build_packet.py diff R2/packet R3/packet --revisions revisions/R2-to-R3.csv --bank R3/items-R3.json`: `mapped hunks: 2; unmapped: 0`, exit 0; `changes.md` names exactly CH-R2-01.
- Lint with `--key` (A-21) was not run by this reviewer, because it needs the private key; it remains a main-session step.

## Severity rule

| Level | Meaning | Handling |
|---|---|---|
| **Blocker** | Any of these, introduced by the R2→R3 changes:<br>• a leak to panelists of item or proposal status, statistics outside the §10.3 feedback block, other panelists' ratings, or a rating-based reason;<br>• a leak of study design beyond what a participant needs (N5), including the number of rounds or that R3 is the last round;<br>• a packet passage that contradicts the system, or a change that is not faithful to its CSV row or to A-19/A-20;<br>• an R3 item whose text, `packet_refs` or `images` differ from R2, a new item, or an R3 item absent from R2 (R3 change policy rules 2 and 4);<br>• a hunk with no change ID, or a change row outside A-17. | Must be fixed before the freeze. |
| **Major** | Any of these:<br>• a text in the instructions, `changes.md` or the public item fields that singles out an item or a group of items for the panelist (N7);<br>• a changed passage that breaks N1–N10 in a way that can shift ratings;<br>• a public field that differs from R2 in a way A-16 does not cover. | Fix before the freeze, or record a reasoned decision at the gate. |
| **Minor** | Observations that do not affect what panelists rate, or that the protocol or a recorded interpretation (A-15…A-27) already fixes, so that no text change is allowed or useful. | Optional. Record the decision. |

## 1. Per-change table

The CSV has one row, CH-R2-01, as expected. `R2-to-R3-items.json` has no revised and no new items. No `[fidelity]` row exists (F-P2-1 is disclosed in the thesis, not fixed; run log 16:56Z).

| ID | Material / editorial | Items whose `packet_refs` include the changed passage → versioned? | Faithful? | N-findings |
|---|---|---|---|---|
| CH-R2-01 `[implementation]` | **Material** (instructions). Hunk 1 changes the words of the marker sentence, so it is not a spelling, typography or formatting change (§10.2 step 5); in R3 the R2 wording «змінені після попереднього раунду» would be false, because the marked passages were changed after round 1, not round 2. Hunk 2 changes two sample values. | None: `00-instructions.md` has no anchors and no item cites it. No versioning consequence. | **Yes.** Hunk 1 (line 20) equals A-19 (1) verbatim: «Пункти пакета, змінені після раунду 1, позначено «[змінено після раунду 1]».» Hunk 2 equals A-19 (2): `"R3-P05"`, `"R3"`. No other line of the file changed. The CSV `change` text describes both hunks. The `changes.md` entry is accurate: the marker sentence sits in section 2 («Порядок роботи», step 5) and the sample in section 5 («Формат файлу відповіді»), so «розділи 2 і 5» is correct. The rationale cites A-19 only, not panel input or ratings; the CSV is internal in any case. The row is permitted by A-17. | None. |

**`changes.md` (R3) against A-20:** heading «Зміни після раунду 2» ✓; the R2 intro sentence kept ✓; «Після раунду 2 файли пропозицій і файл 01-context.md не змінювалися; позначки «[змінено після раунду 1]» у файлах пропозицій стосуються змін, внесених після раунду 1.» ✓ (no fidelity row exists, so the sentence is kept, as A-20 requires); one entry per CSV row ✓. The statement that the proposal files and `01-context.md` did not change is true (byte comparison above).

**Leak check (N1–N10)** on both hunks of `00-instructions.md` and on all of `R3/packet/changes.md`:
- **Item or proposal status:** none. No consensus label, no «відкрите/закрите», no word about why the instrument holds fewer items.
- **Statistics:** none. The only statistical text is the unchanged §10.3 description of the feedback fields (lines 15–19), identical to R2.
- **Reasons based on ratings:** none. Neither file says why anything changed or did not change in terms of panel answers.
- **Study design (N5):** none beyond R2. No criteria, no sentinels, no stability rule.
- **Number of rounds, or that this is the last round:** none. «раунд 1» and «раунд 2» name past rounds only; «R3» appears only in the sample's `instrument_id` and `round`, which repeat the instrument's own `round` field. Nothing says or implies that no further round follows.
- **N1:** no evaluative stem. **N4:** no author, thesis, institution or literature. **N6, N9:** not applicable (no system description changed, no number added). **N8:** no new term.
- **N10:** «» quotes, ’ and «–» are used correctly; no straight quote, straight apostrophe or spaced hyphen in `changes.md` or the changed lines.

## 2. Item texts (R2 → R3)

Checked by script over the two banks:
- R3 has 16 items in 7 blocks (P1 2, P2 2, P3 3, P4 2, P5 3, P6 2, P7 2), all Track A. **Every R3 item exists in R2**; there are **no new items**, and the R2 bank order is kept (the R3 order is the R2 order restricted to these IDs). Proposal-level fields (`title`, `packet_file`, `track`) are unchanged; `master_seed` is unchanged; `bank_version` is `R3`.
- **`text`, `packet_refs` and `images` are byte-for-byte equal** to R2 for all 16 items (UTF-8 byte comparison of `text`; JSON comparison of the lists). Internal fields `claims`, `spec_ids`, `parent_id` are also unchanged.
- **Two public fields differ, by design (A-16):** the eleven items first rated in R2 (three revised, eight new) change `origin` from `revised`/`new` to `initial`, and `change_note` from text to `null`. This follows §10.3 («carried (same version)»: no change note) and A-16. The other five items had `origin: initial` and `change_note: null` in R2 already.
- **Feedback source for these eleven items:** `feedback.py` (line 165) uses the item's own ID for `origin: initial` and the parent only for `origin: revised`, and it raises an error if no previous rating exists. So a carried `v2` item receives its own R2 statistics, comments and own previous answer, not its parent's R1 data. This matches §10.3.
- Uniformity of public fields across the 16 items: every item cites exactly one anchor in its own proposal file, `images` is empty, `change_note` is `null`, `origin` is `initial`; word counts range 11–26. No public field separates any item from the rest.

## 3. Findings

No blocker and no major finding.

| # | Sev. | Where | Finding | Suggested fix |
|---|---|---|---|---|
| m-1 | Minor | Item IDs (N7, singling out) | R3 shows IDs of three forms side by side: plain (`P<k>.<n>`), revised (`…v2`) and new (`P<k>.N<j>`). In five of the seven blocks exactly one item has a plain number; in the other two blocks none has. The ID form is the only public trace of an item's history. Because plain numbering occurs in most blocks and no text explains what the suffixes mean in R3, it does not single out one item or one block, and panelists are not told what decides which items appear. The ID format is frozen (§5.4, A1 §2) and changing an ID would break lineage. The run log already records an ID-pattern cue under A-21. | No change. Keep the A-21 disclosure in `app:delphi`. Do not add any explanation of ID suffixes to the R3 instructions, since it would draw attention to them. |
| m-2 | Minor | Instrument composition (N5) | The R3 instrument holds 16 items instead of 52, and the instructions do not say why. A panelist may infer that the omitted items were settled. No R3 text states this, and the composition is mandated by §10.5. Any sentence explaining the selection would itself describe the design and status (N5). | No change. Do not add an explanation of the reduced item set to `00-instructions.md` or `changes.md`. |
| m-3 | Minor | `00-instructions.md` line 7 (unchanged since R1): «Більшість тверджень відповідає матеріалам пакета; деякі описують варіанти, яких у пакеті немає.» | The sentence is unchanged and accurate. With 16 items, each item gets more attention, but the sentence names no item, and every R3 item cites a packet anchor, so `packet_refs` cannot be used to sort items into «in the packet» and «not in the packet». | No change. Editing the line would be a change outside A-17/A-19 (conditional deviation C-5) and would itself make the sentence more salient. |
| m-4 | Minor | `origin`/`change_note` of the eleven items first rated in R2; instructions line 19 | These items now read `origin: initial`, which line 19 glosses as «твердження без змін». That is accurate relative to R2, and their feedback and own previous answers come from R2 (section 2). A panelist who notices a `v2` or `N` ID labelled `initial` could find the label odd, but the label is uniform across all 16 items, so it singles out nothing. | No change to the text. Optional check for the main session after building the instruments (this reviewer may not open them): for one carried `v2` item and one carried `N` item, confirm that `feedback.stats.n` equals the number of valid R2 responses and that `own_previous` is the panelist's R2 answer. |
| m-5 | Minor | `changes.md` (R3) and the R1 markers | Six proposal files still carry «[змінено після раунду 1]» markers, while the list of R1 changes (CH-R1-01…07) is no longer in `changes.md`. The marked passages are complete and the new sentence in `changes.md` and line 20 explain that the markers refer to round 1. The sentence «Після раунду 2 файли пропозицій і файл 01-context.md не змінювалися» is a neutral, true statement required by A-20; it gives no reason based on panel answers. | No change (A-20 fixes this form). |

**Singling out (task check 4):** no R3 text (instructions, `changes.md`, item fields) names, counts, orders or describes a particular item or group of items. The only per-item variation visible to panelists is the item text, its single anchor and its ID; for IDs, see m-1.

## 4. Verdict

**Ready to freeze: 0 blockers, 0 majors, 5 minors (m-1…m-5), none of which requires a text change.**

- CH-R2-01 is material (instructions only), affects no item, and is faithful to its CSV row, to A-19 and to A-20.
- The changed passages and `changes.md` leak no item or proposal status, no statistics, no rating-based reason, no study design and neither the number of rounds nor that R3 is the last round.
- All 16 R3 items exist in R2 with byte-identical `text`, `packet_refs` and `images`; there are no new items; the only differences in public fields are the A-16 relabelling of `origin` and `change_note`.
- `01-context.md` and all seven proposal files are byte-identical to R2.
- Remaining main-session steps before the freeze (outside this review): lint with `--key` under A-21, and the optional instrument spot check in m-4.

## Fixes applied

2026-12-01 (main session): no text changes. The review found no blocker and no major finding; for each of the five minor findings (m-1…m-5) the recommended fix is «no change», and none was applied. The lint with `--key` (A-21) was run in Task 8: 5 errors, all of the kinds A-21 accepts by construction (`sentinel-position` 3, `sentinel-length` 2), and the same 39 `uncited-anchor` warnings as without the key. The m-4 spot check (one carried v2 item and one N item: `feedback.stats.n` equals the number of valid R2 responses, `own_previous` is the R2 answer) is done in Task 10, after the instruments are built. Packet, bank and map are unchanged since Task 8 (packet_sha256 9086762a…).
