---
status: emergent
scope: personal
description: "From a phone note to an approved project"
last-reviewed: 2026-09-11
tags: [sops, personal]
related: []
---

# productivity-chain, from a phone note to an approved project

> The conductor, not the orchestra. It orders the SKILLS and carries zero logic.

**It runs on one weekday**, declared in `12-workspace/RHYTHM.md` and printed by the command center of [[.claude/skills/session-start/SKILL.md]]. Pick a day that carries little else: a screen that opens with six commands gets none of them run.

**macOS only, and it is a hard constraint rather than a preference.** Stop 1 reads Apple Notes through `osascript`, which exists on no other platform: `osascript -e 'tell application "Notes" to return body of note "EOW"'` returns a note as HTML. A brain handed to somebody on Linux or Windows gets this chain as a documented shape with a dead first stop, and this repository ships it that way rather than pretending otherwise.

**It is personal scope.** Every surface it writes is on one desk. Nothing here reaches the company layer, which is what makes it free-write from end to end and gate-free except for the one human approval at stop 4.

## 1. Entry contract

**Two notes on the phone, named exactly `remaining-todos` and `content-seeds`.** They are the capture surface for everything caught away from the laptop: a task, an idea, a line somebody said, a link worth keeping.

The names are load-bearing. Stop 1 resolves them by name and a third note is invisible to this chain, which is the point: a capture surface with no boundary becomes a second inbox nobody drains.

**The notes do not exist until the operator creates them.**

## 2. The stops

| # | Skill | Produces, and where it lands | Skip condition |
|---|---|---|---|
| 1 | `capture` | the rows, split by note and handed to stops 2 and 2b. Then the drained lines leave the note | neither note holds an undrained row. The skip is recorded, and four weeks of it is a signal about the capture habit rather than about the chain |
| 2 | `update/todo` | each row in exactly one home, the one that owns it, in that home's shape | the `remaining-todos` note was empty |
| 2b | `update/seed` | each idea added or, on a near match, the existing seed EXPANDED with the new angle | the `content-seeds` note was empty. **This stop belongs to [[.claude/sops/content-chain.md]] and is named here because stop 1 feeds it.** A seed is raw material for content and the chain that owns it is the one that turns it into a post |
| 3 | `project-builder` | five verdicts over the whole list, and ONE proposed project. Nothing is written until stop 4 returns | the list holds nothing that earns a project. Reporting the four other verdicts is still the deliverable |
| 4 | the operator approves | the project folder on the desk, written by `project-builder` after the yes | none. **No skill creates a project unasked**, which is the one gate in this chain |
| 5 | `slack` | the message in `{{channel}}`, plus its twin in the project | the operator already answered in chat. The Slack post exists for the case where they did not |

## 3. The five verdicts of stop 3

They are the reason this chain is worth running, and `STALE` is the one nobody produces by hand.

| Verdict | What it means | What it produces |
|---|---|---|
| `STALE` | the todo describes a world that no longer exists | a proposal to tick it, with the evidence that it is done |
| `RESOLVE NOW` | deterministic, one action | an offer to do it in this session |
| `ADD TO PROJECT` | a project already owns this area | a task in that project's `latest.md`, written by `update`, variant `todo` |
| `NEW PROJECT` | it has a beginning, an end and a forcing event | the proposal at stop 4 |
| `BLOCKED` | it waits on a person or on a decision | the blocker named, and nothing else |

**`STALE` is the verdict a first dry run produces most**: a todo describing a change that already landed and was never ticked, or one carrying a count that measurement contradicts.

## 4. Stop rules

The three rules are in [[.claude/rules/sop-format.md]] section 4 and are not restated. What is specific to this chain:

- **The write comes before the delete, and the order is the whole safety story.** Stop 1 empties a note only after stops 2 and 2b have written their rows. A note emptied first and a write that fails afterwards loses the capture in both places, and Apple Notes has no undo a script can reach.
- **The cheap check first is stop 1.** Two empty notes end the run in one `osascript` call, before anything opens a file.
- **Persist immediately is the note itself.** A run interrupted between stop 2 and stop 3 has already landed every row; what is lost is the triage, and the triage is recomputable from the list.

## 5. Exits

| Exit | What happens |
|---|---|
| **A project approved** | `project-builder` writes it from `05-projects/_TEMPLATE/`, `slack` posts it, and the todo it came from points at the project instead of describing the work |
| **No project earned** | the four other verdicts are reported and the list is shorter than it was. This is the normal week |
| **Both notes empty** | the run ends at stop 1 and records that it did. Nothing else opens |
| **A project finished** | it stays in `12-workspace/02-projects/` with a marker in its door file. Archiving is not a deletion and it is not a stop of this chain |

## 6. What this chain does NOT do

- **It never executes a project.** The chain ends at an approved plan. Working the plan is a session, and `project-builder` producing the plan and then working it would be two jobs in one skill.
- **It never writes a seed into a post.** Stop 2b hands to [[.claude/sops/content-chain.md]] and stops there.
- **It never reaches the company layer.** Every write lands on one desk.
