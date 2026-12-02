---
status: canonical
scope: company
description: "Door of entities: KIND-first orgs and people"
last-reviewed: 2026-11-22
tags: [entity, navigation]
related: []
marker: CANONICAL
---

# 03-entities, who you deal with

KIND decides the folder. An entity has exactly ONE home, and every mention anywhere else is a link to it.

    org/{slug}/                every company you deal with, in one folder: prospects,
                               customers, former customers, partners, investors, vendors
    people/{cluster}/{slug}.md team · contacts ship with the brain;
                               investors · advisors · hiring · network are born on demand

**A company page never moves.** Whether it is a prospect, a customer or a former customer is the account status in the CRM, read on [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], and what happened between you is a typed line in its `history.md`. A folder per state would make a signature a move of every link to the page.

A people cluster is created the day the first person needs one. Never pre-create an empty cluster.

**A competitor is not an entity.** You want nothing from a company you are compared against, so it holds no relationship, no history and nothing you wait for, which is what the files below exist to record. What you know about one is a competitor page in `02-wiki/01-product-marketing/01-context/04-competitive/`. A company you are compared against AND have worked commercially has its page here like any other. A person who works at a competitor and engages with your posts keeps a person page, in `people/network/`.

## When a person moves cluster

Every subject is a page from birth, gated by the notability rule below. What exists is the EXIT, the event that moves a person page from one cluster to another. A move is a MOVE and never a copy, and it updates the readers of the old path in the same bundle.

| From | To | What moves it |
|---|---|---|
| `people/hiring/` | `people/team/` | contract signed |
| `people/advisors/` | `people/team/` | an equity relationship exists, before the paperwork |
| `people/contacts/` | `people/network/` | they leave the account and the relationship survives it |
| `people/investors/` | stays | a term sheet does not move the person, the money is a fact on the fund |

**The team boundary is a STAKE, not a job title.** An advisor with an equity relationship sits in `people/team/`, because they are yours. An advisor candidate, an informal advisor and a fractional who counsels you sit in `people/advisors/`, because that is a relationship.

## When an account is born here

The CRM holds the universe. A page in `org/` is born the moment somebody starts WORKING the account, and not before:

1. A signal matches: the account is enriched in the CRM and handed to the brain.
2. Inbound: someone reaches out to you.
3. An operator decides to work an account, a segment or an imported list.
4. A referral: a counterpart names a company as interested.

## How to work here

- An organization follows `org/_TEMPLATE/`, three files and no fourth: `{slug}.md` (the page), `history.md` (append-only, six typed kinds `[signal][action][feedback][outcome][decision][fact]`, defined in [[03-entities/org/_TEMPLATE/history.md]]) and `org-chart.md`. `projects/` and `archive/` arrive on demand. What is open with them is part of § State, never a file of its own.
- **Each place answers one question.** A sentence that answers two of them is two sentences.

  | Where | The question | How to tell |
  |---|---|---|
  | `history.md` | **what HAPPENED, or what you LEARNED, and on what date** | a date and a `src:`. No date, no row |
  | § Summary | **who they are** | what they do, for whom, at what scale. Rewritten from `history.md`, never appended to |
  | § Relevance | **why they matter to you** | your angle, and what you want from them |
  | § Anchors | **which company this is** | the identifiers below |
  | § State | **if I walk into a call with them tomorrow, where do we stand and what are we waiting for** | it opens with `As of YYYY-MM-DD` |
  | `org-chart.md` | **who is there** | the current roster |

- **The split test.** A line carrying a fact about them AND something you wait for goes in two places. *"The one real warm path has never been tested: their founding investor is also their banking provider"* separates into a `[fact]` row, `their founding investor is also their banking provider`, and a line in § State, `the warm path through their investor is untested`.
- **The CRM and this folder.** The CRM holds the current value of every field you filter, sort or count on, one value overwritten in place. This folder holds what accumulates, each row dated and sourced, and the text no field can hold. Which fact goes where, field by field: [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]]. **The two mirror each other when the team runs a CRM**: a page in `org/` or in `people/contacts/` links its CRM record with `crm:`, and with no CRM `crm:` is `/`.
- **The State rules.**
  1. Rewritten in place and never lengthened: the past is in `history.md`.
  2. Opens with `As of YYYY-MM-DD`, the day it was last rewritten, then one or two lines in words on where you stand.
  3. **No CRM field.** Stage, amount, forecast, close date, source, owner and score are read in the CRM and never copied here: "deal in negotiation" at most.
  4. `Waiting for:` holds two lines at most, what and from whom. Something waited on and dropped on purpose leaves as a `[decision]` row with its reason, because deciding not to chase is a decision.
  5. Rewritten in the same write that adds an `[outcome]` or `[decision]` row.
  6. On an active client, State links the delivery report at `04-customers/{slug}/management/latest.md` and repeats nothing from it.
- **The anchors, and the order they decide in.** One page per company, and the anchors are how a writer finds it before creating a second.

  | Anchor | Value |
  |---|---|
  | `linkedin:` | `urn:li:organization:<id>`, the number LinkedIn keeps through every rename, never the vanity slug of the URL, read through the route in [[.claude/tools/connections.md]]. Empty = not read yet, `/` = looked and no match |
  | `domain:` | the website reduced to the domain, no `www`, no path |
  | `crm:` | `<crm>:<record id>`, or `/` when the account is deliberately out of the CRM, the sentinel of [[.claude/rules/knowledge-format.md]] section 4 |

  Matching, in this order:
  1. Same LinkedIn ID: the same company.
  2. Different LinkedIn IDs: different companies, even on a shared domain, which is the case of a group and its subsidiaries.
  3. Same domain with `linkedin:` empty on one side: read the ID first, then decide.
  4. Same CRM id with nothing above in conflict: the same company.
  5. Only the name matches: a question to the operator.

  A new page is born only after every anchor was searched. An internal id anchors the entity and these hang on it, never the other way round.
- Client delivery does NOT live here. It lives in `04-customers/{slug}/`, a stable path. The entity page links it, and durable facts learned during delivery come back into `history.md` here as first-party rows.
- **Notability gate** before any new page: [[.claude/rules/knowledge-format.md]] section 1. When in doubt, do NOT create it.
- Durable facts found in desk research come here as `[fact]` rows, [[.claude/rules/knowledge-format.md]] section 2.
- **A person is a single file**, `people/{cluster}/{slug}.md`: § Summary, § Anchors, § State, § History, and who gets one is in [[03-entities/people/README.md]]. An event goes on the person when it would follow them to another company, on the account's `history.md` otherwise, [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]] section 2.

## What a write in here owes

1. **One page per entity.** Search every anchor before creating, in the order above, pass the notability gate, and hang every external id on the one page.
2. **Each sentence where its question is answered**: an event or a fact with its date on `history.md`, who they are in § Summary, where you stand and what you wait for in § State.
3. **The readers of a moved path.** A person who changes cluster takes every link to their page with them, in the same bundle.
4. **Delivery never lands here.** It goes to `04-customers/{slug}/`, and the entity page links it.

## The index

[[03-entities/index.md]] is this folder's own catalog, covering `org/` and `people/`. It exists because the number of subjects grows without limit, and a root index carrying one line per entity stops being a map. Generated, never hand-written.
