---
status: emergent
scope: company
description: "Vendor cells, someone selling to us"
last-reviewed: 2026-11-22
tags: [skills, call-summary]
related: []
---

# vendor, three cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    evaluation . negotiation . renewal

**A vendor sells TO us.** That is the whole test, and it is the one the type gets wrong: a counterpart who sells FOR us is a channel relationship and not this. A counterpart who resells for us is sometimes filed here for lack of a better row. The `partner` type that would hold it is **deferred**, so the mismatch is recorded rather than smoothed, and a call whose counterpart resells for us carries a `## Provenance` line saying the row was chosen for lack of a better one.

**A vendor call is also a sales call watched from the other chair**, which is why the extraction keeps what they did to us. It is the cheapest sales education in the archive and nothing else captures it.

## The blocks these cells open

| Block | When |
|---|---|
| `## What they sell` | every cell |
| `## Their sales motion` | every cell |
| `## Market read` | on content. A vendor knows their own category better than we do |
| `## Referrals` | every cell. A vendor sells into the same rooms we do |

## `## What they sell`, four fields

| Field | What you are looking for | The rule |
|---|---|---|
| **What it does and at what price** | the number, the unit and the term | never "reasonable" |
| **What it would replace** | on our side, named | if nothing, this is a new line of spend and that is the finding |
| **What they refused** | a capability, a term, a discount, and how fast | the speed of a refusal says whether it is structural or negotiable |
| **The decision we owe them, and by when** | with an owner | a vendor conversation with no owed decision is a demo we sat through |

## `## Their sales motion`, three fields

| Field | What you are looking for |
|---|---|
| **What worked on us** | the question, the framing, the proof that moved the room |
| **What did not** | and why we did not buy it |
| **What they did with an objection** | verbatim where possible. This is the field worth reading back later |

---

## evaluation

We are looking at it.

**Extra field**: what we would have to change to adopt it, in process and not only in tooling.

## negotiation

Terms on the table.

**Extra fields**: what each side proposed, what was agreed, and what is still open with a date. Same discipline as the prospect negotiation cell, from the other chair.

## renewal

Continuing or leaving.

**Extra fields**: what we actually used against what we paid for, and whether the alternative was priced. A renewal signed without pricing the alternative is a renewal nobody negotiated.

## Output legs, all three cells

| Leg | Behaviour |
|---|---|
| summary, sync/entity, log and index | always |
| company decision | adopting or dropping a vendor is a company decision when it changes what a team does daily. Through chat, only when decisive |
| `## Market read` to `06-learning/competition/competition-encountered/` | when the block opened |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| `## Their sales motion` | stays in the summary. It leaves it only when the same move is seen twice, and then as a knowledge proposal |
| seeds | at most two, lookup first |
| `sync/crm`, objections, VoC, feature request | off. We are the buyer here |

## What this schema does not do

- It does not judge the call against an objective.
- It does not hold a reseller or channel relationship. That is the deferred `partner` type.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- Competitive alternative and market intel: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- The stack, which vendor fills each role: [[.claude/tools/connections.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
- The month files the market read is appended to: [[06-learning/CLAUDE.md]]
