# State — lit-norm (claude-opus-5-5, effort high) — DONE (2026-11-29)

**Task:** literature agent for clusters `norm-ua` (literature-plan § 5.2) and `reg-intl` (§ 5.3); brief `docs/plans/lit-agent-brief.md`.
FIRST DELIVERABLE: records + notes for kmu1556r2020, zakon2297, euaiact2024, gdpr2016, miao2023 (→ key `unesco2023`, see Findings), mon-letter-2026. Then the rest of both clusters (curriculum docs in materials/curriculum/ are read-only: copy files into materials/sources/<key>/).
No git writes (main session committed checkpoint 3cd18e8 incl. my sources so far). Search log: materials/searches/2026-11-28-norm.md. AI-use actor lit-norm. Report dir: docs/logs/verify_bib/<cluster>/.
Legal texts: current redaction from zakon.rada.gov.ua (pw_fetch) / EUR-Lex; record redaction date; AI Act = benchmark, not binding in Ukraine; Omnibus 2026/1744 dates only from official text. Registry errors: REPORT, never override.

Scratch: SCR = C:/Users/Daenox/AppData/Local/Temp/claude/b8c2531c7825f149/e11f8bfc-0872-47d7-bc0a-8a303ea28083/scratchpad
- SCR/tools/fixmeta.py `<sources>/<key> '<json patch>'` — rebuilds top-level meta.json files[] from disk (excl. meta.json, notes.md) and merges the patch.
- SCR/unesco/ced.pdf + ced.md = Cedefop mirror of UNESCO 386693eng.pdf (THE version to cite); miao.pdf = UCL draft (rejected).

## Done (2026-11-28/29)
- Snapshots fetched (no meta.json/notes yet at top level):
  - kmu1556r2020/{snapshot (print), card}: Розпорядження КМУ від 02.12.2020 № 1556-р; card «Стан: Чинний», «Редакція від 29.12.2021, підстава - 1787-2021-р» (поточна; 2 редакції); Урядовий кур'єр 18.12.2020 № 247.
  - zakon2297/{snapshot, card}: Закон № 2297-VI від 01.06.2010; card «Чинний», «Редакція від 14.06.2025, підстава - 4240-IX» (поточна; 28 редакцій); набрання чинності 01.01.2011; ВВР 2010 № 34 ст. 481.
  - euaiact2024/{snapshot = OJ 2024/1689 text, consolidated = 02024R1689-20260727 (no legal effect; for diff only), status = EUR-Lex ALL page «Current consolidated version: 27/07/2026»}.
  - euomnibus2026/snapshot: Regulation (EU) 2026/1744 of 8 July 2026, OJ L 2026/1744 of 24.7.2026, «Digital Omnibus on AI»; Art. 4: in force on the 3rd day after publication (= 27.7.2026).
  - gdpr2016/{snapshot = OJ text, status = «Current consolidated version: 04/05/2016»; corrigenda R(01) DE ET IT HU; R(02) all langs; R(03) other langs; corrigendum-R02 = OJ L 127 23.5.2018}.
- Search log written (17 entries).

## Findings (costly to rediscover)
- AI Act OJ line numbers in snapshot/text.txt: Art.6 ~1887; Art.13 2301; Art.14 2394; Art.50 3477; Art.86 4935; Art.113 5701; Annex III point 3 at 6113.
- Original Art. 113: applies from 2 Aug 2026; (a) Ch. I–II 2 Feb 2025; (b) Ch. III Sec. 4, Ch. V, VII, XII, Art. 78 from 2 Aug 2025; (c) Art. 6(1) 2 Aug 2027. Last sentence «binding in its entirety and directly applicable in all Member States».
- Omnibus 2026/1744 Art. 1 point (40) amends Art.113 para 3: (a) Ch. I–II 2 Feb 2025 except Art 5(1)(ba),(bb), 5(1a),(1b) from 2 Dec 2026; (c) Ch. III Sec. 1–3 (except 6(5)) from (i) 2 Dec 2027 for Annex III/Art 6(2), (ii) 2 Aug 2028 for Annex I/Art 6(1); new (d) Arts 102–110 from 27 July 2026. Point (39) amends Art.111: new para 4 — generative systems placed on market before 2 Aug 2026 comply with Art 50(2) by 2 Dec 2026. Point (20?) replaces Art 50(7) (codes of practice). Recital (40) explains the delay. Omnibus does NOT amend Arts 13, 14, 86, Annex III (amended: 1,2,4,4a new,5,6(1a-1c),10,11,17,28–30,40,42,43,50(7),56,58,63,64,69,70,72,75a–d,76,77,95,96,97,99,111,113, Annex I).
  → Application: Art 13/14 (Ch. III Sec. 2) for Annex III systems: 2 Dec 2027. Art 50 (Ch. IV): general date 2 Aug 2026 (50(2) transitional to 2 Dec 2026). Art 86 (Ch. IX): general date 2 Aug 2026 — but it concerns high-risk Annex III systems. Annex III(3) classification (Art 6(2), Ch. III Sec. 1): 2 Dec 2027.
- GDPR corrigendum R(02) changes recital 71 only in its 6th sentence (after «Such measure should not concern a child.») and Arts 37, 41–43 …; none of the quoted provisions (Art 5(1)(c), 8, 12(1), 13(2)(f), 22(1),(3), 25, rec. 38, 58, rec. 71 sentences 1–5) changed.
- UNESCO guidance: DOI 10.54675/EWZM9535 (Crossref: no authors, edited-book; OpenAlex: Miao F., Holmes W.). Title page names no author → key `unesco2023` (plan § 7.1 rule); main session must revert sections.yaml mapping `cand:unesco2023`→`miao2023`. Printed page = PDF page − 3 (checked on PDF p. 28 = «25»); verify per quoted page. Quotes: §2.4 «Unexplainable models» p.15; age limit «minimum threshold should be 13 years of age» PDF24; explainability/labelling of GenAI content PDF25; «Age appropriateness» institutions PDF26; 4.2 Protect human agency PDF27–28.
- make_bib.py does not emit `type`, full `date`, or journaltitle for @legal → ДСТУ form «Назва : Закон України від … № …» cannot render. Store extra meta fields (legal_type, date, number); report as G-3 issue; do not edit script.

## Progress log
- 2026-11-29: meta.json + notes DONE (quotes machine-checked with SCR/tools/qcheck.py): kmu1556r2020, zakon2297 (norm-ua); euaiact2024, euomnibus2026, gdpr2016 (reg-intl). AI Act Art 13/14/50(1-6)/86/Annex III(3) diffed OJ vs consolidated: identical. Art 86 = Ch. IX Sec. 4 'Remedies'. zakon2297 has no child provisions.

- 2026-11-29: FIRST DELIVERABLE DONE. unesco2023 (meta via DOI + Cedefop PDF file.pdf + text.md; notes 16 rows, pages checked with SCR/tools/pagecheck.py offset 3) and mon-letter-2026 (legal; file.pdf, text.md, excerpt-informatics/, osvita-page/; 18 rows; locators 'PDF с. N' — no printed numbers; excerpt pp1-6 = PDF 45-50). verify_bib: norm-ua 3/3 OK; reg-intl euaiact2024, euomnibus2026, gdpr2016 OK; unesco2023 FAIL first_author (OpenAlex 'miao' vs none) -> REPORT to main, no override.
- Tools: verify_bib takes repeated --key; run all keys of a cluster in ONE run (report file per date is overwritten).

- 2026-11-29: kmu898-2020 DONE (card: ред. 12.08.2026, basis 1000-2026-п; future 'остання редакція' 01.09.2031 basis 1810-2025-п not in force; snapshot/ + appendices/ copied from materials/curriculum/ds898; notes 14 rows incl. codes 9 ІФО 2.2.2-2, 2.1.1-1/-2, 2.1.2-2, 1.3.2-1; Дод.23 140–280 h 7–9). top1430-2026 DONE (scan date 17.08.2026; osvita body says 17 липня; pages/ kept only 001,002,012,019,035; file.ocr.pdf dropped to save space; notes 7 rows from images).
- sections.yaml now uses unesco2023 (coordinator commit 6625090).

- 2026-11-29: 6 model programmes DONE (type online, year 2023, authors from title pages, file.pdf + text.md; notes via SCR/tools/mp_notes.py; qcheck OK): ryvkind2023 (KEY CHANGE from rivkind2023: КМУ 55 transliteration), zavadskyi2023, morze2023, bondarenko2023, hromko2023, pasichnyk2023. NOTE: all 6 have identical titles -> report to main (check 2 duplicate titles?).

- 2026-11-29: law4742 DONE (card: набрання чинності 01.02.2026, введення в дію 31.07.2026, поточна ред. = прийняття 18.12.2025; future ред. 01.01.2027 basis 4946-IX; notes 7 rows ст. 8 ч. 1,2,4–7). kdpu-ai2026 DONE (file.pdf from common/, text.md; url empty — no public URL verified; notes 10 rows).
- Deletion of gdpr2016/corrigendum-R02/screenshot.png (and other screenshots) was INTENDED (size); nothing to restore.

- 2026-11-29: mon-ai2025 DONE (letter from osvita.od.gov.ua, e-sign stamp «МОН № 1/20386-25 від 29.09.2025»; annex 62 pp. from NAES eprint 742889 file 3 — version NOT confirmed as approved (contains 'актуальна станом на травень 2024' PDF pp. 34, 50); notes 8 rows; printed = PDF−1). verify_bib norm-ua: 14/14 OK.
- Remaining: reg-intl holmes2022 (DOI 10.1007/s40593-021-00239-1), ec2022 or unicef2021; then search-log update, make_bib x2, G-6, ai_log, final report.

## Next
5. Rest: kmu898-2020, top1430-2026, 6 model programmes, law4742, kdpu-ai2026, mon-ai2025 (search), reg-intl should items (holmes2022, ec2022/unicef2021).
6. verify_bib per cluster, make_bib, G-6 report, ai_log.

- 2026-11-29: holmes2022 (OA VoR, CC BY; printed = PDF+503; 7 rows) and ec2026 (NEW KEY, replaces ec2022: 2026 «Latest edition», DOI 10.2766/7967834 not in Crossref/OpenAlex/DataCite → local-files; 11 rows) DONE. accessed fixed to 2026-11-28 for keys fetched that day. verify_bib: norm-ua 14/14; reg-intl 5/6 (unesco2023 FAIL first_author — report, no override). make_bib: norm-ua.bib 14, reg-intl.bib 5.

## G-6 cluster report (2026-11-29)
**Stored 20** (norm-ua 14, reg-intl 6). **Verified 19** (unesco2023 fails only on first_author vs OpenAlex «Miao»; Crossref has no author; title page names none — main session decides on a `verification_override`).
Read in full: all 20 (laws/regulations: the cited articles in full + the rest skimmed, stated in each header). Abstract-only: 0.
Peer-reviewed: 1 (holmes2022). 2021–2026 (by record year): 16 (norm-ua 11: top1430-2026, mon-letter-2026, mon-ai2025, law4742, kdpu-ai2026, 6 model programmes; reg-intl 5: euaiact2024, euomnibus2026, unesco2023, holmes2022, ec2026); not recent 4: kmu1556r2020, zakon2297, kmu898-2020, gdpr2016. Ukrainian-language: 14 (all norm-ua). Ukrainian scholarly (REG-20): 0. XAI cluster: 0.
Bibs: my_thesis/bib/norm-ua.bib (14), reg-intl.bib (5; unesco2023 skipped until verified).

**Key changes (for § 7 / sections.yaml, main session):**
1. `rivkind2023` → **`ryvkind2023`** (КМУ № 55 transliteration «Ривкінд» via common.ascii_family).
2. `miao2023` → **`unesco2023`** (title page names no author) — already applied by main (6625090).
3. `ec2022` → **`ec2026`** (2022 edition superseded; Publications Office «Latest edition», 2026).
4. Additionally stored: `euomnibus2026` (found on EUR-Lex), `mon-ai2025` (with annex-version caveat).
Not stored: unicef2021 (alternative, not needed), zakon463-2020, zakon2145-2017, kmu167r2021 (reserves), CoE convention (reserve).

**Issues for main session / script owner:**
- G-3: make_bib.py writes no `type`/full `date`/journaltitle for @legal → ДСТУ «Назва : Закон України від ДД.ММ.РРРР № …» cannot render (prints «від 2010 № 2297-VI»). Extra meta fields stored for a fix: legal_type, date, number, redaction_date, official_publication, celex/eli. For EU acts the year also prints as «від 2024».
- Check 2 (duplicate titles): the 6 model programmes have identical titles («Модельна навчальна програма «Інформатика. 7–9 класи» для закладів загальної середньої освіти»); authors differ. Decide whether the duplicate-title check needs an exception.
- kdpu-ai2026 has no URL (local file from common/; no public URL verified).
- ec2026 DOI resolves but is in no registry API; stored as URL https://doi.org/10.2766/7967834.
- Registry note (REPORT, not overridden): unesco2023 — OpenAlex lists Miao F., Holmes W. as authors; Crossref none; title page none.

**Unverified / caveats:** MON documents and model programmes only from mirrors (osvita.ua, osvita.od.gov.ua, NAES repository), not compared with mon.gov.ua (Cloudflare). mon-ai2025 annex: identity with the approved 2025 annex NOT confirmed (contains «станом на травень 2024»). top1430-2026 date conflict on osvita.ua (header 17.08.2026 vs body «17 липня 2026»); scan shows 17.08.2026. Future redactions on zakon.rada cards: kmu898-2020 (01.09.2031, 1810-2025-п), law4742 (01.01.2027, 4946-IX) — re-check before submission.

**Потрібен доступ:** mon-ai2025 — the approved annex from mon.gov.ua (letter 29.09.2025 № 1/20386-25), priority should; MON originals of mon-letter-2026 and top1430-2026 (optional, to remove mirror caveat).

**AI Act dates (as amended by 2026/1744):** Art. 13, 14 + Art. 6(2)/Annex III(3) classification (Ch. III Sec. 1–2): 2 Dec 2027 (orig. 2 Aug 2026). Art. 50: 2 Aug 2026 (50(2) for generative systems already on the market: by 2 Dec 2026, new Art. 111(4)). Art. 86 (Ch. IX Sec. 4): 2 Aug 2026, but concerns Annex III high-risk systems.

- 2026-11-29 (post-advisor): kmu898-2020 now has rows for all 23 codes «9 ІФО …» found in Project/content/curriculum.json, docs/specs, my_thesis/specs (all present once in current Додаток 14; rows 6–10, 15–32). «Перевірено:» lines in all 20 notes set to the verify_bib result + date. top1430-2026 rows 5–7 relabelled as cell transcriptions by class.
- Key-change blast radius: `rivkind2023` in my_thesis/specs/sections.yaml l. 48 (stored map) and l. 296 (s1-1 required_keys); docs/specs/glossary.md l. 274; docs/specs/literature-plan.md l. 380, 402, 982, 1011, 1158. `ec2022` in literature-plan.md l. 421, 433, 443. (logs/state files not listed.)
- unesco2023 override for main: verification_override: [{"field":"first_author","source":"openalex","reason":"title page and verso name no personal author; Crossref lists none; OpenAlex takes Miao/Holmes from the Acknowledgements"}] — then re-run verify_bib + make_bib --cluster reg-intl.
- Not checked: whether the six 2023 model programmes remain current after ДС № 1000 (2026) and Типова № 1430 (2026).
