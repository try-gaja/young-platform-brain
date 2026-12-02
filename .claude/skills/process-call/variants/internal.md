---
status: emergent
scope: company
description: "Internal cells, and the fan-out contract"
last-reviewed: 2026-11-22
tags: [skills, call-summary]
related: []
---

# internal, five cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    team-meeting · eod-sync · eow-meeting · 1to1 · pipeline-review

**No verdict and no pitch, ever.** An internal call has no counterpart and no objective somebody set for us, so `## Outcome` does not exist on this type and `## Pitch response` never opens. A pitch rehearsed in a team meeting is a rehearsal, not a delivery.

**The evidence base is large**, enough to record the axis, not enough to design every cell, so `1to1` and `pipeline-review` say what they have never met.

## The test that keeps the cells mutually exclusive

Content does not separate the first three cells. The test is the **CADENCE**, and it is mechanical:

> Does this meeting exist on the calendar independently of any topic?

- **Yes**: `eod-sync` or `eow-meeting`. The agenda IS the cadence, and the meeting happens whether or not anybody has something to say.
- **No**: `team-meeting`. It was convened for a subject and the agenda IS that subject.
- Two people, one of whom is managing or coaching the other: `1to1`, whatever the cadence.
- The pipeline walked account by account: `pipeline-review`.

## The fan-out contract, and it binds every cell

`process-call` is built for one call with one counterpart. An internal call has no counterpart and can name any number of subjects, so the propagation is a FAN-OUT and the summary is only its first write.

1. **One subject, one typed row, on that subject's own `history.md`**, written through `sync/entity`. Never a single row on a single page listing thirty names, and never a row about a subject on a page that is not its own.
2. **A `[decision]` names the subject and the verdict in the same row.** "We discussed globex" is not a decision. "globex, the two owed deliverables are cancelled and the account goes dormant" is.
3. **A subject named in the room with no verdict is a `## Provenance` line, with its reason.** Not an omission, and not a decision either.
4. **The subject list is closed before the propagation starts.** Read the transcript once for names, write the list, then walk it. Deciding what counts as a subject while writing produces a list nobody can check against the transcript.
5. **A fact the room got wrong is corrected at write time**, superseded in place beside the old claim per constitutional 5, never silently replaced.
6. **Nothing about the repo goes on a `history.md`.** Where a page was filed, which cluster won, how the record was assembled: those are facts about the workspace, not events with a counterpart.

## The blocks every cell opens

**`## Decisions`, and the affirmation test.** A statement by one person with no affirmation from the others who own the decision is a **stated constraint**, not a decision. Write it as a constraint and say who stated it. This is the field that decides whether the company decision leg fires, and it fires only when the affirmation is explicit and only through chat.

**`## Referrals`**, [[.claude/skills/process-call/schemas/referrals.md]]. A colleague who says to call somebody they know is handing over work exactly as a counterpart does, and the warmth ladder reads the same. It is the one shared block this type opens: the counterpart-said legs, objections, voice of customer and competitive, stay off because an internal call has no counterpart.

---

## team-meeting

Convened for a subject. The most common cell.

**Extra fields**:

- **Product-vision insight** and open strategic questions. An open question the room could not answer is the trigger for the company memory leg.
- **Actions that outlive the meeting**, with an owner.
- **Narrative assets**: a phrasing worth keeping, said in passing. These are the seeds.

## eod-sync

Recurring, daily. Short by nature and the extraction is thin on purpose: what moved, what is blocked, what changes tomorrow. A long extraction on an eod-sync means it was actually a team meeting and the cell was misread.

## eow-meeting

Recurring, weekly.

**Extra fields**: what closed this week against what was planned, and what carries into next week with an owner. The gap between the two is the only durable output of this cell.

## 1to1

**Never met a real call.**

**Extra fields**:

- **What the person said about their own work**, kept separate from what was decided about it.
- **Commitments made to them**, which are the ones most often forgotten.

**This cell writes almost nothing outward.** No entity rows about the person, no seeds, no knowledge proposals. A 1to1 is a management conversation and its content is not company knowledge by default. If something in it IS, it is lifted deliberately and the lift is recorded in `## Provenance`.

## pipeline-review

A working session over the pipeline itself, account by account, whose purpose is to move what the record does not know into the record.

**Per subject, four fields**, and the fan-out contract above governs every one of them:

| Field | The rule |
|---|---|
| **The verdict**: alive, dormant, dead, or unchanged | this is the field the whole call exists to produce and the one most often left implicit |
| **What happened that the record does not hold** | each one its own typed row, dated as it HAPPENED and not as it was told |
| **What is owed and by whom**, on our side and theirs | with the date it was owed by |
| **Corrections to what the record asserts** | a pipeline review is the one call shape whose primary output is contradicting our own pages, so a correction here is expected rather than exceptional |

**The subjects nobody could answer are named.** A review that produces answers for twenty of thirty subjects and says nothing about the other ten reads as if thirty were covered.

## Output legs, all five cells

| Leg | Behaviour |
|---|---|
| summary, log and index | always |
| `sync/entity` | the fan-out. One row per subject, N writes from one call |
| company decision | only on explicit affirmation by everyone who owns the decision, and only through chat |
| company memory | an open strategic question the room could not answer. Highly gated, through chat |
| knowledge proposal | internal calls yield the most, and it is also where the inbox fills with rubbish fastest. Only decisive, through chat |
| seeds | at most two, lookup first. The narrative assets field is where they come from |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| `sync/crm` | **never on the summary itself.** A pipeline review that changes an account's state hands that change to `sync/entity`, and the CRM follows from the entity, not from the call |
| objections, VoC, competitive, feature request | off. An internal call has no counterpart to have said any of them |

## What this schema does not do

- It does not judge the call. There is no verdict on this type.
- It does not open the pitch scorecard, on any cell, for any reason.
- It does not change an account's status in the CRM or move a person between clusters. It proposes, a human runs it.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- The doer that writes every entity row of the fan-out: [[.claude/skills/sync/SKILL.md]]
- Entity clusters, the typed kinds and the timeline contract: [[03-entities/CLAUDE.md]]
- Decisions home, format and the caps: [[07-memory/CLAUDE.md]]
- Atomicity and the variation axis: [[.claude/rules/knowledge-format.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
