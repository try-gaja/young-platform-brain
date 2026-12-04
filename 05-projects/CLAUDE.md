---
status: canonical
scope: company
description: "Contract of projects: initiatives with a start and an end"
last-reviewed: 2026-11-22
tags: [projects, contract]
related: []
marker: CANONICAL
---

# 05-projects, work with a beginning and an end

A project is an initiative that STARTS and ENDS. A recurring workbench is not a project, it is a workstream and it lives on a desk.

## The house follows the scope

| Scope | Home |
|---|---|
| company / department | `05-projects/{slug}/` (here) |
| personal | `12-workspace/02-projects/{slug}/` |
| client delivery | `04-customers/{slug}/` (own top-level home) |

Company and personal projects take the shape below, copied from [[05-projects/_TEMPLATE/README.md]]. Client delivery keeps its own.

## The shape

    {slug}/
      map.md          the plan and the tickets. Held by ONE orchestrator chat, written by every ticket chat
      latest.md       what is happening now: the last point, the next step, the blockers. Short
      history.md      the record: decisions, milestones, deviations, findings. Append-only
      01-research/    the evidence the project rests on
      02-tickets/     the long briefs, NN-slug.md, numbered like the rows of the map
      03-artifacts/   what the project produced
      04-subprojects/ the sub-projects, each another project with this same shape. Born with its first one
      {NN}-archive/   what the project retired, a superseded document marked so at its top. Born with its first file, on the last number

The three folders are created with the project, empty or not, so every project reads the same. A sub-project is a row of the parent's map whose output is its folder in `04-subprojects/`.

**A project keeps its code inside its own folder**, beside the three, so the work on one thing lives in one place. A project with a code repository of its own therefore lives on a desk, which git does not track.

**Closed projects move to `05-projects/archive/{slug}/`**, whole, the close written as the newest line of their `history.md`, every reader of the old path repointed in the same move. On a desk the same folder is `12-workspace/02-projects/archive/`.

## The three files and their class

A document is one of three things, and the difference is how it is allowed to change.

| File | Class | Rule |
|---|---|---|
| `map.md` | baseline | its head is approved: a change to what, why, done when or the standing rules is a `[decision]` line in `history.md`. Its ticket table is the only state table of the project |
| `history.md` | record | append-only, lines are added and never rewritten |
| `latest.md` | report | overwritten, a snapshot of now with no history inside |

### map.md, the plan

The map is the project's door and its plan. One chat orchestrates: it holds the map, sees the whole, hands the operator the prompt for each ticket and reports the table at every check-in. Ticket chats write freely in the map: their status cell and their own section.

1. **The head**: which chat holds the map, what the project produces, why now, when it is done, the owner.
2. **`## Standing rules`**: what every ticket chat follows, numbered.
3. **`## Tickets`**: one table.

        | # | Ticket | What it does | Output | Status | Blocked by | Time |

    Status: ✅ done, ⏳ running, 🟢 ready to open, 🔒 blocked, 🗓 moved to a later date.
4. **`## The tickets`**: one section per ticket, its scope in a few lines and what to read first. The ticket chat closes it with a **Feedback** line: the date, what it produced, what stays open. A brief longer than a screen goes to `02-tickets/NN-slug.md`, linked from the row, and opens with a status line under its title, `**Status: ✅ done YYYY-MM-DD.**`, the emoji of its row, changed by the chat that changes the row.

### latest.md, now

Read first by every chat that resumes the project, short enough to read in ten seconds. At most 15 lines in three blocks: **Last point** (what just happened, dated), **Next step** (one), **Blockers**. Overwritten at every close, never older than the newest line of `history.md`, and no ticket table: that is the map.

### history.md, the record

Newest first, as in [[log.md]]: a new line goes on top, one line per entry.

    YYYY-MM-DD | [type] **what happened**, who ruled it: the detail -> `[[pointer]]`

- **Four types**: `[decision]` a ruling, with who took it; `[milestone]` a ticket or a phase closed; `[deviation]` the plan changed, a date moved or a scope cut; `[finding]` a measured fact that changes the plan.
- **At most 400 characters.** The detail lives in the ticket section of the map or in its brief, and the line points at it.
- **Never**: how a file was built, what a chat read, a paragraph, an entry with no type.

## What a write in here owes

- **`latest.md` is the resume point.** A session that leaves it stale has not closed.
- **A decision taken inside a project is logged in `history.md`.** If its scope is company-wide it ALSO lands in `07-memory/decisions/`.
- **One live version.** A superseded document is marked `status: superseded` and handled as [[.claude/rules/knowledge-format.md]] section 7 says, with a pointer to what replaced it and every reader of its old path updated in the same bundle.

## What [[log.md]] gets

One rolled-up line per working session, pointing at the project's `history.md`. Not one line per history entry. The root log is a timeline of what happened in the company, and the project record is where the detail lives.
