---
status: emergent
scope: company
description: "Market read block, competitive alternative and intel"
last-reviewed: 2026-11-22
tags: [skills, call-summary, pipeline]
related: []
---

# market-read, what a call says about the space

Shared block for `process-call`, opened by the cells that declare it. It is one of the three cross-cell blocks, beside [[.claude/skills/process-call/schemas/pitch-response.md]] and [[.claude/skills/process-call/schemas/referrals.md]].

**Why it is a block and not a field on one type.** The same evidence about the MARKET turns up on a sales call and on a hiring call that meets a competing product, so the answer is a block gated on CONTENT rather than a field gated on type.

## When it opens

The cell declares it: `prospect` on all four cells, `investor` on all cells, `hiring` when the candidate has built or sold in this space, `advisor` on `courting`, `networking` on `explore`.

A cell that does not declare it may still open it on content, and when it does, the reason goes in `## Provenance`. The reverse is never true: a declared block that finds nothing writes `/` and does not disappear.

## 1. Competitive alternative

The group and the form of alternative the counterpart named, the vendor when they give one, and the verbatim line that proves it.

    alternative: do-nothing | do-it-yourself | allocate-budget | /
    form:        <the form of that group, as the page names it, or />
    vendor:      <name as they said it, or />
    evidence:    "<verbatim>"

The groups and their forms are not invented here. They live in [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]]: do nothing, do it yourself, allocate budget, each with its forms, from a personal workaround to a direct competitor. How often each form is met is counted from the month files by `distil`, never stored here.

**Absence of a named alternative is `/`, never `do-nothing`.** This is the rule that decides whether the count is worth anything. `do-nothing` is written when they SAY they will do nothing, not when nobody asked. Without it the do-nothing group fills with calls where the question was never put, and the count reports a market that prefers inertia when what it is actually reporting is that we do not ask.

**More than one alternative named**, which happens on a real evaluation: write the one they are actually spending against, and name the others in the intel field below. A deal comparing us to a direct competitor while a consultant quietly holds the budget is `allocate-budget`, form hire.

## 2. Market intel

What they said about the space that is not about us. Competitor moves, pricing they have seen, what their peers are doing, a tool that died, a category word they used that we do not.

One to three items, verbatim where the sentence carries the value. Zero is a legitimate result and it is written `/`.

## Where the output lands

| Piece | Home | Why there |
|---|---|---|
| the block itself | `## Market read` in the call summary | it derives from that call |
| the alternative, appended | `06-learning/competition/competition-encountered/{YYYY-MM}-competition-encountered.md`, once whoever was in the room | company tier, append-only, the same species as an objection: a lesson about a market whose value is the count across ORGANISATIONS, so the row names the organisation and the role that said it |
| the intel | a `[fact]` row on the account's `history.md`, through `sync/entity`, when it is durable and true of that account | an item that is true of the space and not of that account goes to the same month file instead |

**`{YYYY-MM}` is the month of the CALL, never the month it is processed in.** Same rule as the objections file and for the same reason: backfilling a July call in August dates a two-month-old reading into the current window.

**Not on the entity page as a normalised field.** The count this block feeds is a count across accounts, so it wants the shape the objections month file already has, and `distil`, variant `learning`, counts both with the same machine onto the kind's wiki page.

## What this block does not do

- It does not judge the pitch. [[.claude/skills/process-call/schemas/pitch-response.md]] owns that, and the two open independently: a call can carry a competitive read with no pitch in it.
- It does not name a stage. The cell owns that.
- It does not write to `01-foundations/` or `02-wiki/`. A pattern that recurs goes through `08-inbox/knowledge/` and only when it is decisive.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- The other shared block: [[.claude/skills/process-call/schemas/pitch-response.md]]
- The groups and forms of alternative: [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]]
- The company learning files and what makes a lesson a candidate: [[06-learning/CLAUDE.md]]
- Gap sentinel and absolute dates: [[.claude/rules/knowledge-format.md]]
