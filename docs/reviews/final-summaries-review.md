# Review of the final summaries (Task 20, review-final-summaries)

Reviewer: read-only review agent, 2026-12-02. Scope: `my_thesis/front/abstract-uk.tex`, `my_thesis/front/abstract-en.tex` (the version with `\thesistitleen`, D50), `my_thesis/chapters/conclusions.tex`. For consistency I also read the Вступ, the conclusions to chapters 1–3, 3.3, the four macro files, `thesisdata.tex`, the specs listed in the task, and `materials/delphi/analysis/track-A-summary.json`.

**How the fixes were tested.** I applied every proposed replacement below to a copy of `my_thesis/` in the scratchpad (`…/scratchpad/th/my_thesis`) and ran a full latexmk build there. Nothing in the repository was rebuilt. Result: 221 pp., 0 overfull boxes. The анотація is on p. 3 only, with its keywords. The abstract is on p. 4. The conclusions to chapter 3 stay on one page (p. 85). The ВИСНОВКИ are on pp. 86–88 (3 pages) and use the one spare line. A fast partial build (front matter plus ВИСНОВКИ) confirmed the same layout for the nits F9–F10. Word counts are taken from the PDF text layer, macros expanded. Body only, per D49.

## Verdicts

- **Анотація:** must be fixed. In the current PDF it spills onto a second page: the keywords sit alone on p. 4 (aux: `sec:abstract-uk` p. 3, `sec:abstract-en` p. 5). Its content is faithful to the thesis, and its numbers all come from macros and match the other texts. Smaller problems: nested parentheses, «учасники … (моделі …)», and «оцінили 7 пропозицій, крім P8». F1 fixes the overflow and the wording together, and saves one line.
- **Abstract (EN):** faithful in substance but needs edits. The «(0 failed)» note hides the two skipped tests. The text says «agents (Claude models …)» and «rated 7 proposals, not P8». Its practical-significance sentence says more than the Ukrainian, the novelty wording is weaker than the Ukrainian, and the aim sentence is awkward. It also needs to follow the methods change made in F1. With the fixes the body is 235 words (limit 250) and still fits on one page.
- **ВИСНОВКИ:** good. Item n answers task n (all 8), and the text stays within the claims ledger: nothing on learning gains, and the simulated panel is always labelled. The numbers all come from the same macros as in the Вступ, 3.3 and the chapter conclusions. Item 8 has two substantive slips:
  - it presents P4 as not «підтримана» because of the new student-model item, whereas the cause is the prior parameters and the mastery threshold (F2);
  - it compares a whole-panel conformity index with a control computed on the four retest panelists (F3).
  The fixes add no words (730) and keep 3 pages.
- **Висновки до розділу 3:** the same two slips as in item 8. The fixes are length-neutral, and the section stays one page.

## Findings (most severe first)

### F1 (must-fix): the анотація takes two pages (keywords on p. 4)
- **Where:** `my_thesis/front/abstract-uk.tex`, the body paragraph (ll. 14–22), as rendered.
- **Problem:** `sections.yaml` (abstract-uk: `pages: {min: 1, max: 1}`) and framing §3.16 both require one page. The writer's last build fitted with 178 words. The later addition of «аналіз джерел» (D49) added one printed line, so the three-line keyword paragraph moved to p. 4. The ABSTRACT and every later page are shifted by one.
- **Not a fix:** `\looseness=-1` on the body paragraph is a layout-only alternative, but I tested it and it does not shorten the paragraph.
- **Proposed replacement:** four string replacements, all in `abstract-uk.tex`. Tested: the анотація fits on p. 3 with its keywords. Body 180 → 176 words (−4). That is below the soft 180 minimum (D49), which you allowed.
  1. Methods. This saves length, keeps «аналіз джерел», and matches the Вступ («моделювання, зокрема баєсівське відстеження знань»).
     - old: `багатокритеріальне оцінювання, баєсівське відстеження знань, симуляція,`
     - new: `багатокритеріальне оцінювання, моделювання, симуляція,`
     - Δ −2 words.
  2. A bare number in parentheses after a noun is awkward.
     - old: `у симуляції із синтетичними учнями (\SimLearners) відтворено`
     - new: `у симуляції з \SimLearners{} синтетичними учнями відтворено`
     - Δ 0.
  3. Removes the nested parentheses and the «participants = models» reading. Keeps the wording «моделі Claude трьох рівнів (tiers) одного постачальника» that protocol §0.2 requires.
     - old: `Учасники симульованої панелі (моделі Claude трьох рівнів (tiers) одного постачальника) оцінили`
     - new: `Учасники симульованої панелі на основі моделей Claude трьох рівнів (tiers) одного постачальника оцінили`
     - Δ +2.
  4. The line-saving cut. The non-claim about people moves into the limitation sentence, which now also names human experts. The §14.2 / C11 content stays: the result is a preliminary plausibility check, and no human experts took part.
     - old: `, що є попередньою перевіркою правдоподібності проєктних рішень і не замінює оцінювання за участю людей.` → new: `, що є лише попередньою перевіркою правдоподібності проєктних рішень.`
     - old: `Учні участі не брали,` → new: `Учні й люди-експерти участі не брали,`
     - Δ −6 +2.
- **Note:** if you prefer to keep «баєсівське відстеження знань», the page needs another cut of about the same length (about 20 characters). Without it, replacements 2–4 alone did not fit in my test with replacement 1 left out. That test was an earlier variant, but the arithmetic is the same.
- **Also:** C12 or the page map apparently did not fail on this. The section budget for abstract-uk is max 1 page. It is worth checking why the check did not catch it.

### F2 (should-fix): wrong cause given for P4 not being «підтримана»
- **Where:**
  - `my_thesis/chapters/conclusions.tex:92`;
  - `my_thesis/chapters/ch3/conclusions.tex:58`.
- **Problem:** in both texts, «тож пропозиція P4 не є «підтриманою»» follows the clause about the new student-model item (P4.N1). In the ВИСНОВКИ it comes directly after that clause. This reads as if P4.N1's instability were the cause. The data say otherwise:
  - `track-A-summary.json` → `secondary.proposals.P4`: `items_final 7, consensus_final 5, share_final 0.714 < 0.75, supported false`;
  - P4.N1 is counted as having consensus in its final round (`status_by_round R2/R3: consensus`);
  - so P4 fails the rule only because P4.2 and P4.4 have no consensus.
  3.3:41 gets it right: «тож для P4.2 і P4.4 припущення не справдилося, а пропозиція P4 не є «підтриманою»».
- **Fix in the ВИСНОВКИ** (l. 92). Δ +1 word, offset in F3:
  - old: `(«стабільна відсутність консенсусу»); новий пункт моделі учня мав консенсус в обох раундах, але отримав статус «нестабільно після трьох раундів», тож пропозиція P4 не є «підтриманою».`
  - new: `(«стабільна відсутність консенсусу»), тож пропозиція P4 не є «підтриманою»; новий пункт моделі учня мав консенсус в обох своїх раундах, але отримав статус «нестабільно після трьох раундів».`
  - «своїх» matches 3.3:17. The item existed only in R2 and R3.
- **Fix in chapter 3** (l. 58). Δ 0:
  - old: `«стабільна відсутність консенсусу», а новий пункт моделі учня~– «нестабільно після трьох раундів», тож пропозиція P4 не є «підтриманою».`
  - new: `«стабільна відсутність консенсусу», тож пропозиція P4 не є «підтриманою», а новий пункт моделі учня~– «нестабільно після трьох раундів».`
- **Check 3, clause (в) and P4.N1:** with F2 applied, the ВИСНОВКИ say that clause (в) failed only for P4.2 and P4.4, and that P4.N1 had consensus but is «нестабільно після трьох раундів». That matches 3.3. The conclusions to chapter 3 do not mention P4.N1's consensus, which is acceptable for a short summary and does not contradict 3.3. The abstracts give only the R1 and final-round counts: X of Y and Z of W, where the macros print 38/41 and 47/49. That is consistent but does not name the items without consensus, which is acceptable in an abstract.

### F3 (should-fix): the conformity comparison mixes two populations
- **Where:**
  - `my_thesis/chapters/conclusions.tex:93` («індекс конформності всієї панелі … \delphiAnalysisATrackConformityIndex{}, а без нього~– \delphiAnalysisATrackConformityControlIndex{}»);
  - `my_thesis/chapters/ch3/conclusions.tex:59` (the same comparison, «панелі»).
- **Problem:**
  - `\delphiAnalysisATrackConformityIndex` (0,58) is computed for the whole panel, R1→R2: 19 changes out of 456 pairs.
  - `\delphiAnalysisATrackConformityControlIndex` (0,00) is computed only for the four retest panelists, R1→R1-RT: 15 out of 164.
  - Protocol §11.7(b) says the feedback effect is the difference between the retest panelists' R1→RT and *their* R1→R2. That is `\delphiAnalysisATrackConformityRetestIndex` (1,00).
  - 3.3:30 reports all three values correctly. The summaries compare across populations, and «всієї панелі» in the ВИСНОВКИ makes the mismatch explicit.
- **Fix in the ВИСНОВКИ** (l. 93). It also clarifies «прогноз учня»: in this thesis that phrase can be read as the student model's prediction, while 3.3:16 calls the item «письмовий прогноз перед поясненням». It also drops the jargon «трек Б» (l. 90): D43 only requires «не оцінювалася», and 3.2/3.3 give the reason.
  - old: `не оцінювалася, бо трек Б не проведено.` → new: `не оцінювалася.` (Δ −4)
  - old: `Переглянутий пункт про прогноз учня має` → new: `Переглянутий пункт про письмовий прогноз перед поясненням має` (Δ +2)
  - old: `індекс конформності всієї панелі (додатковий аналіз) після зворотного зв’язку становив \delphiAnalysisATrackConformityIndex{}, а без нього` → new: `індекс конформності учасників повторного оцінювання (додатковий аналіз) після зворотного зв’язку становив \delphiAnalysisATrackConformityRetestIndex{}, а без нього` (Δ +1)
  - Net for F2 + F3 in the ВИСНОВКИ: 0 words. Tested: 3 pages, the last one full.
- **Fix in chapter 3** (l. 59 and l. 56). Net Δ −2 words. Tested: still one page.
  - old: `не оцінювалася, бо трек Б не проведено.` → new: `не оцінювалася.`
  - old: `індекс конформності панелі (додатковий аналіз) після зворотного зв’язку становив \delphiAnalysisATrackConformityIndex{}` → new: `індекс конформності учасників повторного оцінювання (додатковий аналіз) після зворотного зв’язку становив \delphiAnalysisATrackConformityRetestIndex{}`
  - Optional, not built: `про прогноз учня` → `про письмовий прогноз` (+1 word).

### F4 (should-fix): the EN test count hides the skipped tests
- **Where:** `my_thesis/front/abstract-en.tex:19`.
- **Problem:** «passed 518 of 520 tests (0 failed)» leaves the reader asking about the other two. They were skipped: `\TestsProjectSkipped` = 2, the browser end-to-end tests that are run separately.
- **Fix:** `tests (\TestsProjectFailed{} failed).` → `tests (\TestsProjectSkipped{} skipped, \TestsProjectFailed{} failed).` (Δ +1).
- **Ukrainian side:** «пройшов 518 із 520 тестів» has the same ambiguity, but there is no room on the page. This is accepted as a nit. If a later cut frees space, add «(\TestsProjectSkipped{} пропущено)».

### F5 (should-fix): the EN panel sentence
- **Where:** `abstract-en.tex:20`.
- **Problem:** «agents (Claude models of three tiers from one vendor)» equates agents with models, and «rated 7 proposals, not P8» is unidiomatic.
- **Fix:**
  - old: `agents (Claude models of three tiers from one vendor) rated \delphiAnalysisATrackProposalCount{} proposals, not P8;`
  - new: `agents based on Claude models of three tiers from one vendor rated \delphiAnalysisATrackProposalCount{} proposals (P8 was not rated);`
  - Δ +4.

### F6 (should-fix): EN wording that does not match the Ukrainian
All on `abstract-en.tex`; each is a string replacement:
- **l. 16, aim.** The current sentence separates its objects awkwardly and drops «intelligent» (UA: ІНС).
  - old: `The aim is to develop, and preliminarily evaluate, a tutoring system with explainable decisions for teaching computer science in grades seven to nine and a methodology for its use.`
  - new: `The aim is to develop an intelligent tutoring system with explainable decisions for teaching computer science in grades seven to nine and a methodology for its use, and to evaluate them preliminarily.`
  - Δ +3.
- **l. 17, methods.** Needed for parity with F1.1, because both texts must list the same methods.
  - old: `multi-criteria assessment, Bayesian knowledge tracing, a simulation` → new: `multi-criteria assessment, modelling, a simulation`
  - Δ −2.
- **l. 18.** The UA says that a model and a methodology «спроєктовано» (were designed). The EN states as fact that «explanations replay the computation of each decision». «Each decision» is also too broad, because E5 replies are grounded, not replayed.
  - old: `In the explanation model based on explainable artificial intelligence (XAI), explanations replay the computation of each decision, and the LLM tutor's replies are grounded and labelled; the methodology treats explanations as objects of learning.`
  - new: `Using explainable artificial intelligence (XAI), an explanation model whose explanations replay the computation of decisions and a methodology that treats explanations as objects of learning were designed; the LLM tutor's replies are grounded and labelled.`
  - Δ +1.
- **l. 21.** The UA says «проєктних рішень».
  - old: `plausibility check of the designs,` → new: `plausibility check of the design decisions,` (Δ +1)
- **l. 22, novelty.** UA: «засади симульованої дельфійської експертизи». «Method» is weaker and not the same claim.
  - old: `the explanation model and the simulated Delphi method are developed further.` → new: `the explanation model and the foundations of the simulated Delphi study are developed further.` (Δ +3)
- **l. 23, practical significance.** The EN adds lesson scenarios and «can use». The UA says «Прототип призначено для вчителів інформатики». Align the EN rather than lengthen the full UA page.
  - old: `Teachers can use the prototype and lesson scenarios.` → new: `The prototype is intended for computer science teachers.` (Δ +1)
- **l. 24.** Parity with F1.4.
  - old: `No pupils took part,` → new: `No pupils or human experts took part,` (Δ +3)
- **Total:** F4–F6 take the EN body from 220 to 235 words. Tested: one page (p. 4), keywords included.

### F7 (should-fix): differences between the abstracts that remain after the fixes, and whether they matter
- **Panel size:** given in the EN only (`\delphiRecordsPanelSize`). Harmless. It is a fact stated in 3.3, and the UA lacks room.
- **Simulation replay percentage:** given in the UA only (`\SimReplayEq`). Harmless. Decimal macros print a comma, so they cannot go into the English. The EN keeps the learner count.
- **Skipped/failed tests:** in the EN only, after F4. Harmless. It is extra precision, not a stronger claim.
- **Delphi non-claim about people:** after F1 the UA says it in the limitation sentence, while the EN keeps a separate sentence («not a substitute for evaluation with people»). The content is the same.
- **English specialty name:** omitted by the author's decision. No action.
- **Title:** the EN title (D50) writes «grades 7–9» while the body writes «grades seven to nine» (C05 allows digits only before «клас»). Acceptable.

### F8 (nit): «P8» is unexplained in both abstracts
A reader of an abstract cannot know what P8 is. The UA has no room. If space ever allows, the EN could write «(the implemented explanation texts and interface were not rated)». No change proposed.

### F9 (nit): «школярам» is a term the glossary says to avoid
- **Where:**
  - `my_thesis/chapters/conclusions.tex:71`;
  - `my_thesis/chapters/ch1/conclusions.tex:21`.
- **Rule:** glossary l. 104, «учні 7–9 класів, учень», says to avoid «школярі». The Вступ (l. 24) says «учням шкільного віку».
- **Fix:** old `свої рішення школярам чи` → new `свої рішення учням чи` (Δ 0; tested in the ВИСНОВКИ).

### F10 (nit): «складені правилами»
- **Where:**
  - `my_thesis/chapters/conclusions.tex:86` (item 7);
  - `my_thesis/chapters/ch3/conclusions.tex:52`.
- **Problem:** rules do not «compose». The E5 label in the system is «сформовано правилами».
- **Fix in the ВИСНОВКИ:** old `відрізняють складені правилами від згенерованих ШІ` → new `відрізняють сформовані правилами від згенерованих ШІ` (Δ 0; tested).
- **Fix in chapter 3:** old `відрізняють складені правилами від згенерованих,` → new `відрізняють сформовані правилами від згенерованих ШІ,` (+1 word, not built).

### F11 (nit): wording left unchanged because there is no room or the gain is small
- **ВИСНОВКИ item 6** (l. 84): «пункт (б)~– лише з імітованими відповідями». C4's qualifier is «у тестах з імітованими відповідями моделі». The meaning is the same, so no change.
- **ВИСНОВКИ item 8** (l. 94): the colon gives reasons («персони не представляють…, оцінки не є незалежними») that explain «не думка людей-експертів» but not «не доказ навчального ефекту». Acceptable.
- **Item 1** does not restate the finding on novices' difficulties (ch1 concl: «описано переважно на студентах»). It is optional and there is no room.
- **UA abstract:** «відтворено 100,0% записів стану» is vague without «повторне обчислення». There is no room.
- **UA abstract:** «Засобами XAI спроєктовано модель пояснень, що відтворюють обчислення рішень» covers E5 too broadly. The following clause, «відповіді LLM-тьютора заземлено й марковано», marks the distinction. Acceptable.

## Checked and found consistent

- **Check 1, item n ↔ task n:** items 1–8 open with the task's verb in the past tense and keep its scope: Проаналізовано / Схарактеризовано / Систематизовано… сформульовано / Обґрунтовано… обрано / Спроєктовано / Розроблено… перевірено / Розроблено методику / Здійснено. Item 8 also covers «межі обґрунтованості» in its last sentence. There are no new facts and no claims beyond C1–C11:
  - E1–E4 are «вірні за побудовою, тобто відтворюють обчислення» (C1, glossary);
  - E3 is exact only within the student model (C2);
  - E5 is grounded and labelled, never «вірні» (C4);
  - C8 is worded as allowed;
  - the methodology is «розроблено» with no effect claimed (C10).
  The limitations paragraph and the recommendations follow `after_items`.
- **Check 2, numbers.** All numbers in the Вступ, both abstracts, 3.3, the chapter conclusions and the ВИСНОВКИ come from the same macros and mean the same quantity:
  - `\TestCount` = `\TestsProjectCollected` = 520; passed 518, skipped 2, failed 0;
  - `\SimLearners` 200; `\SimReplayEq`, `\SimCfAccuracy`, `\SimContrastiveOk` 100,0; `\SimTextViolations` 0 (chapter 2 only);
  - `\GapSources` 353 (Вступ, chapter 1, ВИСНОВКИ);
  - `\ContentConcepts/Topics/Tasks/Misconceptions` 11/4/55/13 (chapter 2, ВИСНОВКИ);
  - `\delphiRecordsPanelSize` 12;
  - `\delphiAnalysisATrackProposalCount` 7;
  - R1 38 of 41, final 47 of 49 (all five texts);
  - conformity macros as in F3.
  I cross-checked the Delphi counts against `track-A-summary.json`:
  - R1: 41 = 5+6+6+6+6+7+5;
  - final: 49 = 7+7+8+7+7+7+6;
  - P4 support: 5/7.
  There are no literal digits in the summary sections apart from allowlisted designations (7–9 класи, RQ-01–RQ-13, E0–E5, K1–K7, P4, P8) and the EN title. No dot-digit IDs (P4.2 style) appear in the summaries.
- **Required Delphi wordings:** «симульована (на основі великих мовних моделей) дельфійська експертиза» at first mention in the UA abstract; «учасники симульованої панелі»; «моделі Claude трьох рівнів (tiers) одного постачальника»; «досягнуто консенсусу доцільності за попередньо зареєстрованими критеріями»; «попередня перевірка правдоподібності проєктних рішень». The §8.2 sentence («… а не думка людей-експертів і не доказ навчального ефекту») appears in the ВИСНОВКИ, and also in 3.3:40.
- **No overclaiming in any of the texts:**
  - the panel is never called experts;
  - the tiers are never called model families;
  - FP-01…FP-26 phrases: none found;
  - P8 is reported as «не оцінювалася» (D43; C11 qualifier).
  The system name «ІНС з XAI» is used per D45.
- **Typography:** «» quotes, `~–` dashes, the ’ apostrophe and decimal commas through macros are correct in all three files. The EN uses “ ” quotes, which is correct for English.
- **Keywords:** 7 in each abstract, matching framing §3.16.
- **The Вступ робоче припущення (а), (б), (в)** matches ВИСНОВКИ items 6 and 8 and 3.3:41.

## Page numbers after the fixes

Once F1 is applied, the PDF returns to the intended pages:
- abstract on p. 4;
- conclusions to chapter 3 on p. 85;
- ВИСНОВКИ on pp. 86–88.

The current committed PDF has them one page later. State notes and check outputs that cite «pp. 87–89» will need updating after the rebuild.

The scratch copy with all the edits applied is `C:\Users\Daenox\AppData\Local\Temp\claude\b8c2531c7825f149\e11f8bfc-0872-47d7-bc0a-8a303ea28083\scratchpad\th\my_thesis\`. That directory holds the files `front\abstract-uk.tex`, `front\abstract-en.tex`, `chapters\conclusions.tex` and `chapters\ch3\conclusions.tex`, which can be diffed against the repository. The ch3 optional edits F3(optional) and F10(ch3) are not in it.
