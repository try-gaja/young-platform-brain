---
status: emergent
scope: company
description: "Networking cells, three steps of one relationship"
last-reviewed: 2026-11-22
tags: [skills, call-summary]
related: []
---

# networking, three cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    intro . explore . nurture

**Three steps of one relationship, deliberately generic.** Networking is the type where the extraction changes least between cells, so the grid stays coarse on purpose rather than inventing distinctions the archive does not show.

**What separates this type from `prospect`.** No deal record. The moment a deal record is created the conversation becomes a `prospect` call, which is the same boundary the department split runs on.

## The blocks these cells open

| Block | When |
|---|---|
| `## Relationship` | every cell |
| `## Market read` | `explore` always, other cells on content |
| `## Pitch response` | on content. The pitch reaches network contacts often, and `stake` is normally `none` |
| `## Referrals` | every cell. It is the output this type exists to produce |

## `## Relationship`, four fields

| Field | What you are looking for | The rule |
|---|---|---|
| **Why this contact matters longitudinally** | what they can do for us that nobody else can | one sentence. If it cannot be written, the contact does not pass the notability gate and the summary is the whole record |
| **Warm leads named** | people and companies, each one an entity row through `sync/entity` | the fan-out contract of the internal schema applies |
| **Ecosystem and programme intel** | accelerators, events, funds, communities, who is doing what | with dates |
| **What they asked of US** | the half nobody records, and the half that decides whether the relationship survives | with an owner if we agreed to anything |

---

## intro

First conversation.

**Extra field**: how the introduction happened, so the path is reproducible.

## explore

Looking for the specific thing we could do together. `## Market read` is on.

**Extra fields**: what was proposed, by whom, and what would have to be true for it to happen. A collaboration nobody costed is not a proposal.

## nurture

Recurring, no specific ask on the table.

**Extra field**: what changed on their side since last time. This cell exists to keep a relationship warm, and the only durable output is a dated fact about them.

## Output legs, all three cells

| Leg | Behaviour |
|---|---|
| summary, log and index | always |
| `sync/entity` | the person, plus one row per named lead. Notability gated per subject |
| seeds | at most two, lookup first |
| `## Market read` to `06-learning/competition/competition-encountered/` | when the block opened |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| knowledge proposal | rare, only decisive |
| `sync/crm`, objections, VoC, feature request, company decision | off |

## What this schema does not do

- It does not create a deal. A network contact who becomes a buyer gets a deal record and the next call is a `prospect` call.
- It does not judge the call. There is no verdict on this type.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- The fan-out contract for named subjects: [[.claude/skills/process-call/variants/internal.md]]
- Competitive alternative and market intel: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
- The month files the market read is appended to: [[06-learning/CLAUDE.md]]
