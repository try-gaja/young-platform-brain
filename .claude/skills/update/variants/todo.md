---
status: emergent
scope: company
description: "Todo variant: one task, one home, three rungs"
last-reviewed: 2026-11-22
tags: [skills, project]
related: []
---

# todo, a task lands in exactly one home

Skill-private file of `update`. Opened at stop 0 when the variant is `todo`, and it is the only variant file the run reads.

## The target ladder, stop 0

One question per rung, asked in this order, and the first yes wins.

1. **Does the task belong to a client engagement?** Home: `04-customers/{slug}/management/latest.md`, its `## Open` section.
2. **Does it belong to a project?** Home: the project's `latest.md`, its **Next step** block. A company project is `05-projects/{slug}/`, a personal one `12-workspace/02-projects/{slug}/`.
3. **Otherwise it is the operator's.** Home: `12-workspace/04-memory/remaining-todos.md`.

Ambiguous between an operator task and a project or client task: ask. Company memory is never this variant's target: a decision or a learning is the `memory` variant.

## The shape, stop 1

- **A project has one shape**, copied from [[05-projects/_TEMPLATE/README.md]] and described in [[05-projects/CLAUDE.md]]. Its `latest.md` holds one **Next step**. When that block already holds a different step, the task is proposed as a new row of the `## Tickets` table of the project's `map.md`, status 🟢, and written only on the operator's ok, because one orchestrator chat holds the map.
- **A customer folder** has the shape of [[04-customers/_TEMPLATE/README.md]]: `management/latest.md` ends with `## Open`, the working to-do section, pruned as items close.
- **A folder with no `latest.md`** is `STOP: shape has no home for this`. The file is never invented.

## The gate, stop 3: one call, one todo

An item with two real outputs is two todos, which is the signal it was too big.

## The write, stop 4

Desk list, one line under the right priority heading, no narrative:

    - [ ] [tag] **Short title**: one line of context, at most 30 words. , YYYY-MM-DD

The priority and the tag follow the section "The todo list" of the door of `12-workspace/`, which owns the vocabulary and is never restated here. The priority decides the section, and the default is `P2` unless the capture itself says otherwise. The tag says what the todo produces, never what it touches.

A project's `latest.md` takes the task as prose in its Next step block, because that file is a report and not a list. It never carries a past event: that is a `history.md` line.

**The freshness check rides with the write.** In the same bundle, confirm that the `latest.md` written is not older than the newest line of its `history.md`. If it is, say so: whoever worked the project last left it unclosed.

## The confirmation, stop 5

    update/todo | project onboarding-revamp | latest.md Next step | "send the kickoff deck to Acme"

## STOP records of this variant

- `STOP: shape has no home for this`: the project or customer folder carries no `latest.md`.
- `STOP: not a todo`: the request is a decision, a learning or a correction. Route it to the `memory` variant and write nothing.

## References

- The project template, its three files and three folders: [[05-projects/_TEMPLATE/README.md]]
- The project contract, `latest.md` as a report, `history.md` as a record, `map.md` as the plan: [[05-projects/CLAUDE.md]]
- The customer folder and its `## Open` section: [[04-customers/_TEMPLATE/README.md]]
- The desk contract, the priority sections and the eight tags: the door of `12-workspace/`
