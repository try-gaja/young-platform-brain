---
status: emergent
scope: company
description: "Investor cells, one per step of the raise"
last-reviewed: 2026-11-22
tags: [skills, call-summary, pipeline]
related: []
---

# investor, five cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    intro . deep-dive . partner-meeting . due-diligence . term-sheet

**A raise is a pipeline and it is not the sales pipeline.** Its own stages, its own record, its own stage vocabulary, and `sync/crm` writes it into a dedicated investor pipeline rather than into the deal pipeline. The two share nothing except the word stage: a fund at `deep-dive` and a prospect at `demo` are not comparable and must never land in one forecast.

**The evidence base is thin.** The other four cells have never met a real conversation and say so. Rewrite each one from its first.

## The blocks these cells open

| Block | When |
|---|---|
| `## Thesis fit` | every cell |
| `## Pitch response` | `intro`, `deep-dive`, `partner-meeting`. **This is the type where the scorecard is worth most**, because `stake` is high by construction: an investor deciding whether to spend is exactly the reader the scorecard was built for |
| `## Market read` | every cell. An investor has seen twenty companies in this space this quarter and will tell you about them for free |
| `## Referrals` | every cell. Introductions are the thing investors offer first and we record last |
| `## Asks` | every cell |

## `## Thesis fit`, five fields

| Field | What you are looking for | The rule |
|---|---|---|
| **Their thesis, in their words** | what they invest in and why | verbatim. A thesis paraphrased becomes whatever we wanted to hear |
| **Cheque size and stage** | the range and where in it we would sit | with the number, never "early stage" |
| **What they liked** | the specific part, named | never averaged |
| **What worried them** | and whether they said it or we inferred it | the two kept apart, always |
| **Where we do not fit** | the mismatch, stated | a fund that says no for a structural reason is a fact worth more than a maybe |

## `## Asks`, three fields

| Field | What you are looking for |
|---|---|
| **What they asked to see next** | a metric, a deck section, a customer reference, a technical session. Each one becomes an action with an owner and a date |
| **Intros they offered** | to whom, and whether they will make it or we should |
| **Who decides after them** | the partner, the committee, the date it sits |

---

## intro

First conversation.

**Extra field**: how they found us, or who introduced us, because the warm path is the only reproducible part of a raise.

## deep-dive

**Never met a real call.** The second conversation, where the product and the numbers are actually examined.

**Extra fields**: which numbers they asked for, and which ones we could not produce in the room. The second list is the work.

## partner-meeting

**Never met a real call.** The pitch to the full partnership, where the person who has been talking to us becomes our advocate rather than our audience.

**Extra fields**: who in the room was hostile and on what, and whether our champion answered it or we did. A champion who lets us defend ourselves in a partner meeting is not a champion yet.

## due-diligence

**Never met a real call.** Documents, references, technical review.

**Extra fields**: every item requested, with its owner and the date it is owed. This cell produces a list, not a narrative, and the list is the output.

## term-sheet

**Never met a real call.** Terms on the table.

**Extra fields**: valuation, dilution, board, liquidation preference, vesting, and what each side proposed against what was agreed. Nothing here is written from memory and nothing is inferred from a tone.

**Every number in this cell is verified before it leaves the file.** [[.claude/rules/skill-format.md]] requires it of anything investor-facing, and a term misremembered by one clause is a term misremembered.

## Output legs, all five cells

| Leg | Behaviour |
|---|---|
| summary, sync/entity, log and index | always |
| `sync/crm` | the **investor pipeline**, never the deal pipeline. The stage moves only when the next step was actually scheduled in this call |
| `## Market read` to `06-learning/competition/competition-encountered/` | append-only, always. An investor read is the cheapest market intel we buy |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| company memory | an open strategic question a fund raised that we could not answer. Highly gated, through chat |
| company decision | rare, and only on explicit affirmation |
| knowledge proposal | only decisive |
| seeds | at most two, lookup first |
| objections, VoC, feature request | off. A fund is not a buyer of the product |

## What this schema does not do

- It does not judge the call against an objective. There is no verdict line on this type either: the `## Asks` list is what a reader needs and it cannot be faked.
- It does not write to a fundraising project. What one fund said goes on that fund's entity page; a pattern that recurs across funds goes through `08-inbox/knowledge/`.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- Pitch scorecard and its stake field: [[.claude/skills/process-call/schemas/pitch-response.md]]
- Competitive alternative and market intel: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- What one fund has already told us: `03-entities/org/{slug}/` and the partner's `03-entities/people/investors/{slug}.md`
- The month files the market read is appended to: [[06-learning/CLAUDE.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
