---
status: emergent
scope: company
description: "The deal record: stages, forecast, fields, who writes"
last-reviewed: 2026-11-22
tags: [revops]
related: []
---

# Deal record

> **What this page is for.** The deal object of the CRM as the team runs it: the stages of each pipeline and the event that moves a deal between them, the forecast, each field and who writes it. [[.claude/skills/pipeline-review/SKILL.md]] reads the stage table. A skill copies a slug from this page and never derives it from the label.
>
> **How to fill it.** The base is the company's own CRM. `audit`, variant `data-model`, reads its schema and writes every field, pipeline and stage the team uses into the tables below, under the names the CRM gives them. The sections are a frame: adapt them to how this CRM groups its fields. An interview with whoever runs the pipeline gives what a schema never holds: what each stage and value means, who writes each field and on which event. Then read the starting model at the bottom against the tables.
>
> **When the company departs from this guide.** A company with more than one pipeline writes one stage table per pipeline, under its name.

*Replace this block with one sentence: the CRM, the object that holds the deals, its pipelines, and the date its schema was read.*

## Fields

> Ask for each: who writes it, on which event, and which ones the CRM requires to create a deal.

| Field | Slug | Type | Written by |
|---|---|---|---|
| *[field]* | *[slug]* | *[type]* | *[who, on which event]* |

## The stages

> One table per pipeline, the stages as the CRM names them. Ask: which event creates a deal? Which event moves it into each stage: a meeting held, a document sent? Can a deal move back?

| Stage | What puts the deal here | What moves it out |
|---|---|---|
| *[stage]* | *[the event]* | *[the event]* |

## Forecast categories

> Ask: does the team forecast? What must be true for a deal to sit in each category, and with which probability?

| Category | Probability | What a deal needs to sit here |
|---|---|---|
| *[category]* | *[percentage]* | *[from the interview]* |

## Lost reasons

> Ask: which reasons does the team pick, and is there a detail field for what happened?

| Value | When it is used |
|---|---|
| *[value]* | *[from the interview]* |

## Competition

> Ask: what does the buyer do instead of buying, and where does the team record it?

| Value | What it means |
|---|---|
| *[value]* | *[from the interview]* |

## Source

> Ask: who wrote first, the buyer or the team? How does the team tell a referral from a name it used to write cold?

| Value | What it means |
|---|---|
| *[value]* | *[from the interview]* |

## Relations

> Ask which side writes the link and whether the other side shows it.

| Field | Slug | Points to | What it is for |
|---|---|---|---|
| *[field]* | *[slug]* | *[object]* | *[what it is for]* |

## What has no field, and its home

| The fact | Its home |
|---|---|
| the next step | the calendar |
| why the deal will close, or not | § State on the account page |
| what was said in each call | `history.md` on the account, [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]] |
| a second alternative the buyer named | the account page |

## The starting model

> **Optional.** The fields and the value sets a B2B CRM carries to run the motion of this brain: a guideline to read the company's CRM against, never a replacement for it. Delete each field the tables above already hold, under any name. What stays is a suggestion to create, and its second column says what the company loses today without it.

| Field | What it would record |
|---|---|
| Stage, Close date, Deal value, Owner | where the deal is, when it signs, for how much, who runs it |
| Forecast category | how likely it is to close |
| Lost reason, Lost reason detail | why it was lost, in the buyer's words |
| Competition, Competition detail | what the buyer did instead |
| Source, Source detail | the motion and channel of the first message, and who started it |
| Contacts | the people in the negotiation |
| Parent deal | an add-on, linked to the deal it adds to |

| Value set | Starting values |
|---|---|
| Stages | Meeting set, Discovery, Demo, Proposal, Negotiation, Closed won, Closed lost. Each names an event with a date, so a deal with nothing booked next reads as stalled |
| Forecast | Uncommitted, Upside, Committed at risk, Committed, each with the team's probability |
| Lost reason | Budget and pricing, Competition, Timing, Product, Decision process, Not qualified, Other |
| Competition | the forms of [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]]: Do nothing, Do it yourself, Allocate budget |
| Source | Inbound - Website, Content - LinkedIn, Outbound - LinkedIn DM, Outbound - Cold email, Outbound - Cold call, Event - Physical, Event - Webinar, Referral, Existing client |

## Related documents

- [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], the objects, the events and the conventions every record follows
- [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], the company a deal sits on
- [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], the people in the negotiation
- [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]], the forms the Competition field takes
- [[02-wiki/03-sales-enablement/01-context/01-sales-process/closing.md]], how a seller works the last stages
