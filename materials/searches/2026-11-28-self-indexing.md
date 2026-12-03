# Search log — indexing of the author's publications (D11), primary-page check

Date: 2026-11-28. Actor: self-notes (claude-sonnet-5-5, high). Continues `2026-11-26-self-indexing.md` (WebSearch leads only). Rule: only primary pages count; if a primary page is unreachable, nothing is inferred.

| # | Tool | URL | Result | Evidence |
|---|---|---|---|---|
| 1 | `pw_fetch.py` | https://www.scimagojr.com/journalsearch.php?q=2731-5525&tip=iss (SCImago, Discover Education) | **Blocked**: Cloudflare challenge «Трохи зачекайте…» (no journal data) | `raw/2026-11-28-self-idx-scimago-disc-edu/` |
| 2 | `pw_fetch.py` | https://www.scimagojr.com/journalsearch.php?q=Discover+Education&tip=sid | **Blocked** (same) | `raw/2026-11-28-self-idx-scimago-disc-edu-name/` |
| 3 | `pw_fetch.py --wait-selector` | same SCImago URL, waited 60 s for the result block | **Blocked** (timeout; no results rendered) | no files saved (error) |
| 4 | Playwright MCP browser | SCImago ISSN URL | **Blocked**: HTTP 403, title «Трохи зачекайте…» | tool output only |
| 5 | `pw_fetch.py` | https://www.scopus.com/sources (Scopus) | **Blocked**: Cloudflare «Sorry, you have been blocked» | `raw/2026-11-28-self-idx-scopus-sources/` |
| 6 | `pw_fetch.py` | https://mon.gov.ua/.../naukovi-fahovi-vidannya (МОН register page, guessed path) | **Blocked**: Cloudflare challenge | `raw/2026-11-28-self-idx-mon-register/` |
| 7 | WebSearch (standard) | query «наказ МОН № 928 від 11 червня 2026 Перелік наукових фахових видань України категорія Б» | 16 hits; found the order page and the current-list PDF on mon.gov.ua (URLs below); no list content in the results | — |
| 8 | `pw_fetch.py` | https://mon.gov.ua/static-objects/mon/sites/1/atestatsiya-kadriv-vyshchoi-kvalifikatisii/2026/09/aktualnii-perelik-faxovix-vidan-ukrayini.pdf (МОН, current list) | **Blocked**: Cloudflare challenge; `curl` gives HTTP 403 | `raw/2026-11-28-self-idx-mon-perelik-pdf/` |
| 9 | `pw_fetch.py` | https://mon.gov.ua/npa/pro-vkliuchennia-naukovykh-periodychnykh-vydan-do-pereliku-naukovykh-fakhovykh-vydan-ukrainy (МОН, order № 928) | **Blocked**: Cloudflare challenge | `raw/2026-11-28-self-idx-mon-npa-928/` |
| 10 | Playwright MCP browser | same mon.gov.ua order URL | **Blocked**: HTTP 403 | tool output only |
| 11 | `pw_fetch.py` | https://osvita.ua/legislation/Vishya_osvita/97117/ (mirror of order № 928; NOT primary) | Reached. Order № 928 of 11.06.2026 confirmed as text: «Включити до Переліку … з присвоєнням категорії «Б» … за списками, що додаються», 01.06.2026–31.05.2029, per commission protocol № 11 of 10.06.2026. The annex lists are **not** in the page text, so «Освітній вимір» is **not** confirmed. | `raw/2026-11-28-self-idx-osvita-order928/` |
| 12 | `pw_fetch.py` | https://journal.kdpu.edu.ua/ed/uk/about (the journal's own page; NOT primary for the МОН list) | Reached. The journal states: included in the Перелік, category «Б», by order № 928 of 11.06.2026, 01.06.2026–31.05.2029; indexed in DOAJ, ERIH PLUS, Crossref, Google Scholar, OUCI, Scilit (no Scopus/WoS); ISSN 2708-4612 (online), 2708-4604 (print). | `raw/2026-11-28-self-idx-kdpu-about/` |
| 13 | `pw_fetch.py` | https://link.springer.com/journal/44217/about (publisher; NOT primary for Scopus) | «Page Not Found»; nothing learned | `raw/2026-11-28-self-idx-springer-44217/` |

## Result (D11)

- **Discover Education (B), Scopus/SCImago quartile: NOT VERIFIED.** Both primary pages (SCImago, Scopus) are behind Cloudflare and could not be reached with `pw_fetch.py` or the Playwright MCP browser. The 2026-11-26 leads (Scopus + DOAJ per a Springer Nature post; SJR ≈ 0.55 via a third party) remain unconfirmed. The thesis must make no indexing or quartile claim until the user checks SCImago (ISSN 2731-5525) and Scopus in a normal browser and stores a screenshot.
- **Educational Dimension (A), МОН category «Б»: NOT VERIFIED from a primary page.** mon.gov.ua (order page, current-list PDF, register) is blocked. Two non-primary pages agree with each other: the journal's own «Про журнал» page and the osvita.ua copy of the order (which confirms the order exists but not that this journal is in its annexes). Treat the claim as a lead: the user must open the annex of order № 928 (or the current list PDF, row «Освітній вимір», ISSN 2708-4612 / 2708-4604) on mon.gov.ua and record the cluster and the row.
- Until then the Вступ «Публікації» paragraph keeps its D11 form (no indexing claim, no category).
