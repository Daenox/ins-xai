# writer-intro — state

Status: DONE (2026-12-01) — handed over to the main session; nothing committed.

## Task (as given)
Write the Вступ, `my_thesis/chapters/intro.tex` (replace the stub). sections.yaml id `intro`: 1310–1570 words (aim lower half), ≥12 unique cites, required keys kharchenko2026, kharchenko2026b, kmu898-2020, mon-letter-2026, law4742, khosravi2022, turpin2023, euaiact2024, bastani2025; 14 components in order; refs only app:publications and app:ai-use; forbidden phrases.
Specifics: Delphi wording «симульована (на основі великих мовних моделей) дельфійська експертиза» at first mention, still running (3rd round planned), no round count/results/P-numbers; self-reuse statement (A, B) with where cited; component 13 GENERATED from AI-use log via a new renderer in `scripts/thesis/gen_appendices.py` (test-first in `scripts/tests/test_gen_appendices.py`) → `my_thesis/generated/ai_use_intro.tex`, `\input` in intro; component 14 final wording with class counters; numbers only from macros; style guide.
Do not commit; do not touch shared files except the generator; build only in scratch copy.

## Reading list
- [x] docs/plans/2026-11-30-writer-brief-ch2-ch3.md
- [x] sections.yaml intro entry + global forbidden phrases
- [x] style-guide.md, glossary.md §1
- [x] thesis-framing.md (all), decisions.md (all)
- [x] ai-policy-requirements.md
- [x] ch1/ch2 conclusions; ch3 conclusions, s3-3 and ВИСНОВКИ are still stubs
- [x] gen_appendices.py + test_gen_appendices.py; check_thesis meta.check_ai, sources.check_selfreuse, text_checks numbers
- [x] macros.tex (\TestCount, \Content*, \GapSources, \AiLog*)
- [ ] chapters s1-x, s2-x, s3-1, s3-2 (skim for consistency)

## Findings (costly to rediscover)
- A/B cited in: s1-1 (l.72–75), s2-1 (l.88–89), s3-1 (l.45), app-curriculum (l.188, 191), app-publications (abstracts, first pages). reuse_flag: intro, s1-1, s2-1, s3-1.
- check C13 needs run-in leads exactly `\textbf{Публікації.}`, `\textbf{Особистий внесок здобувача.}`, `\textbf{Використання власних раніше опублікованих результатів.}`.
- Intro may \ref only app:publications and app:ai-use (order!) → app:curriculum is described without \ref.
- Literal-number check (C05) scans only intro.tex itself, not \input files; generated paragraph may hold log counts.
- B p.16 (kharchenko2026b#24): SS «supervised…, verified the data extraction, contributed to manuscript revision»; D10 omits verification → write D10, flag to main.
- D1 «supervisor-approved» AI drafting: no separate confirmation found → flag.
- Log (2026-12-01): 221 entries, 71 files; models claude-opus/sonnet/haiku-5-5; review: pending 102, author 1, data 78, session 40. Unmapped kinds in KINDS: delphi-revisions, text-edit, delphi-inputs, notes.
- kdpu-ai2026 rows: #5 п.6.6 (not author), #6 п.7.1 (declare), #7 п.7.3 (form). law4742: #1 ч.4, #2 ч.6, #3 ч.5, #4 ч.2.

## Done
- Generator (TDD): tests added to `scripts/tests/test_gen_appendices.py` (OUTPUTS + header test updated; 8 new tests test_ai_intro_*/test_render_ai_intro_deterministic); red (10 failed) → implemented `model_tiers`, `_ua_and`, `render_ai_intro`, OUTPUTS["ai_intro"]="ai_use_intro.tex", build_outputs → green (36 passed).
- Wrote ONLY `my_thesis/generated/ai_use_intro.tex` (136 words, real log: 221 entries, 1 author-approved). `ai_use_appendix.tex` is stale (log grew) — left for the main session: `python scripts/thesis/gen_appendices.py`.
- Coordinator (after usage-limit break): generator committed in e4d14ae; ab8641a changed `render_ai_use` (ends with `\kdpusignature`, D32) — do NOT touch that part; ai_use_intro.tex regenerated (222 entries). If the generator is edited again, run the full test_gen_appendices.py (37 passed after ab8641a).
- Generator change 2 (after e4d14ae/ab8641a): the run-in lead «Використання технологій штучного інтелекту.» moved OUT of the generated file into intro.tex (check_structure reads only intro.tex for component order); generated file has no blank line. Test updated (red → green, 37 passed). Regenerated ONLY ai_use_intro.tex (132 words). render_ai_use untouched.
- Draft 1 of intro.tex written (all 14 components; lead of 13 in intro.tex + \input). Word counter: scratchpad/tools-intro/wc.py (detex of intro + generated, per lead). Draft 1: 1643 → trimmed to 1534 words. Next: scratch build, page span, then decide further cuts (target ≤ ~1440).
- Decisions: abbreviations ШІ, МОН, ІНС, LLM, XAI expanded at first use in the Вступ (glossary §1.1 rule 1); HTML/CSS expanded descriptively («мови гіпертекстової розмітки HTML і каскадних таблиць стилів CSS»); BKT not used (full term). Synthetic-learner label placed in «Матеріал». app:curriculum named by title, not \ref (appendix order). Structure paragraph: «с.», «рис.», «табл.» abbreviations to avoid agreement; \kdpuplural for chapters/sources/appendices.
- Draft 2: trimmed to ~1420 words; novelty and practical significance as run-in paragraphs (lists cost lines); novelty base cites without postnotes; generator sentence shortened («з моделлю й станом перевірки»; 37 passed; ai_use_intro.tex regenerated, 129 words). Scratch build exit 0, 0 undefined; Вступ = PDF/printed pp. 11–16 (6 pages).
- Topic titles in curriculum.json: «Змінні, введення і виведення», «Розгалуження», «Повторення», «Опрацювання списків». No LICENSE in Project/ → do not write «відкритий вихідний код».

- Final: 1420 prose words (wc.py, incl. generated 129 + lead); 27 unique cites, all 9 required keys; every \cite line has % src. Scratch build exit 0, no undefined refs/cites, no overfull, no missing chars; Вступ pp. 11–16 (6 pages). check_thesis --mode draft --section intro: exit 0, 0 fail; C10 5 unknown words (пед, проф, ст, семеріков, семерікову) → whitelist candidates.
- AI-use log: 2 lines in docs/logs/ai-use/writer-intro.jsonl (kind code; kind text), review pending. These lines make ai_use_intro.tex counts stale → main session regenerates.
- Renders: scratchpad/render-intro/intro-p011.png … intro-p016.png (60 dpi).
- Full suite `pytest scripts/tests -m "not network"`: first run (-x) hit a transient failure in test_delphi_qual (Delphi files being edited concurrently by delphi-r3); second full run: 1052 passed, 13 skipped, 5 deselected. test_gen_appendices: 37 passed.
- Last edit: «Інструктивно-методичні рекомендації» (exact document name) in Актуальність and Матеріал; rebuilt: still pp. 11–16, check 0 fail.

## Next steps
- None (hand-over to main session). Open questions for main: D10 vs B p.16 wording; D1 «за погодженням із науковим керівником» confirmation; § 3.13 wording of «Внесок інших осіб».
