---
status: canonical
scope: company
description: "Proposed folder and architecture changes"
last-reviewed: 2026-09-11
tags: [inbox, navigation]
related: []
marker: CANONICAL
---

# structural, proposed shapes

Proposals to change a folder, a template, a taxonomy or the architecture. A structural change is discussed or filed here BEFORE it is implemented, never surfaced after the fact.

## What counts as structural

A new folder, a folder move or renumber, a new template kind, a change to a door contract, a change to a taxonomy, anything crossing three or more folders.

Adding content inside the existing shape is NOT structural and does not come here.

## The elegance check

A structural proposal states the ALTERNATIVES before it states its preference. A shape proposed with no alternative beside it gets accepted because nothing else was on the table, and that is how a system accumulates one-off shapes that nobody can explain a year later.

## Paths are load-bearing

A renumber or a rename rewrites every reference in the repository, so it is a DECISION with an author and never a tidy-up. A structural proposal that moves a path MEASURES the cost first: how many references, across how many files, and which of them sit behind a gate. Proposing the move without the number asks for an approval nobody can give.

## The typed line

Every proposal in this queue is one row, six fields, one sentence each.

    target · what · why · suggested action · source · gaps

`target` is the exact path the change would land on. `gaps` says what the proposer could not check, and it is the field that most often decides the answer.

## The three outcomes

| Marker | What it means | What it owes |
|---|---|---|
| `[PROPOSED]` | waiting | nothing yet |
| `[APPLIED]` | accepted and landed | the change is in the target file, and the row moves to `08-inbox/archive/structural/` |
| `[REJECTED]` | declined | the REASON, written on the row. A discard with no reason makes the loop blind |

**Discarding without a reason is the one thing this folder cannot survive.** The queue exists to teach what gets accepted, and a rejection with no reason teaches nothing.

## Rules

- Append-only. A row is never rewritten, only marked.
- The file keeps its marker when it moves to the archive. The folder is for a human scanning the tree, the marker is what a machine reads.
- Moving a file updates the links that point at it, in the same bundle.
