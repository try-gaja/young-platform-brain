---
status: canonical
scope: company
description: "Proposed rule and convention changes"
last-reviewed: 2026-09-11
tags: [inbox, navigation]
related: []
marker: CANONICAL
---

# policy, proposed rules

Proposals to change a rule or a convention. This queue holds the changes that bind every future write, which is why it is the slowest of the four.

## The two routes in

Both end with a human applying the change. Which one applies depends on whether the human is there.

1. **Somebody is in the conversation.** The exact diff is proposed in chat, one change at a time, and approved on THAT diff. The complete new text is then written here as an `APPLY` block.
2. **Nobody is available, or the change is a CONSEQUENCE** of something processed rather than discussed: a rule change that fell out of a call, a finding from a repo audit. It lands here as a typed `[PROPOSED]` row and stops. Nothing waits on a person being online, and nothing is applied because they were not.

**Approving a topic is not approving a change.** A theme agreed in conversation is not the diff, and a diff approved by proximity to an agreed theme is the failure this queue exists to prevent.

## What a rule proposal owes

The exact text, old and new, and the check that would enforce it. **A rule that cannot be checked does not belong in the rules family**: it is either written as code, or it is a convention living in a door file where a reader will meet it.

## The typed line

Every proposal in this queue is one row, six fields, one sentence each.

    target · what · why · suggested action · source · gaps

`target` is the exact path the change would land on. `gaps` says what the proposer could not check, and it is the field that most often decides the answer.

## The three outcomes

| Marker | What it means | What it owes |
|---|---|---|
| `[PROPOSED]` | waiting | nothing yet |
| `[APPLIED]` | accepted and landed | the change is in the target file, and the row moves to `08-inbox/archive/policy/` |
| `[REJECTED]` | declined | the REASON, written on the row. A discard with no reason makes the loop blind |

**Discarding without a reason is the one thing this folder cannot survive.** The queue exists to teach what gets accepted, and a rejection with no reason teaches nothing.

## Rules

- Append-only. A row is never rewritten, only marked.
- The file keeps its marker when it moves to the archive. The folder is for a human scanning the tree, the marker is what a machine reads.
- Moving a file updates the links that point at it, in the same bundle.
