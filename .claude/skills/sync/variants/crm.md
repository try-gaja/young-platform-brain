---
status: emergent
scope: company
description: "CRM variant: the CRM record, merged per field"
last-reviewed: 2026-11-22
tags: [skills, entity]
related: []
---

# crm, one payload in, one idempotent CRM write out

Skill-private schema for `sync`. Opened at stop 0 when the variant is `crm`, and it is the only variant file the run reads. Target: the CRM named in the CRM row of [[.claude/tools/connections.md]].

## Resolving the record, stop 0

**Match on the IDENTIFIER, never on the display name**: the fields § Identifiers of [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]] and [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]] name, the domain and the LinkedIn page for a company, the LinkedIn profile or a verified email for a person, the company relation for a deal. Two companies can share a name and no two share a domain.

## The gate, stop 1: create with the identifiers ALONE

Not found and the payload is legitimate: create with the identifier fields alone first. Where the CRM enriches a record from its identifiers, the fields § What enrichment writes of the record page lists, writing everything in one call overwrites fields the enrichment was about to fill better.

## The contract, stop 2

[[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], every run, and the record page of the object written: company, contact or [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]].

## Reading the current state, stop 3

**Read the whole record, not the field being written.** A stale status beside a fresh score is the kind of contradiction only a full read catches. A field already carrying a better value is not overwritten with a thinner one, and a field the payload does not mention is not touched.

## Validation, stop 4, and a payload that fails is FIXED or REFUSED, never written with a warning attached

| Check | What it catches |
|---|---|
| **Slug, copied not derived** | a custom field whose slug no longer matches its label. The slug is copied from the record page. A guessed slug writes to nothing and reports success |
| **Atomic** | a value that has its own field written into free text |
| **No duplication** | a note restating a field, which goes stale the moment the field moves |
| **Shape** | a value outside the shape its row of the record page gives, a fit explainer over its character cap or carrying a score, a segment label or internal vocabulary |
| **Legal option** | the value exists in the select TODAY, as the record page lists it. Where the CRM's options diverge from the foundation they come from (the roles of [[01-foundations/02-audience/03-archetypes/buying-committee.md]], the segments of [[01-foundations/02-audience/01-icp/icp.md]]), write the option that exists and record in the report which one was meant |
| **Verified email only** | an unverified address does not enter. A bounce costs a domain shared across every account the team works |
| **Notes field untouched** | it belongs to the team, per the conventions of the data model. No skill seeds it, not even with a line saying it ran |
| **Computed fields** | a field the record page marks computed or read-only is never sent. Sending it is an error, not a no-op |
| **Required on create** | a deal needs the fields the deal record names as required to create one. Without them it cannot be created, and inventing one is worse than stopping |
| **Born on its event** | a deal is created on the event the stage table of the deal record names as creating one, and a payload flush is not that event |
| **English** | the record is English. The prospect's language belongs in the message |
| **Business identity only** | name, role, company, business channel. Nothing else, per [[.claude/rules/security-baseline.md]] section 3 |

## The write, stop 5

**Send only the fields that changed.** An omitted field keeps its value: the update is a per-field merge and not a replacement. Sending the full payload every time is how a thin batch value overwrites a verified one.

**Multi-value fields append by default.** Replacing one means saying so explicitly, and saying so is a decision that gets reported.

## The boundary this variant holds, stop 6

**The call log does NOT go into a CRM note.** `history.md` on the entity page is append-only, typed and grounded, and it is the record. So a payload that carries what was SAID is split:

| The payload carries | Where it goes |
|---|---|
| state: stage, status, score, segment, a channel, a buy role | here, into the field that owns it |
| an interaction happened | here, as an activity on the thread. The CRM computes its own interaction dates |
| **what was said, decided, promised or observed** | the `entity` variant, a typed row on `history.md` |
| who reports to whom | the `entity` variant, onto `org-chart.md` |
| where we stand and what we wait for | the `entity` variant, § State of the account page |

**A skill that hands this variant a paragraph of reasoning is handing it to the wrong door**, `STOP: wrong door`, and the report says so rather than filing it in a note.

## STOP records of this variant

- `STOP: invalid payload` when a check above fails and the payload cannot be fixed without inventing a value.
- `STOP: unverified email` when the only address on offer has not been verified.
- `STOP: missing on create` when a deal arrives without a field the deal record requires to create one.
- `STOP: deal too early` when a deal is asked for before the event that creates one has happened.

## References

- What the CRM records, opened at every run: [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]]
- The fields, slugs and values of each object: [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]]
- The roles the buy role field is reconciled against: [[01-foundations/02-audience/03-archetypes/buying-committee.md]]
- The segments the segment field is reconciled against: [[01-foundations/02-audience/01-icp/icp.md]]
- The CRM role and its vendor: [[.claude/tools/connections.md]]
- Business identity only, and what never enters: [[.claude/rules/security-baseline.md]]
- The shared stops this variant plugs into: [[.claude/skills/sync/SKILL.md]]
