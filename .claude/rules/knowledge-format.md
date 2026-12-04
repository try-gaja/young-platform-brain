---
status: canonical
scope: company
description: "How a truth is written: atomicity, ground, links, lifecycle"
last-reviewed: 2026-09-14
tags: [rules, format]
related: []   # lint-derived from inline links
paths: ["01-foundations/**", "02-wiki/**", "03-entities/**", "05-projects/**", "06-learning/**", "07-memory/**", "09-sources/**", "12-workspace/**"]
---

# knowledge-format.md, how a truth is written

No rule without enforcement: §9 lists the checks, running and declared.

## 1. Atomicity and filing

| Rule | Scope | Enforced by |
|---|---|---|
| One truth = one file: a change to one truth touches one file | pages | reading |
| Split only on a variation axis, the frequency AND reason of change: same logic = ONE variant taking the difference as input, different inputs, weights or output shape = separate variants. Bad output: a file for the axis, never more prompt | variants | reading |
| Leaf or parent, decided once per foundation: a parent = `_overview.md` (the spine, "which variant when") + a file per VARIANT, never sub-skills | foundations | reading |
| Atomize on demand (telemetry hotspot, horizontal-change pain), never preemptively. Notability gate: in doubt, no page | pages, `03-entities/` | reading |

## 2. Three altitudes: foundations DEFINE, the wiki COMPOSES, desks work

| Rule | Scope | Enforced by |
|---|---|---|
| Foundations DEFINE (atomic, human gate), the wiki COMPOSES them and IS the strategy layer, desks research and execute: durable findings go to the entity page, shipped work graduates (posts to artifacts, lists to the CRM), and no truth lives on a desk | layers | [[.claude/rules/security-baseline.md]] §9 |
| Foundation status is EARNED when a 2nd department reuses a truth. Day-0 seed: `01-identity/`, `02-audience/`, `03-offer/`. `positioning`, `messaging`, `brand` seed in `02-wiki/01-product-marketing/` | foundations | reading, weight rule 3 |
| A truth whose predecessor is ARCHIVED in a foundation family supersedes it in place, no consumer count: positioning and messaging in `01-foundations/04-narrative/`. `brand` stays in `02-wiki/01-product-marketing/`. | narrative | reading |
| An atom is never redefined: the wiki links every load-bearing term to its node | wiki | [[CLAUDE.md]] constitutional 1 |
| A desk MIRRORS the brain's families. A workstream's `README.md` declares its shape (`01-knowledge/`, `02-artifacts/`, archive) and a personal declination, never the strategy: the door of `12-workspace/` | `12-workspace/` | reading |

## 3. Frontmatter schema (definitive, mandatory on every doc)

    status: emergent | validated | canonical | superseded
    scope: personal | team | department | company | restricted   # default company
    description: <under 60 chars>             # quoted if it holds a colon
    last-reviewed: YYYY-MM-DD
    tags: []                                  # leaves of taxonomy.yaml only
    related: []                               # lint-derived
    # conditional: required where it applies, forbidden elsewhere
    id: <stable-slug>                         # foundations, entities
    expires: YYYY-MM-DD                       # behavior-changing rules
    authority: <operator | team>              # behavior-changing rules
    marker: CANONICAL | ARCHIVED              # door files
    paths: ["glob/**"]                        # rules with an area, absent = always on
    mirrors: [...]                            # copies on Slack, Notion, Drive

| Family | Resolved by | Extra required | Also allowed | `status` |
|---|---|---|---|---|
| skill | `.claude/skills/*/SKILL.md` | its shape, [[.claude/rules/skill-format.md]] | `feeds_into` `version` `last_updated` `model` `audience` | `draft` `active` `deprecated` |
| call-summary | `09-sources/call-summaries/` | `type` `date` `participants` `source` `schema-version` | `account` `subcase` `stage` `pitch-verdict` `pitch-stake` `id` `mirrors` | base |
| door | a folder's `CLAUDE.md` or `README.md`, not root or `_TEMPLATE/` | `marker` | `mirrors` | base |
| rule | `.claude/rules/` | none | `paths` `expires` `authority` | base |
| decision | `07-memory/decisions/` | none | `id` | `proposed` `active` `superseded` `expired` `rejected` `needs-review` |
| post | `12-workspace/01-workstreams/content/02-artifacts/posts/` | `date` `pillar` `subtopic` `format` | `series` `id` `mirrors` | `draft` `scheduled` `published` |
| knowledge | the rest, `index.md` included | none | `id` `mirrors` `marker` `paths` `expires` `authority` | base |

Base `status`: `emergent | validated | canonical | superseded`.

| Rule | Scope | Enforced by |
|---|---|---|
| The PATH resolves the family: required keys, allowed keys, legal values. An undeclared key or a mixed vocabulary is a finding | every doc | `frontmatter` (check 1), `frontmatter-profile` (check 11) |
| Frontmatter = permanent identity + filter axes, never a phase measurement. `post`: `series` optional and never `none`, `visual` in the body, the queue = `grep 'status: scheduled'` | families | `frontmatter-profile` |
| `call-summary`: `subcase` on every type, valued by the cells of its schema in `.claude/skills/process-call/variants/` (`prospect`: the CRM deal stages). Verdicts and outcome live in the body `## Outcome`. `stage` legal at `schema-version: 1`, `2` = cell-written | call summaries | `frontmatter-profile` |
| `status`: emergent = field-born, validated = reviewed, canonical = gated. `scope` = who READS, set once per truth, an overlay never a clone: `department` a shared variant, `company` one copy for all. The path, never a field, says who writes | pages | `frontmatter-profile`, constitutional 8 |
| `description`: specific, no "This file...", a noun phrase on a page, verb-first on a skill, aggregated by [[index.md]]. `domain` is retired in frontmatter, free in body text | every doc | `description` (check 2), `retired-field` (check 10), `tags` |

## 4. ground, provenance at CLAIM level (hard rule)

    <!-- observed: 2026-07-15 | status: active | trust: trusted | weight: 0.9 | source: aircall:call_84213#m12 -->
    - A CTO who raises security in the demo: case study X + certification Y.
    <!-- observed: 2026-05-20 | status: superseded | trust: trusted | weight: 0.75 | source: crm:note_221 -->
    - Answer security with the ISO roadmap.

A page written from ONE source at ONE moment declares that ground once, above every heading, and each block then carries only what differs:

    # Identity

    <!-- ground-default: observed: 2026-09-20 | status: active | trust: candidate | weight: 0.75 | source: https://example.com/ -->
    What the company is, in its own words.

    ## The shape of the organisation

    <!-- weight: 0.9 | source: https://www.linkedin.com/company/example/ -->
    Four people, filed under Business Consulting and Services.

| Rule | Scope | Enforced by |
|---|---|---|
| Ground: an inline `<!-- -->` above the load-bearing claims it covers, every paragraph, bullet and table row down to the next marker or heading: claims read from one source at one moment share one marker, a claim from another source or moment opens its own. Invisible rendered, parsable raw. MANDATORY: `observed` (when WE learned it), `status` (`active` `superseded` `contested`), `trust` (`candidate` `trusted`), `weight`, `source` (reopenable, `crm:event_4471`, never "said in a call") | `01-foundations/` `02-wiki/` `03-entities/` `07-memory/`, never `09-sources/` | `ground-wellformed` (check 12). pending: `ground-missing` |
| `status` and `trust` never merge: an ingested claim is `active` + `candidate`. `contested` = contradiction detected, human resolution pending | claims | `ground-wellformed` |
| Only when differing from the page: `valid_at` (true before we learned it), `review_by` (known expiry), `author`, `scope`, `owner`. `YYYY-MM-DD` and `<...>` are legal template placeholders | claims | `ground-wellformed` |
| `ground-default` declares the five mandatory fields ONCE, above the first heading, at most once per page. A block marker then carries only the fields that DIFFER, and a block with no marker of its own inherits the default whole. A block marker's scope still ends at the next marker or heading, after which the default resumes. A page with no `ground-default` is read exactly as before, five fields on every marker | pages written from one source at one moment | `ground-wellformed` |
| A skill whose `outcome` lands in the four folders writes the ground, never the operator, and its grounding stop reads what [[.claude/rules/input-scan.md]] misses | write skills | [[.claude/rules/skill-format.md]] §3 |

| Provenance | `weight` | Example |
|---|---|---|
| verified on a primary source | `1.0` | the client count, seen in their CRM |
| observed by us | `0.9` | LinkedIn shows 3 open sales roles |
| declared by the subject | `0.75` | "about thirty clients", said in a call |
| reported, second-hand | `0.55` | a prospect resharing a vendor's claim |
| unverifiable | never a fact | a declared gap |

| Rule | Scope | Enforced by |
|---|---|---|
| `weight` says HOW WE KNOW. Our inference is off the chain, `[HYPOTHESIS]` in the text. A band outside the table is proposed in `08-inbox/policy/` | claims | reading |
| Weight rule 1: an EXTERNAL deliverable verifies every fact below `0.9`. Weight rule 2: the unverifiable is a declared gap. Weight rule 3: nothing below `0.9` promotes to `01-foundations/` | claims | `audience` (check 17) for rule 1 |
| Weight rule 4: below `0.9`, a CONSTRAINT on future behaviour (who not to contact, what not to say, what is approved or agreed) stays a claim attributed to its speaker, never a directive | durable pages | `F8` reads the shape |
| `/` = looked, nothing there. Blank = nobody looked. A superseded claim stays out of the working brief unless the question is history or a contradiction. A derived graph is a rebuildable cache | pages | `query` retrieve stop |

| Verb | Signal | Clock | Gate |
|---|---|---|---|
| `register` | a claim enters, with its weight | none | none, born `trust: candidate` |
| `promote` | evidence or a real outcome | truth | the human gate, always, `trust: trusted` |
| `reverify` | `review_by` reached | truth | flagged, then human |
| `retire` | cold, nobody opens it | attention | none, reversible |
| `rank` | real invocations | attention | none, by design |

| Rule | Scope | Enforced by |
|---|---|---|
| One verb per gesture, nothing deleted (`retire` archives). `retire` and `rank` never touch a weight or status, `promote` and `reverify` never move on usage. `rank` is declared, not built: edges only from REAL invocations, full weight at three observations, history below the text match | verbs | reading |

## 5. Links and ids

Syntax `[[path|text]]`, written `[[path\|text]]` inside a table.

| Rule | Scope | Enforced by |
|---|---|---|
| A reference to a repo file is a wiki-link with the FULL root path, inline where it is motivated, in every kind of file. A page not yet written stays in backticks | every file | `links` (check 3), `backtick-should-be-link`, `wikilink-ambiguous` |
| A wiki-link names a file every clone carries, never a git-ignored one. The desk `12-workspace/` is ignored except its door, so a link into it resolves only on its owner's machine: a desk file is named in backticks, or the link goes to the shared page it produced | every file | `wikilink-scope` |
| Backticks hold a file KIND (several files answer to it), code, commands, globs, field and section names | every file | [[.claude/skills/brain-lint/scripts/fileref.py]] |
| A type after the pipe marks an operational relation, admitted at 3+ docs. `related:` is lint-derived, never authored | links | declared, §9 |
| One-way: flows point at truths, never back. Consumers are found through [[index.md]] and telemetry | foundations, wiki | reading, `legacy-inbound` |
| `^id` block ids and `![[note#block]]` embeds: convention, unenforced. Canonical links live in the markdown, a derived graph is analysis | pages | none |

## 6. Lifecycle and staging

| Rule | Scope | Enforced by |
|---|---|---|
| emergent → validated → canonical, status in place, no `emergent/` folder: promotion = status change + move, and every map opening the foundation inherits | layers | reading |
| `08-inbox/` holds typed PROPOSALS, never content. A discard writes back `Outcome` without a reason, `Feedback` with one | `08-inbox/` | [[08-inbox/CLAUDE.md]], `inbox-archived` |
| ~30-day retrieval decay on dated unpromoted evidence (`06-learning/`, `09-sources/`, sessions), never on canonical pages, whose signal is "nothing links it" | retrieval | `query`. pending: `orphans` |
| The CANONICAL or ARCHIVED marker lives in the door file, [[.claude/rules/naming-and-paths.md]] §3, and its absence is the finding | doors | `frontmatter-profile` |

## 7. Supersede

| Rule | Scope | Enforced by |
|---|---|---|
| Supersede in place: the old truth takes `status: superseded`, the new one sits NEXT TO IT. A CLAIM stays, marked. A PAGE or section moves to its family's `archive/`, cross-linked. Scale decides, never importance | truths | constitutional 5 |
| Archives sit beside their family, never global (`07-memory/archive/`, `08-inbox/archive/{queue}/`, desk `04-memory/archive/`, `02-wiki/{department}/03-archive/`): imports in `archive/legacy/`, our superseded docs at the root | archives | reading |
| A superseded PAGE enters the brief only when its era is named or the question IS history (dating a move, a contradiction, the chain), quoted with its era. Each exclusion = a `skipped:` line in the `## Trail` of [[.claude/skills/query/SKILL.md]] | retrieval | `query` |
| `archive/legacy/`: inside an archive, every file `status: superseded`, its `README.md` at `marker: ARCHIVED`. The markers are proven, obedience is not | `archive/legacy/` | `legacy-quarantine` (check 20) |
| Absolute `YYYY-MM-DD` dates, never "today", "next week" or "recently", placeholders excepted. A known expiry goes in `review_by`. An open loop is dated (`2026-08-15 [action] proposal sent, answer expected by 2026-08-22`) so a missing `[outcome]` is computable. The past is named by ERA (`the pre-pivot era`), never by artefact, a path staying a path | durable pages | reading |
| Dated names on what ACCUMULATES (recordings, decisions, raw, research, `06-learning/` episodes, competitor snapshots), never on what is EDITED (foundations, wiki, entities, skills, rules, memory, desk plans). ISO `YYYY-MM-DD-{slug}.md`, or `YYYY-MM-{slug}.md` for a file rolling through a month | filenames | reading |

## 8. Index, no drift inside the transaction

| Rule | Scope | Enforced by |
|---|---|---|
| Root [[index.md]] = mother map + every page `description`, read before opening files, updated in the SAME bundle as every ingest. Accumulating folders keep their own, [[.claude/rules/naming-and-paths.md]] §3 | repo | `catalog`, [[.claude/skills/brain-lint/scripts/reindex.py]], constitutional 6 |
| A source typically touches 10-15 pages. One page = a poor source or a lazy integration: integrate, never append | `ingest` | reading |

## 9. Lint checks (machine-checkable, or the rule above is skippable)

| Check | Covers | State |
|---|---|---|
| `frontmatter` `description` `tags` `frontmatter-profile` `retired-field` | §3, §6 | running |
| `links` `backtick-should-be-link` `wikilink-ambiguous` `wikilink-scope` `legacy-inbound` | §5 | running, `lint.py --selftest` |
| `ground-wellformed` | §4 | running |
| `em-dash` `catalog` `legacy-quarantine` | every `.md`, §8, §7 | running |
| `id` on nodes, `expires` + `authority` with expired rules flagged, `ground-missing`, `related:` coherence, a nested `CLAUDE.md` per top folder and never both doors, capped sections (`verbosity`) | §3 to §6, [[.claude/rules/naming-and-paths.md]] §3 | declared |

A check claimed and not written is a rule nobody walks: promotion = writing it into [[.claude/skills/brain-lint/scripts/lint.py]].
