---
status: emergent
scope: company
description: "Research cells, the ECP interview"
last-reviewed: 2026-11-22
tags: [skills, call-summary, audience]
related: []
---

# research, one cell

Skill-private schema for `process-call`. One section per `subcase`, and today there is one.

    ecp-interview

**A type of its own, and the reason is arithmetic.** An interview programme runs dozens of these calls, and each has no account, no deal record, no stage and touches no CRM, so filing them under `prospect` would leave every file carrying an empty stage key and corrupt every pipeline read.

**This cell is written from the method and not from evidence**, and it gets rewritten from the first five.

**What separates it from `prospect / discovery`.** A discovery qualifies ONE account against our offer. An ECP interview learns about a SEGMENT and deliberately does not sell. If the conversation turns into an evaluation, the type changes and the next call is a `prospect` call.

## The blocks this cell opens

| Block | When |
|---|---|
| `## Interview` | always |
| `## Market read` | always. Learning what else they use is half the point |
| `## Pitch response` | **off by construction.** An interview where the pitch was walked stopped being an interview, and that is written in `## Provenance` as a defect of the call, not of the schema |
| `## Referrals` | always. An interviewee who names a peer with the same problem is handing over the next interview |

## `## Interview`, six fields plus three

**The questions come from the interview guide the team runs.** This cell carries the SHAPE of what an interview leaves behind, and the two are deliberately separate: the guide's wording moves independently, the fields below do not.

| Field | What you are looking for | The rule |
|---|---|---|
| **What they actually did, last time** | the specific episode, with dates and numbers | past behaviour. The whole method is one rule and this is it |
| **What it cost them** | time, money, a person, a deal | if nothing, the problem is not a problem |
| **What they tried and abandoned** | and why it did not stick | the graveyard is more informative than the wish list |
| **Who else was involved** | the committee, seen from inside their process | a segment is a shape of committee as much as a shape of company |
| **The words they use** | for the problem, for the category, for the job | verbatim, and these are the VoC. They inform the personas, which inform the messaging |
| **What they would not do** | the boundary, asked directly | the ten reasons people would not buy live here |

**Three more fields come from the interview guide, and none of them survives being reconstructed later.** They are judgements made live, so a summary written without them cannot recover them by re-reading itself.

| Field | Values | What it is for |
|---|---|---|
| **entry door** | the label the guide gives each problem, or `none` | which problem the interviewee recognised first. Across the programme it tests whether the problems the company names are the right cut |
| **ladder rung** | `complained` `looked` `workaround` `paid` | the highest rung the answers reached. It IS the measurement of the problem at that company, and `workaround` is the most valuable one available before money moves |
| **intros** | a count, plus internal or external | the acquisition channel and the health check on the interview. Below one per interview the problem is the interview and not the list |

**Per assumption, a verdict of `supported`, `contradicted`, `nothing` or `not asked`.** The last two never merge: one says we did not look, the other says we looked and found nothing, which is the same distinction the `/` sentinel draws in [[.claude/rules/knowledge-format.md]] §4.

## The mom-test triage

Every question WE asked, verbatim, in the order asked, each tagged with one of the FIVE labels. **The labels live in [[.claude/skills/process-call/schemas/pitch-response.md]] and nowhere else.**

The ratio of the good labels to the bad ones is the read on how the interview was run, and it is the number that improves fastest once it can be seen.

**The fifth label is `present-state`**: a question about a present state or a live availability is neither a past behaviour nor a hypothetical. What separates the fifth from a hypothetical is that its answer is CHECKABLE. A question that still fits no label is tagged `/` and named in `## Provenance` rather than forced into the nearest one.

**One hypothetical is sanctioned and only one.** The closing question of the guide asks what the perfect solution would look like, and it is legal because it sits LAST, is anchored to problems they already named, and is harvested for language rather than for a verdict. Anywhere earlier it is the bad kind. Tag it `hypothetical` anyway and note the sanction: the ratio stays honest and the exception stays visible.

**The triage runs on buyer-facing calls only**, `prospect` and `research/ecp-interview`. On an advisor or an investor it aims at the wrong target, because an advisor is engaged precisely to give opinions.

## Output legs

| Leg | Behaviour |
|---|---|
| summary, log and index | always |
| voice of customer to `06-learning/voice-of-the-market/voice-of-customer/` | **the heavy leg of this type**, append-only. The words field is the whole product of an interview |
| `## Market read` to `06-learning/competition/competition-encountered/` | append-only, always |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |
| `sync/entity` | the person and their company, notability gated. An interview subject who will never buy still passes if the segment recurs |
| knowledge proposal | segmentation findings, and this is the one type where they are expected rather than rare. Still only decisive, still through chat |
| seeds | at most two, lookup first |
| `sync/crm` | **off.** No deal record, no pipeline, no stage |
| objections, feature request, company decision | off |

## What this schema does not do

- It does not qualify an account. That is `prospect / discovery`.
- It does not write the segmentation. It feeds it. The segments live in `01-foundations/02-audience/` and arrive through the inbox.
- It does not judge the call against an objective.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- Competitive alternative and market intel: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- The type it is bounded against: [[.claude/skills/process-call/variants/prospect.md]]
- Where the segments it feeds are written: [[01-foundations/02-audience/README.md]]
- The company learning files and what makes a lesson a candidate: [[06-learning/CLAUDE.md]]
- What real runs taught about the triage labels: [[.claude/skills/process-call/memory.md]]
