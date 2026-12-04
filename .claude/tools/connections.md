---
status: emergent
scope: company
description: "The stack: which vendor fills each role, and how"
last-reviewed: 2026-11-25
tags: [operations, integrations, setup]
related: []
---

# connections.md, the stack of this brain

Which vendor fills each ROLE on this brain, how it is connected and in what state. A skill names a role and reads the vendor here. [[QUICKSTART.md]] fills the rows: part B the search provider, the scraper, the browser and the mail, part D the rest.

## The roles

| Role | Vendor | Connected through | State | Filled by |
|---|---|---|---|---|
| Search provider | Exa | hosted server in [[.mcp.json]], sign-in from `/mcp` | declared | quickstart B5 |
| Scraper | Firecrawl | hosted server in [[.mcp.json]], sign-in from `/mcp` | declared | quickstart B5 |
| Browser | | | | quickstart B5 |
| Notetaker | | | | quickstart part D |
| CRM | | | | quickstart part D |
| Enrichment provider | | | | quickstart part D |
| Mail | | | | quickstart B6 |
| Calendar | | | | quickstart part D |
| Document store | | | | quickstart part D |
| Design tool | | | | quickstart part D |
| Slack | | | | quickstart part D |
| Deterministic runtime | | | | quickstart part D |
| Structured extraction | | | | quickstart part D |
| Platform reader | | | | quickstart part D |
| Long-tail applications | | | | quickstart part D |
| Graph builder | | | | [[.claude/skills/graphify/SKILL.md]], at its first build |
| Render engine | | | | [[.claude/skills/design/SKILL.md]], at its first render |

`State` takes `declared` (written here, nobody has signed in on this machine), `connected` (it answered a call) or `retired`.

## Reading a site with the scraper

Every skill that reads a website follows these rules, whatever vendor fills the role.

1. **Wait for the render.** A page built by JavaScript comes back as an error or as an empty shell when it is read at once: ask for a 5 second wait.
2. **A result shorter than the page's own meta description is a failed render**, even when the call reports success, because a client-side rendered page returns its `<head>` and an empty body as a success. Measured 2026-09-20 on a Framer-class single page app: three scraper calls returned 200 to 600 characters of meta tags and a browser returned 4,481 characters of the actual page.
3. **What opens on a click is not in the rendered page.** FAQ answers, pricing toggles and tabs are read first from the raw HTML with `curl`, where a collapsed accordion often carries every answer at no scraper cost, then with the scraper's interact mode; every answer is captured word for word.
4. **A failed render climbs a ladder, it does not end the attempt.** Written 2026-09-21, after a run recorded `Not authenticated` against one vendor and reported the absence as a result. The order, each rung tried before the next is called dead:

   1. **The scraper with JS rendering asked for explicitly**, plus a wait of at least 5 seconds. On 2026-09-21 that alone rendered six pages of a site the ledger had recorded as scraper-proof the day before.
   2. **The other scraper vendor.** Two are normally reachable and they fail on different sites.
   3. **A real browser.** Slowest and most reliable, and the rung that settles whether a page is renderable at all.

   **A CLI vendor authenticates from its OWN credential store and not from `.env`.** Export the key into the environment before the call, or the CLI reports itself unauthenticated while the key sits in the file two directories up. That is what happened on 2026-09-21, and the run wrote the vendor off as unavailable.
5. **A design system is READ, never inferred.** A scraper's brand or branding format returns colours it DERIVED from the rendered pixels, and on 2026-09-21 the same tool returned three different primaries for two pages of one site while reporting a confidence of 1 on both. The tokens are in the compiled stylesheet and the typefaces are in whatever loads them, so fetch those two files directly and count: the palette is the hex values by frequency, the type is the font loader's own query string with its weights. The derived output is then a cross-check and never the source. Measured on the same site: the stylesheet gave one brand colour at 29 uses against 2 and 1 for its darker states, and the font loader gave two families with their exact weights, where the derived read had guessed four colours that were not in the file at all.
6. **A fact read from the scraper's metadata is checked on the raw HTML before it is written.** A robots tag, a date or a title the scraper reports can be absent from the page itself: on 2026-11-26 a `noindex` the scraper reported on a home page was in neither the raw HTML nor the response headers.

## Reading a call corpus with the notetaker

Every skill that reads recordings follows these four rules, whatever vendor fills the role. They are what onboarding 2 needs from a notetaker, and they are the whole of it: list the meetings, fetch one transcript, and give each one a stable id. A vendor whose tools do those three things works here with no adapter and no translation layer. One whose tools do not is not wired around: the operator exports the transcripts into `09-sources/raw/`, one file per call, where `call-mining` reads them and `process-call` takes one at a time.

1. **Select from the index, never by opening transcripts.** Title, date, participants and duration decide which calls matter. Reading bodies to choose costs the whole corpus to save nothing.
2. **A transcript does not enter the conversation whole.** They run 50 to 85 KB each. Persist each one to a file, strip your own speakers and merge consecutive turns, then read the filtered version: it drops roughly 60% and keeps every counterpart word. Without this a corpus does not fit at all.
3. **Speech to text fails in a predictable direction.** Company and product names come back mangled and spoken negations get dropped, so a line trusted literally ships a quote nobody said. Read every verbatim in its context before quoting it, and record the named garbles.
4. **A recording that does not resolve is a CUT with its reason recorded**, never a stop. A corpus is selected with more calls than it needs precisely so a missing one costs nothing.

## Two kinds of connection

- **A server in [[.mcp.json]].** The repository carries it and every clone sees it. It signs in over OAuth from `/mcp`, or reads a key as `${VAR}`. Claude Code expands `${VAR}` from the process environment and never from `.env`.
- **A claude.ai connector.** It is authorised once in the Claude account, under Settings, Connectors. Nothing lands in [[.mcp.json]] and no key goes in `.env`.

## Adding a connector

1. Fill its row above: vendor, how it is connected, state.
2. If it is a server, add it to [[.mcp.json]]. If it needs a key, declare the variable in [[.env.example]].
3. Both ship in the same bundle. A server in [[.mcp.json]] with no row here is an orphan, [[.claude/rules/security-baseline.md]] section 10.

## Where keys go

- Values live ONLY in `.env`, gitignored. Never in a skill, a routine card, a memory file or this page. Reference them as `${VAR}` everywhere else.
- [[.env.example]] is committed: variable names and a comment on where each comes from, never a value.
- On any suspicion of exposure: revoke at the provider, reissue, update `.env`, log the rotation in [[log.md]] without the value.

## Reading a LinkedIn ID

The `linkedin:` anchor of an entity record holds the number LinkedIn gives a person, `urn:li:member:<id>`, or a company, `urn:li:organization:<id>`. [[.claude/skills/sync/variants/entity.md]] searches it first, before creating a record, and the number stays the same through every change of name, job, employer and profile URL, so the same person reached from a call, the CRM and a prospect list lands on one record. Without it the match falls back to the domain and the name: a profile slug its owner can change, and a name that a transcript, a CRM and an email each spell their own way, which is how one person ends up on two records. The rule that decides a match is [[03-entities/CLAUDE.md]].

1. **Firecrawl reads the ID, Exa does not.** Exa finds pages and returns their text, so it can find a profile URL from a name and a company and stops there. Firecrawl reads the ID through its Alexandria library, provider `fullenrich`: `alexandria_library_read` with `people/match` on the profile URL for a person, `companies/match` on the company page URL for a company, the ID in `social_profiles.professional_network.id`. LinkedIn read directly answers with a login wall.
2. **Only a signed-in Firecrawl reaches it.** The server in [[.mcp.json]] lists the Alexandria tools after the sign-in from `/mcp`. Without the sign-in it offers search, scrape and parse and nothing else.
3. **The free plan pays for it.** Firecrawl's free plan carries 1,000 credits a month with no card, per its pricing page on 2026-11-25, and a match costs 1 credit, nothing when it finds no one. The ID is read once per record and kept, so a brain anchors up to 1,000 records a month at no cost. When the credits run out, the monthly ones or the daily MCP allowance, the call runs nothing and says so: the anchor keeps the profile URL and the ID is read after the refresh.
