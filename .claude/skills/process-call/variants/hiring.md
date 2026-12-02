---
status: emergent
scope: company
description: "Hiring cells, one per step of the process"
last-reviewed: 2026-11-22
tags: [skills, call-summary]
related: []
---

# hiring, four cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    intro . technical . culture-fit . offer

**`closed-hired` and `closed-declined` are not cells**, on the same rule as the prospect type: nobody holds a closed-declined call. The outcome is a state on the person's entity page, written from the `offer` cell.

All four cells are provisional. The vocabulary is the classic one, and it changes to the company's own hiring steps once they are designed.

## The blocks these cells open

| Block | When |
|---|---|
| `## Assessment` | every cell |
| `## Market read` | **when the candidate has built or sold in this space.** This is the defect the block was created to close |
| `## Pitch response` | on content, and `stake` is `none` unless they are weighing a competing offer |
| `## Referrals` | every cell. A candidate knows who else has this problem, and they say so without being asked |

## The market-read gate, and why it is written here

A candidate who has independently built a close version of the product is filed `hiring`, correctly, because the primary relationship decides. What `hiring` could not carry is that their read is evidence about the SPACE and not only about the hire.

**It is not a new type and not a second axis.** It is [[.claude/skills/process-call/schemas/market-read.md]] opening on content, and the reason it opened goes in `## Provenance`.

## `## Assessment`, five fields

| Field | What you are looking for | The rule |
|---|---|---|
| **What they have actually done** | with dates, scale and their own role in it | past behaviour, never a description of how they work |
| **Where they are weak** | named | an assessment with no weakness is not an assessment |
| **Vision alignment** | what they think we are building, in their words | this is also a free pitch reading |
| **What they want** | money, equity, title, autonomy, a problem | asked directly, and the answer written verbatim |
| **Ideas worth keeping** | a good candidate gives away real thinking in an interview | these are seeds, and they are attributed |

---

## intro

First conversation, both sides deciding whether to continue.

**Extra field**: their current situation and what would make them move. A candidate with nothing pushing them is a long process.

## technical

Depth on the craft.

**Extra fields**: what was tested and how, what they got wrong, and how they behaved when they did not know. The last one is the field that predicts the hire.

## culture-fit

**Extra fields**: how they handle disagreement, what they need from a team, and what they said about a previous employer. The third is the most predictive and the least reliable, and it is recorded with that caveat.

## offer

Terms on the table.

**Extra fields**: what was offered, what they countered, competing offers named, and the date they have to decide. **The outcome of the process is written on the person's entity page from this cell**, hired or declined, with the reason in their words.

## Output legs, all four cells

| Leg | Behaviour |
|---|---|
| summary, log and index | always |
| `sync/entity` | the person page and its typed rows, notability gated |
| `## Market read` to `06-learning/competition/competition-encountered/` | only when the block opened |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| seeds | at most two, from the ideas field, attributed |
| `sync/crm`, objections, VoC, feature request, company decision, knowledge proposal | off by construction. A hiring conversation is not a source of company knowledge |

**One exception, and it is deliberate.** A candidate who names a structural fact about the market, a tool everybody uses, a role that has stopped existing, is `## Market read` and reaches `06-learning/` through that block, never through a knowledge proposal.

## What this schema does not do

- It does not judge the call against an objective.
- It does not decide the hire. It records what was assessed and by whom.
- It does not write anything about a person into `01-foundations/` or `02-wiki/`.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- The block behind the competitor-candidate case: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- Pitch scorecard and its stake field: [[.claude/skills/process-call/schemas/pitch-response.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
- The month files the market read is appended to: [[06-learning/CLAUDE.md]]
