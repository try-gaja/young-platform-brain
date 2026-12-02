---
status: emergent
scope: company
description: "Sales variant: the move that advances a deal"
last-reviewed: 2026-11-22
tags: [skills, playbook]
related: []
---

# sales, the move that advances a deal

Skill-private schema for `next-move`. Opened at stop 0 when the account has an open deal, or a Closed Lost one being reopened, and it is the only variant file the run reads.

## What fired it

A deal between two calls, at any moment: after a call, after a silence, when a new person joins the thread, or because the seller asked.

## Stop 2, the positions

- **The deal stage**, read from the last event the deal reached and never from the label alone, [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]], The stages; its forecast category, Forecast categories; for a Closed Lost deal, its lost reason and its detail, Lost reasons.
- **The qualification gaps**: the letters of SPICED that do not pass the exit test yet, each with the call that last touched it, [[02-wiki/03-sales-enablement/01-context/01-sales-process/qualification.md]], The exit test.
- **The seats** of [[01-foundations/02-audience/03-archetypes/buying-committee.md]] already on the deal and the ones missing, read against the account's `org-chart.md`.
- **The moment** of [[02-wiki/02-demand-generation/01-context/01-motion/prospect-experience.md]], BOFU.

## Stop 3, the pages

- [[02-wiki/03-sales-enablement/01-context/01-sales-process/multithreading.md]], When to widen and the stakeholder map: the seat to reach, and through whom.
- [[02-wiki/03-sales-enablement/01-context/01-sales-process/posture.md]], for how the conversation is held at this stage.
- [[02-wiki/03-sales-enablement/01-context/01-sales-process/discovery-framework.md]], for how deep the pain went and what is still unanswered.
- [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-handling.md]], for the objection on the record.
- [[02-wiki/03-sales-enablement/01-context/01-sales-process/closing.md]], from the proposal onward.
- [[01-foundations/02-audience/03-archetypes/champion.md]] and [[01-foundations/02-audience/03-archetypes/decision-maker.md]], what each seat needs to say yes.
- [[02-wiki/03-sales-enablement/01-context/03-templates/revival-closed-lost.md]], for a Closed Lost deal reopened.
- What moved the deals we won, the episodes in `06-learning/win-loss/win-reasons/`, when any exist.

## What the move can be

- The gap first: the question that fills the missing SPICED letter, and the call it is asked in. The exit test says a second call without the impact and the critical event is not booked.
- A multi-threading move: the seat to reach, and the person who can open it, through the champion and never around them.
- The asset of the moment: the recap after a call, the note the champion forwards, the proposal once the stage calls for it.
- The next step to book, because a deal moves only with one in the calendar.
- A Closed Lost deal reopened, with what changed since its lost reason.
- A stalled deal proposed to Uncommitted or to Closed Lost with its reason and a reconnect date, for the seller to apply through `sync` variant `crm`.
