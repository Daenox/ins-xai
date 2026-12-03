# Brief for literature-cluster agents (Track L, batch 1+)

You are a literature agent for a Ukrainian master's thesis «Розробка інтелектуальної навчальної системи на основі пояснюваного штучного інтелекту для навчання інформатики учнів 7–9 класів» (КДПУ, 2026). Project root: C:\Users\Daenox\Desktop\Kharchenko_thesis (Windows; Git Bash + PowerShell; Python 3.14 base).

READ FIRST: CLAUDE.md (Thesis rules); docs/specs/literature-plan.md — § 0–4 (counting rules, rules for every source, workflow, notes format § 3.1, ownership), YOUR cluster section in § 5, § 6 (per-section coverage), § 7 (frozen citekeys), § 9 (quality gates G-1…G-6); docs/specs/glossary.md; docs/specs/style-guide.md § on citations; docs/logs/decisions.md (D3, D11, D18, D22).

TOOLS: scripts/lit/openalex_search.py, add_source.py, oa_download.py, verify_bib.py, make_bib.py, spotcheck_metadata.py; scripts/fetch/pw_fetch.py (headless Playwright, PLAYWRIGHT_BROWSERS_PATH=D:\ms-playwright) for blocked pages; MCP search tools (load with ToolSearch): Consensus, SciSpace, alphaXiv (arXiv full text), PubMed, Wiley Scholar Gateway (Wiley full text), paper-review-system academic-search (verify_reference); WebSearch. OpenAlex returns HTTP 429 under load: spread searches over the other tools. Read PDFs with PyMuPDF (scripts/docs/pdf_text.py); OCR scans with scripts/docs/ocr_pdf.py.

RULES (mandatory)
1. State file docs/state/<agent>.md: create it first; update after every source stored/verified/noted; mark DONE at the end. Usage limits can stop you at any moment; another agent must be able to resume from the file.
2. Do NOT commit or run git write commands. Never add Claude attribution.
3. Only frozen citekeys from literature-plan § 7 / your cluster table (new keys only if needed, following § 2.8, and listed in your report).
4. Never invent or guess a bibliographic detail: everything comes from Crossref/OpenAlex/arXiv/publisher pages via the scripts; verify_bib.py must exit 0 for your keys (G-1).
5. Open access only; no shadow libraries; no personal e-mail in any request. Paywalled: metadata + landing snapshot + abstract; mark «Прочитано: лише анотація» and never write claims beyond what you read.
6. notes.md per § 3.1: one row per claim a section will make, verbatim quote ≤ 30 words with a locator from the version you read; answer every «confirm while reading» item in your cluster table.
7. Log every search in materials/searches/2026-11-27-<cluster>.md (tool, query, date, hits, selected, reasons; drops with reasons).
8. Ownership: only materials/sources/<your keys>/, my_thesis/bib/<your cluster>.bib (generate with make_bib.py --cluster <cluster>), your search log and state file. Do not edit specs, sections.yaml, main.tex or other clusters.
9. At the end: run verify_bib.py on your keys, make_bib.py for your cluster, write the G-6 cluster report into your state file, and append an AI-use log line: python scripts/logs/ai_log.py --actor <agent> --model <model> --effort <effort> --kind literature --inputs "literature-plan § 5.x" --outputs "<keys; files>".

FINAL REPORT (≤ 300 words): counts (stored / verified / full text / abstract-only / peer-reviewed / 2021–2026 / Ukrainian / XAI), must-have sources missing or abstract-only, key changes, the access-request list, anything unverified.
