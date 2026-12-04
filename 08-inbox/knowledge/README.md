---
status: canonical
scope: company
description: "Proposed changes to foundations and wiki"
last-reviewed: 2026-09-11
tags: [inbox, navigation]
related: []
marker: CANONICAL
---

# knowledge, proposed changes to what is true

Proposals to change `01-foundations/` or `02-wiki/`. Those two layers are proposal-gated at company scope: nothing writes into them directly, whoever is asking.

## What belongs here

**The test is mechanical: does the change ADD, or does it REPLACE?**

- Adding a new claim beside the existing ones writes directly to the page. It does not come here.
- Marking an existing claim `status: superseded` comes here, always.

Worked example, one call, two extractions. *"The CTO raised the security objection"* is a new line and nothing existing changes, so it writes directly. *"The decision maker moved from the COO to the CFO"* contradicts what the page says, so it comes through this queue.

Without that test every fact extracted from every call lands in the queue, which is how a gate that exists on paper gets approved in bulk without being read. The queue stays small by construction rather than by discipline.

## What does not

A new entity, a company decision, and anything written on a desk. Each of those has its own home and none of them is gated here.

## The typed line

Every proposal in this queue is one row, six fields, one sentence each.

    target · what · why · suggested action · source · gaps

`target` is the exact path the change would land on. `gaps` says what the proposer could not check, and it is the field that most often decides the answer.

## The three outcomes

| Marker | What it means | What it owes |
|---|---|---|
| `[PROPOSED]` | waiting | nothing yet |
| `[APPLIED]` | accepted and landed | the change is in the target file, and the row moves to `08-inbox/archive/knowledge/` |
| `[REJECTED]` | declined | the REASON, written on the row. A discard with no reason makes the loop blind |

**Discarding without a reason is the one thing this folder cannot survive.** The queue exists to teach what gets accepted, and a rejection with no reason teaches nothing.

## Rules

- Append-only. A row is never rewritten, only marked.
- The file keeps its marker when it moves to the archive. The folder is for a human scanning the tree, the marker is what a machine reads.
- Moving a file updates the links that point at it, in the same bundle.
