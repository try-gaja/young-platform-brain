---
status: emergent
scope: company
description: "The contact record: fields, values, who writes"
last-reviewed: 2026-11-22
tags: [revops]
related: []
---

# Contact record

> **What this page is for.** The person object of the CRM as the team runs it: each field, its slug, who writes it and the values it takes. A skill copies a slug from this page and never derives it from the label.
>
> **How to fill it.** The base is the company's own CRM. `audit`, variant `data-model`, reads its schema and writes every field the team uses into the tables below, under the names the CRM gives them. The sections are a frame: adapt them to how this CRM groups its fields. An interview with whoever runs the CRM gives what a schema never holds: what each value means, who writes the field and on which event. Then read the starting model at the bottom against the tables.
>
> **When the company departs from this guide.** A CRM that groups its fields another way keeps its own grouping, one table per group.

*Replace this block with one sentence: the CRM, the object that holds the people, and the date its schema was read.*

## Identifiers

> Ask: which field does the team match on before creating a person, and what happens to the record when the person changes company?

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

> The values of the field that says where the conversation with the person stands. Ask: when does a person count as contacted? What happens to someone who asked not to be contacted? Does a person follow their company when it becomes a customer?

| Value | What it means | Who writes it |
|---|---|---|
| *[value]* | *[from the interview]* | *[who, on which event]* |

## Relations

> Ask which side writes the link and whether the other side shows it.

| Field | Slug | Points to | What it is for |
|---|---|---|---|
| *[field]* | *[slug]* | *[object]* | *[what it is for]* |

## What the CRM computes

> The read-only fields the CRM fills itself: the last interaction per channel, the first contact, the next meeting. A skill reads them and never writes them.

| Field | Slug | What it says |
|---|---|---|
| *[field]* | *[slug]* | *[what it says]* |

## What has no field, and its home

| The fact | Its home |
|---|---|
| who they report to | `org-chart.md` on the account |
| what happens next with them | § State on their entity page |
| what they prefer, what they promised | a row on their entity page, [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]] |

## The starting model

> **Optional.** The fields a B2B CRM carries to run the motion of this brain: a guideline to read the company's CRM against, never a replacement for it. Delete each field the tables above already hold, under any name. What stays is a suggestion to create, and its middle column says what the company loses today without it.

| Field | What it would record | Values |
|---|---|---|
| LinkedIn | the profile, a match key that survives a change of company | a url |
| Email | a channel, written only once verified | an email |
| Phone | a channel | a number |
| LinkedIn headline | how they describe themselves | text |
| Job title | the current position | text |
| Location | where they work | `City, Country` |
| Buy role | their role in the buying committee | Champion, Decision maker, End user, Influencer, Gatekeeper, Technical gate, Don't know, the seats of [[01-foundations/02-audience/03-archetypes/buying-committee.md]] |
| Contact status | where the conversation stands | New, Contacted, In conversation, Customer, Dormant, Not a fit, Do not contact |
| Owner | who on the team works them | a member of the team |
| Engagement score | what they did in the last ninety days | [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]] |
| Connected with | who on the team is connected to them on LinkedIn, the warm path | the team members |
| Relationship | keeps partners and peers out of the sales views | Account, Network |
| Champion at | the company where they bought from you, kept when they move | a company |
| Current deal | their company's open deal this quarter | a deal |
| Play | the lists a seller decides to work: the people met at an event, the people new in their role | free values, anyone adds one |

## Related documents

- [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], the objects, the events and the conventions every record follows
- [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], the company a person belongs to
- [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]], the deals a person sits in
- [[01-foundations/02-audience/03-archetypes/buying-committee.md]], the roles the Buy role takes
