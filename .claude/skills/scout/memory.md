---
status: emergent
scope: company
description: "Learnings and rejected patches for scout"
last-reviewed: 2026-11-22
tags: [skills, memory, learning]
related: []
---

# scout, memory

Third leg of the skill folder. Read at stop 0 of every run, written only on one of the three triggers: an operator correction, a STOP record, or a lesson the skill did not carry before. A run that produces none of them writes nothing.

## Tool ledger

Which tool answered which kind of page, and what failed to render. Read at stop 0 and written at stop 5, so a run does not rediscover it.

| Date | Variant | Page kind | Tool that answered | Failed renders |
|---|---|---|---|---|
| 2026-11-27 | company | server-rendered site pages, FAQ, fee table, B2B decks in PDF | curl on the raw HTML and the PDFs, 30 fetches; Firecrawl 9; Exa 2 fetches and 4 searches; the LinkedIn company page only as Exa's aggregated record | none |
| 2026-11-27 | competitors | competitor sites, fee sheets, the Italian CASP register, comparison articles | curl 26, Firecrawl 2 and 1 search, Exa 10 searches | Trustpilot 403 on all four sites; a Bitpanda custody page, CheckSig's press room and a Young Platform about page 404 |
| 2026-11-27 | audience | case posts, B2B decks, job boards | curl 19, Firecrawl 2 and 3 job searches, Exa 2 fetches and 5 searches | the payments and staking decks are image-only PDFs, 24 and 14 characters |
| 2026-11-27 | audience-deep | job ads, accountants' reports, bank policies, G2 reviews, Reddit | Firecrawl 12 scrapes, 7 searches and 4 job searches, Exa 9 searches, curl 2 | Reddit 403 to curl and unsupported by Firecrawl, excerpts only; LinkedIn job pages unsupported; Playwright held by another chat |
| 2026-11-27 | narrative | the Meta and LinkedIn ad libraries | Chrome, Playwright being held by another chat; Exa 10 searches and 1 fetch; curl 17 | Trustpilot 403 to curl, read through Exa |
| 2026-11-27 | voice | the compiled CSS, the font files, the Media Kit zip | curl 20, 1 press kit download, Firecrawl 2 branding reads, Exa 8 | Firecrawl returned the English page for the Italian root; a /leadership/ page 404 |

## Learnings

_(empty)_

## Rejected patches

_(empty)_

## STOP records

_(empty)_
