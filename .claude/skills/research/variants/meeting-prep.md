---
status: emergent
scope: company
description: "Meeting-prep variant: the brief for a booked call"
last-reviewed: 2026-11-22
tags: [skills, playbook]
related: []
---

# meeting-prep, the two-minute brief for a booked call

Variant of [[.claude/skills/research/SKILL.md]], opened at stop 0 when a sales call is booked, first call or fifth. It is the only variant file the run reads.

## The second axis: the stage

**The stage decides what the brief is made of**, and it is resolved right after the variant. A negotiation brief carrying the discovery diagnosis is a brief nobody finishes; a discovery brief carrying the competitive comparison prepares an argument nobody is having yet.

One cell per stage in [[.claude/skills/research/schemas/prep-by-stage.md]], and the run opens only the cell of the call in front of it. The stage is the deal stage in the CRM, read against The stages of [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]], the same key `process-call` reads after the call.

**Sales calls only.** An internal, advisor, investor or networking conversation gets no cell: `STOP: no stage`.

**A gate already refused.** When the CRM carries `outside` or `kill` and a call is booked anyway, the run does not stop: the brief opens on that contradiction, because walking into a call the gate refused is worth knowing before the call.

## What the reading must carry, stop 4

**Who is in the room, and who is not.** For each attendee, the same two classifications `enrich-persona` makes, because they answer different questions: **the role**, one of those of [[01-foundations/02-audience/03-archetypes/buying-committee.md]], what this person can do to the deal and what they fear; and **the persona**, one of the company's personas in `02-wiki/01-product-marketing/01-context/02-personas/`, who this human is and how they are approached. A company works with eight to twelve personas and the brain ships three, [[02-wiki/01-product-marketing/01-context/02-personas/README.md]]: an attendee who fits none is classified by role alone, and the brief says so.

Then the two questions that decide the call: **who holds the money, and who is not in the room.** An attendee list with no decision maker on it is a red flag before the call starts.

**Five to seven questions**, open, diagnostic, each one testing the hypothesis rather than confirming it. They come from the SPICED letters of [[02-wiki/03-sales-enablement/01-context/01-sales-process/qualification.md]], one table of questions per letter and The exit test that says which letter is still open: the questions are the gaps, never a list. [[02-wiki/03-sales-enablement/01-context/01-sales-process/discovery-framework.md]] says how far down each letter goes. No yes-or-no, and no question that implies the solution.

**Three to five objections with a reframe each.** [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-handling.md]] is the method: the three types an objection can be and the seven steps that answer it, with one worked example that runs the steps on a budget objection. The answers to the objections buyers raise most are in [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]], and what buyers actually said, month by month and in their words, is in `06-learning/voice-of-the-market/objections/`. **Do not over-prepare**: an objection rehearsed too hard gets argued against before anybody raises it.

## The home and the legs, stop 5

`12-workspace/01-workstreams/gtm/03-pipeline/{slug}/precall-{YYYY-MM-DD}.md`, dated with the call, because briefs accumulate: one per call, and the previous one is what the delta is measured against.

The format, the blocks and the posture are [[.claude/skills/research/schemas/brief-format.md]], read before writing, every run.

**The next step to win is three outcomes with their odds**: primary, secondary and fallback. A call with one acceptable outcome fails whenever that outcome does not land.

**Everything inferred is labelled as inferred**, in its own block, and validated early in the call rather than defended late.

**Every propagation leg is off.** Nothing is written to the entity or the CRM here: a brief is a preparation and not an observation. What the call produces belongs to `process-call`.

## STOP records of this variant

- `STOP: no attendees`: nobody knows who is coming and the Calendar holds no invitation. A brief for an unknown room maps roles that may not be there.
- `STOP: no stage`: the conversation is not a sales call.

## References

- One cell per deal stage: [[.claude/skills/research/schemas/prep-by-stage.md]]
- The format, the blocks and the posture: [[.claude/skills/research/schemas/brief-format.md]]
- The deal stages of the CRM: [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]]
- The roles of a purchase: [[01-foundations/02-audience/03-archetypes/buying-committee.md]]
- The personas and how many a company works with: [[02-wiki/01-product-marketing/01-context/02-personas/README.md]]
- SPICED and the exit test: [[02-wiki/03-sales-enablement/01-context/01-sales-process/qualification.md]]
- How far down each letter goes: [[02-wiki/03-sales-enablement/01-context/01-sales-process/discovery-framework.md]]
- The objection method: [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-handling.md]]
- The objections buyers raise most, ranked: [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]]
