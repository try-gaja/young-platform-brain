---
status: emergent
scope: company
description: "Referrals block, who a call hands us to work next"
last-reviewed: 2026-11-22
tags: [skills, call-summary, pipeline]
related: []
---

# referrals, who a call hands us to work next

Shared block for `process-call`, opened by the cells that declare it. It is the third cross-cell block, beside [[.claude/skills/process-call/schemas/market-read.md]] and [[.claude/skills/process-call/schemas/pitch-response.md]].

**Why it is a block and not a field on one type.** A name is handed over on a prospect call, on a client review, on a networking coffee and on an internal one where a colleague remembers somebody. The evidence is the same shape wherever it arrives, so the answer is a block gated on CONTENT rather than a field gated on type.

## When it opens

Every cell of every type declares it, which is what separates it from the other two blocks. A referral is the one thing any conversation can produce, and a type that never expects one still writes `/` rather than losing the field.

A declared block that finds nothing writes `/` and does not disappear.

## 1. The referral

One entry per person handed over. The company, the reason and the verbatim that proves it.

    referral:     <person, as they named them>
    at:           <company>
    warmth:       introduction-offered | name-usable | mentioned
    reason:       <the problem or the fit they named>
    already_held: <the entity page that exists, or />
    evidence:     "<verbatim>"

**`already_held` is READ, never inferred.** The lookup runs against `03-entities/` at write time, and the answer is the path or `/`. A blank field means nobody looked, which is the same rule the ground comments obey in [[.claude/rules/knowledge-format.md]] section 4.

## 2. The warmth ladder

    introduction-offered   they said they would make the introduction
    name-usable            we may say they sent us
    mentioned              a name came up and nothing was offered

**`mentioned` is not a referral and never travels as one.** It creates no entity page and no message that claims the introduction. Writing it as `name-usable` because the call went well is the error that burns the relationship that produced it, and it is not recoverable: the counterpart hears about it from the person they never offered.

**Warmth is what the counterpart SAID, not how the call felt.** The three rungs are told apart by one question, what did they actually offer, and the verbatim in `evidence` is what settles it.

## Where the output lands

| Piece | Home | Why there |
|---|---|---|
| the block itself | `## Referrals` in the call summary | it derives from that call |
| the person and the company | `03-entities/`, through `sync/entity`, **only** at `introduction-offered` or `name-usable` | a page for every name dropped in a call fills the entity layer with people nobody will contact, and the notability gate of [[.claude/rules/knowledge-format.md]] section 1 refuses it |
| the reason to reach out | the `reason` field of this block, the input `outreach` reads | it is a lead, not a truth about the account |
| the referrer, on their own page | an `[outcome]` row through `sync/entity`, the kind [[03-entities/org/_TEMPLATE/history.md]] gives a referral | who hands us work is what came of the relationship, and it is the one the account plan is missing most often |

**A `mentioned` entry lands in the summary and nowhere else.** The record keeps it, so a later call that upgrades it has something to upgrade.

## What this block does not do

- It does not qualify the referred company. The gate, the segment and the score belong to `icp-qualifier`, and a referral is an input to that and not a verdict.
- It does not write the message. `outreach` owns it, and it reads the `reason` field.
- It does not reassign an account. When `already_held` is not `/`, the block records the collision and the owner decides what happens next.
- It does not name a stage. The cell owns that.

## References

- The two blocks it sits beside: [[.claude/skills/process-call/schemas/market-read.md]], [[.claude/skills/process-call/schemas/pitch-response.md]]
- The skill that opens it: [[.claude/skills/process-call/SKILL.md]]
- The skill that writes the entity and the `[outcome]` row: [[.claude/skills/sync/SKILL.md]]
- The six kinds of a timeline row: [[03-entities/org/_TEMPLATE/history.md]]
