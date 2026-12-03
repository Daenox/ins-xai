# State: review of Delphi R2 tooling (read-only reviewer) — DONE

Goal: independent correctness review of Delphi R2 tooling (diff vs 5f92c17 + working tree):
record_round.py, qual.py, feedback.py, analyze.py, report_tex.py and their tests.
Spec: docs/plans/2026-11-30-delphi-r2.md Tasks 1,3,4; delphi-protocol.md §10; A1.
Read-only; only this file is written. Scratch reproductions in the session scratchpad (tmp only).

## Done
- full suite: 922 passed, 11 skipped, 5 deselected (116 s)
- read all diffs; in-memory analyze.compute: R1-stats.json byte-identical; summary differs (new keys, expected)
- batch_spawn_records on R1 reproduces manifest records except seed (now filled); agent hashes match
- reproductions via test helpers (freeze_ready etc.) under scratchpad

## Findings (ranked)
1. CONFIRMED qual.py:730 _check_groups_file: freeze passes with unfinalized groups ("candidate") and with
   a hand-set not_selected_cap below the cap; lot/cap selection never re-verified.
2. CONFIRMED qual.py:636 changes_md_problems only parses "- CH-..." lines -> 80-word check vacuous otherwise.
3. CONFIRMED qual.py:825 rule (a) only rejects "consensus"; rejection/not_classified/missing stats pass;
   test uses non-existent status "no_consensus".
4. CONFIRMED qual.py:944 + build_packet file-level token: [editorial] row with affected "P3.md" swallows a
   substantive hunk -> no version required, freeze OK.
5. PLAUSIBLE qual.py:430 decline silently dropped when new_ids string changes.
6. CONFIRMED analyze.py:320 open_after_last_round = all 41 items when only R1 (final_status single_round).
7. PLAUSIBLE qual.py:827 rule (a) triggers not restricted to the parent item/proposal.
8. PLAUSIBLE next-bank R2->R3 would carry every item (not only open ones + sentinels).
No problems found: R1-stats invariance, audit-failed skipping, track filter, record regeneration, determinism.

## Next steps
- none (report handed back)
