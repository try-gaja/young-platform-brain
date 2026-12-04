---
status: validated
scope: company
description: "Intent to doer lookup, pulled when the pick is unclear"
last-reviewed: 2026-09-15
tags: [routing]
related: []
---

# routing.md, intent to doer

On-demand lookup: WHICH doer fits an intent. Never auto-loaded, never @-imported. The always-on reflex (navigate [[index.md]], open the SOP, open the rule, before acting) lives in [[CLAUDE.md]] § Routing, not here. The system skills are flat in `.claude/skills/`. How a domain skill is named: [[.claude/rules/naming-and-paths.md]] section 4. No vendor is named here: the CRM, the notetaker, the scraper and the rest are ROLES, and [[.claude/tools/connections.md]] says which vendor fills each one on this brain.

This page routes to the brain's own doers only. The sections for plugins are written by the plugins guide, for the plugins the operator installs.

**The phrases in the When column are examples in English.** Match the intent in the language the operator speaks, recorded in `12-workspace/USER.md`.

## A. Session & memory
| When | Fires |
|---|---|
| "good morning" / "that's all for today" | `session-start` / `session-end` |
| capture a todo mid-session | `update`, variant `todo` |
| "what do we know about X?" | [[index.md]] first, then `query` |
| "what happened to X over time?" | grep [[log.md]] by entity slug |
| before writing a page, a rule or a skill | open the matching contract in `.claude/rules/` |
| a decision worth keeping | write it in `07-memory/decisions/`, direct, no inbox |

## B. Research & retrieval
| When | Fires |
|---|---|
| quick lookup | WebSearch or the search provider |
| scrape, crawl or map a site | the scraper |
| structured extraction from pages | the scraper |
| a web touch that must LAND in the brain | the search provider or the scraper, then `ingest` |

## C. Knowledge-ops
| When | Fires |
|---|---|
| material pasted in chat OR files dropped in `09-sources/raw/` | `ingest`, the write op. It absorbs the batch case |
| any call transcript (prospect, client, internal, investor, advisor, hiring) | `process-call` |
| persist what is already in this chat to its home page | `save` |
| audit: contradictions, stale, orphan, index drift, missing provenance, verbosity | `brain-lint`, the single auditor |
| compact without inventing, pull the real lines | `fold` |
| a change that needs a human gate | typed row in `08-inbox/{knowledge,skills,policy,structural}/` |

## D. GTM operative
The named doers (`list-build`, `icp-qualifier`, `research/pre-outreach`, `enrich-persona`, `outreach`, `sync/crm`, `research/meeting-prep`) are the stops of [[.claude/sops/prospecting-chain.md]] and [[.claude/sops/deal-chain.md]]. Around those stops:

| When | Fires |
|---|---|
| list building, enrichment, CRM read or write | the CRM connector for records, after reading the fields the CRM declares; the enrichment provider for enrichment, see [[.claude/tools/connections.md]] |
| account or competitor research | the search provider or the scraper, then land it with `ingest` |
| pre-call prep | `query` over the entity page in `03-entities/` |
| after the call | `process-call` |

## E. Content operative
| When | Fires |
|---|---|
| plan, hook, post, performance tracking | the stops of [[.claude/sops/content-chain.md]], when their skills are on disk. Otherwise: draft in chat, `save` to the desk |

## The one rule on writes

What must land in the brain goes through `ingest`, the only write from a source. No multi-viewpoint page generator exists here: compose one by hand with `query` plus `ingest`.
