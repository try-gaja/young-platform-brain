---
status: emergent
scope: company
description: "The CRM objects, their events and conventions"
last-reviewed: 2026-11-22
tags: [revops]
related: []
---

# Data model

> **What this page is for.** The objects of the company's CRM, how they link, when each record is born and what each event changes, and the conventions every write follows. `sync` opens it at every run, and each object has its record page: [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]].
>
> **How to fill it.** The base is the company's own CRM. `audit`, variant `data-model`, reads its objects, its pipelines and the links between them; an interview with whoever runs the CRM gives when each record is born and what each event sets. The reading adapts to the CRM it meets: its own objects, under its own names. Two sections ship written, The boundary and The conventions every write follows: they are how this brain writes to any CRM. Then read the starting model at the bottom against the rest.
>
> **When the company departs from this guide.** A CRM with more objects, a partner, an investor, a ticket, lists them in The objects, each with a record page of its own.

*Replace this block with one sentence: the CRM, the objects the team uses, and the date its schema was read.*

## The boundary

**The CRM holds the state and the reach. The brain holds the knowledge and the reasoning.**

| | The CRM | The brain |
|---|---|---|
| **Holds** | who they are as a record, the stage of the deal, who owns it, how to reach them, when they were last touched | why the team thinks what it thinks: the readings, the history and the source of every claim |
| **Answers** | somebody who opens the CRM without the brain and has to act today | somebody who has to understand how the team got here |
| **Test** | could this be false next week without anybody editing it? Then it is state, and it lives in the CRM | does it carry a source? Then it is a claim, and it lives in the brain |

**A fact has one home**, so neither side copies the other. The one exception is § State on an entity page, which mirrors the CRM for reading and says so.

## The objects

> Ask: which objects does the team use, and how are two records of one object told apart?

| Object | What a record is | Identity is | Its record page |
|---|---|---|---|
| *[object]* | *[what a record is]* | *[the match key]* | *[the page]* |

## When a record is born

> Ask: at which moment does the team create a company, a person, a deal?

| Record | Born when |
|---|---|
| *[record]* | *[the event]* |
| The entity page | when somebody starts working the account, [[03-entities/CLAUDE.md]] |

## What each event sets

> One row per event that changes more than one record. Ask: when a first meeting is booked, what changes on the deal, on the company and on the people?

| Event | Deal | Company | Person |
|---|---|---|---|
| *[event]* | *[what it sets]* | *[what it sets]* | *[what it sets]* |

## The conventions every write follows

- **Slugs are copied from the record pages, never derived from a label.** A guessed slug writes to nothing and reports success.
- **`/` means looked and found nothing, empty means nobody looked.** A source that returned nothing is written `/`, so the company is not searched again for a datapoint that does not exist.
- **A value with its own field never goes into free text.** A note that restates a field goes stale the moment the field moves.
- **The CRM's notes field belongs to the team.** No skill writes in it, not even a line saying it ran.
- **A write sends only the fields that change, after reading the record.** An omitted field keeps its value.
- **A skill reads the record before paying a data provider**, and uses a field already filled.
- **What was said in a call goes to `history.md`, never to a CRM note.** The CRM carries the interaction dates it computes itself, [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]].
- **Business identity only**: name, role, company and a business channel. Nothing else enters.

## The starting model

> **Optional.** The objects and the events a B2B CRM carries to run the motion of this brain: a guideline to read the company's CRM against, never a replacement for it. What the CRM lacks stays as a suggestion to create.

**Three objects, linked**: a company has people and deals, and a deal names the people in the negotiation.

**The standard events**: a company found and qualified; an owner starts working it; a first meeting booked; a stage moves; a contract signed; a deal lost; the client stops paying; a company refused by [[01-foundations/02-audience/01-icp/exclusion-rules.md]].

## Related documents

- [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], the company's fields and values
- [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], the person's fields and values
- [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]], the stages, the forecast and the deal's fields
- [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]], what a row on an entity page may say
- [[.claude/skills/sync/SKILL.md]], the one writer of the CRM and of the entity pages

<!-- CTA -->
---

## Want your CRM read against this model?

gaja reads your CRM's schema, sets each record against its starting model, shows which fields you lack and what data the team loses without them, and proposes the fields to add. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
