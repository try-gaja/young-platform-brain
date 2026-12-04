---
status: canonical
scope: company
description: "Proposed new skills or skill changes"
last-reviewed: 2026-09-11
tags: [inbox, navigation]
related: []
marker: CANONICAL
---

# skills, proposed doers

Proposals to create a skill or change one. A skill is a DOER with one job and one declared output path, so a proposal here says what it would produce and where that lands.

## What a skill proposal owes, beyond the typed line

| Field | Why it decides the answer |
|---|---|
| the one job | a skill with two jobs is two skills, and the second one is always the neglected one |
| the `outcome` path | a skill with no declared home for its output is not a skill |
| what it reads | if the documents it needs do not exist, the proposal is really a request to write them |
| the STOP case | a skill that cannot say no is a skill that always acts |

## What is not a skill

A FLOW that orders existing skills is an SOP. A step that rides inside other skills and is never invoked alone is an invariant, and it lives inside them. An event-triggered play that runs unattended is a routine, and it belongs in `11-code/` with a spec.

The test is the last column: a skill produces an artifact by itself.

## The typed line

Every proposal in this queue is one row, six fields, one sentence each.

    target · what · why · suggested action · source · gaps

`target` is the exact path the change would land on. `gaps` says what the proposer could not check, and it is the field that most often decides the answer.

## The three outcomes

| Marker | What it means | What it owes |
|---|---|---|
| `[PROPOSED]` | waiting | nothing yet |
| `[APPLIED]` | accepted and landed | the change is in the target file, and the row moves to `08-inbox/archive/skills/` |
| `[REJECTED]` | declined | the REASON, written on the row. A discard with no reason makes the loop blind |

**Discarding without a reason is the one thing this folder cannot survive.** The queue exists to teach what gets accepted, and a rejection with no reason teaches nothing.

## Rules

- Append-only. A row is never rewritten, only marked.
- The file keeps its marker when it moves to the archive. The folder is for a human scanning the tree, the marker is what a machine reads.
- Moving a file updates the links that point at it, in the same bundle.
