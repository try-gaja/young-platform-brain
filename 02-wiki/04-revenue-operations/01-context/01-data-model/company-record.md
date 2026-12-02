---
status: emergent
scope: company
description: "The company record: fields, values, who writes"
last-reviewed: 2026-11-22
tags: [revops]
related: []
---

# Company record

> **What this page is for.** The company object of the CRM as the team runs it: each field, its slug, who writes it and the values it takes. A skill copies a slug from this page and never derives it from the label.
>
> **How to fill it.** The base is the company's own CRM. `audit`, variant `data-model`, reads its schema and writes every field the team uses into the tables below, under the names the CRM gives them. The sections are a frame: adapt them to how this CRM groups its fields. An interview with whoever runs the CRM gives what a schema never holds: what each value means, who writes the field and on which event. Then read the starting model at the bottom against the tables.
>
> **When the company departs from this guide.** A CRM that groups its fields another way keeps its own grouping, one table per group.

*Replace this block with one sentence: the CRM, the object that holds the companies, and the date its schema was read.*

## Identifiers

> Ask: which field does the team match on before creating a record?

| Field | Slug | Type | What it is for |
|---|---|---|---|
| *[field]* | *[slug]* | *[type]* | *[what it is for]* |

## What enrichment writes

> Filled by the CRM's enrichment or a data provider, never by the team. Ask: which tool writes each one, and does it overwrite what a person typed?

| Field | Slug | Written by | Shape |
|---|---|---|---|
| *[field]* | *[slug]* | *[the tool]* | *[shape]* |

## Judgment and state

> Written by a person or a skill after reasoning. Ask for each: who changes it, on which event, and what a reader does differently once it moves.

| Field | Slug | Written by | Values |
|---|---|---|---|
| *[field]* | *[slug]* | *[who, on which event]* | *[values]* |

## Status values

> The values of the field that says where the company stands. Ask: when does a company stop being new? What separates a company you lost from one you refused? Does a customer who buys again change value?

| Value | What it means | The event that sets it |
|---|---|---|
| *[value]* | *[from the interview]* | *[the event]* |

## Relations

> Ask which side writes the link and whether the other side shows it.

| Field | Slug | Points to | What it is for |
|---|---|---|---|
| *[field]* | *[slug]* | *[object]* | *[what it is for]* |

## What has no field, and its home

| The fact | Its home |
|---|---|
| who works there, in which role | `org-chart.md` on the entity page |
| what happened, what they said, what was decided | `history.md` on the entity page, [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]] |
| where you stand, what you wait for | § State on the entity page |

## The starting model

> **Optional.** The fields a B2B CRM carries to run the motion of this brain: a guideline to read the company's CRM against, never a replacement for it. Delete each field the tables above already hold, under any name. What stays is a suggestion to create, and its middle column says what the company loses today without it.

| Field | What it would record | Values |
|---|---|---|
| Website | the domain, a match key two companies never share | a url |
| LinkedIn | the company page, the second match key | a url |
| Headcount | the size band | the LinkedIn range |
| Industry | the sector | text |
| Location | where the company sits | `City, Country` |
| Funding | the last round | last stage, total raised, date |
| Technology | the tools detected on the domain | a list |
| Segment | which segment the company belongs to | the segments of [[01-foundations/02-audience/01-icp/icp.md]], and Out-of-ICP |
| Account score | how well it fits | 0 to 100, [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]] |
| Fit explainer | why it fits, readable before a first message | 250 characters |
| Tier | how much effort it gets | T1 to T4, [[02-wiki/04-revenue-operations/01-context/02-scoring/account-tiering.md]] |
| Awareness stage, Engagement score | how warm it is | [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]] |
| Account status | where the relationship stands | New, Prospecting, Open deal, Customer, Dormant, Disqualified |
| Last signal, Signal type, Signal expires | the newest signal and when its window closes | [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]] |
| Owner | who on the team works it | a member of the team |
| Relationship | keeps partners and peers out of the sales views | Account, Network |
| Parent company | a group and its subsidiaries | a company |
| Past champion | who bought from you here, and can introduce you where they move | people |
| Current deal | the open deal closing this quarter, shown on the company | a deal |

## Related documents

- [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], the objects, the events and the conventions every record follows
- [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], the people at the company
- [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]], the deals on the company
- [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]], what a row on the entity page may say
- [[01-foundations/02-audience/01-icp/icp.md]], the segments the Segment field takes
