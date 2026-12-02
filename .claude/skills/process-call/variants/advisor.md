---
status: emergent
scope: company
description: "Advisor cells, split by inside or outside the perimeter"
last-reviewed: 2026-11-22
tags: [skills, call-summary]
related: []
---

# advisor, five cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    courting . onboarding . review . office-hours . intro-brokering

## The boundary against `internal`, and it is the role in the room, not the badge

An advisor who executes our work is `internal` for that call. An advisor who judges our work is `advisor`. The badge does not decide, because the same person can hold both roles: an advisor who opens and carries a partnership negotiation on the company's behalf is doing its work, not judging it.

> Is the counterpart DOING our work in this room, or JUDGING it?

`onboarding` and `intro-brokering` have never met a real conversation.

## The axis the cells actually encode

Inside or outside the perimeter, because it changes what may be said in the room and what the answer is worth.

| | Inside | Outside |
|---|---|---|
| Who | committed, under an agreement or equity | a candidate we are courting |
| What we show | raw artifacts, unfinished work | the pitch |
| What their reaction measures | the artifact | **the market** |

## The blocks these cells open

| Block | When |
|---|---|
| `## Guidance` | every cell |
| `## Pitch response` | `courting` only. On a committed advisor the scorecard would read `stake: none` every time and pollute the cross-call read |
| `## Market read` | `courting` always, other cells on content |
| `## Referrals` | every cell. An advisor's network is the asset, and the names they hand over are the reason the relationship exists |

## `## Guidance`, four fields

| Field | What you are looking for | The rule |
|---|---|---|
| **What they said we are getting wrong** | verbatim, and the harsher the better | this is the entire reason the relationship exists. A summary that records only the encouragement wasted the hour |
| **The framework or reference they handed us** | named, so it can be found later | a framework mentioned and not named is lost |
| **What they were wrong about** | where their read is out of date, or built on a company that is not ours | kept, not deleted. An advisor is not an oracle and the disagreement is evidence |
| **Engagement level** | what they actually committed to, if anything | a next call is not a commitment. A named introduction is |

---

## courting

A potential advisor, and we are the ones being evaluated.

**`## Pitch response` is ON and `stake` is normally `medium`**: they have reputation on the line, not money.

**Extra fields**:

- **What they want in return**, asked or implied: equity, a fee, deal flow, curiosity.
- **What would make them say yes**, in their words.

## onboarding

**Never met a real call.** Terms, scope and cadence of the advisory relationship.

**Extra fields**: what they will and will not do, the cadence, the compensation, and what they are allowed to see. That last one is the field nobody writes and the one that decides what the next call may contain.

## review

A committed advisor taking apart an artifact we produced. The most common cell.

**Extra fields**:

- **What survived the review and what did not**, item by item against the artifact.
- **Which claim they falsified, and with what**.

**The output of this cell is usually not a call summary.** It is a change to the artifact, and the summary points at it rather than restating it.

## office-hours

A recurring open check-in where they set the agenda.

**Extra field**: what THEY are seeing in the market right now, unprompted. This cell is where market intel arrives without being asked for.

## intro-brokering

**Never met a real call.** They are opening doors.

**Extra fields**: who, to whom, warm or cold, and whether they will make the introduction or we should. Each named person is an entity row through `sync/entity`, and the fan-out contract of the internal schema applies.

## Output legs, all five cells

| Leg | Behaviour |
|---|---|
| summary, sync/entity, log and index | always |
| `## Market read` to `06-learning/competition/competition-encountered/` | on `courting` always, elsewhere when the block opened |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| company decision | only when a ruling was actually taken by us in the room. An advisor recommending something is not a decision |
| company memory | an open strategic question they raised that we could not answer |
| knowledge proposal | only decisive |
| seeds | at most two, lookup first. An advisor call is one of the richest sources |
| `sync/crm`, objections, VoC, feature request | off |

## What this schema does not do

- It does not judge the call against an objective, and it never scores a committed advisor on the pitch.
- It does not turn advice into truth. A recurring recommendation goes through `08-inbox/knowledge/` like anything else.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- Pitch scorecard and its stake field: [[.claude/skills/process-call/schemas/pitch-response.md]]
- Competitive alternative and market intel: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- The sibling type this one is bounded against: [[.claude/skills/process-call/variants/internal.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
- The month files the market read is appended to: [[06-learning/CLAUDE.md]]
