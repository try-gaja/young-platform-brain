---
status: emergent
scope: company
description: "Pitch scorecard schema, gated on pitch-delivered"
last-reviewed: 2026-11-22
tags: [skills, objections, call-summary]
related: []
---

# pitch-response, what a call says about the pitch

Skill-private schema for `process-call`. It produces the scorecard section of a call summary.

**Read this first.** The scorecard records how a room reacted, and it cannot say the reaction was correct: the reference is the company's own pitch, in [[02-wiki/01-product-marketing/01-context/01-messaging/elevator-pitches.md]] once it is written. Until then the scorecard is how the pitch gets written, not something that waits for it.

## When this schema opens

Gate: `pitch-delivered: yes`, resolved at stop 0 of the skill beside the call type and independent of it.

**The gate is not the type.** The pitch reaches advisors, candidates, network contacts and investors, not only prospects, so a scorecard keyed on `type: prospect` would miss most of those readings. An advisor says out loud what a prospect keeps to themself, which makes those the readings worth having.

`pitch-delivered: no` means the pitch was not walked in this call. The whole schema stays shut and the summary carries no scorecard section. A discovery call where we only listened is a legitimate `no`.

## The five sections

Order is fixed. A section with nothing in it carries `/`, the gap sentinel: we looked and there was nothing. Blank means nobody looked, and the two must stay distinguishable.

### 1. Did the value land

Verdict, one of `perceived | partial | missed`, plus exactly ONE verbatim quote that proves it, plus the stake of the person who gave it.

    verdict: perceived | partial | missed
    stake:   high | medium | none
    evidence: "<verbatim>"

**The stake field.** `high` means they hold budget and can sign. `none` means agreeing costs them nothing: an advisor already committed, a candidate being recruited, a contact doing us a favour. Without it a cross-call read over the verdict alone can report a pitch that is landing when it is being humoured. The verdict without the stake is not wrong, it is unweighable.

**The verdict is written TWICE, and the second one is the point.** Once here with its quote, which is the evidence, and once in the summary frontmatter as `pitch-verdict:`, which is the index. Without the frontmatter copy the cross-call read is a grep over prose; with it, it is a frontmatter scan, the same machine `reindex.py` already runs for the catalog.

A verdict with no quote is an opinion: do not write it, record the leg as a STOP instead. The quote is theirs, never ours, and never paraphrased inside the quote marks.

- `perceived` they restated the value in their own words, unprompted.
- `partial` they got one part and missed another, or they agreed without being able to say back what it does.
- `missed` they mapped it onto something else, usually a category they already know.

### 2. What we asked

The questions WE put, verbatim, in the order they were asked.

**Mom-test triage.** Tag each question with one of five labels. They are `past-behaviour`, `present-state`, `commitment`, `hypothetical` and `compliment-fishing`, and the first three are the good ones.

The ratio of the good labels to the bad ones is the read on how we ran the call, and it is the number that improves fastest once you can see it.

**This block is the home of the labels**, and the research cell points here. `present-state` is the fifth: a question about a present state or a live availability is neither a past behaviour nor a hypothetical.

**The triage runs on buyer-facing calls only**, `prospect` and `research/ecp-interview`. On an advisor or an investor the gate is wrong rather than the call: an advisor is engaged precisely to give opinions, so running the labels there would flag the good questions as bad.

### 3. What they asked

Their questions, verbatim.

This is the most honest signal in the call. A question reveals the model they built of what we do, and it reveals it without them performing politeness. Where sections 1 and 2 need judgment, this one is transcription.

### 4. Objections

Verbatim, plus who said it and the date.

Every objection is also appended to `06-learning/voice-of-the-market/objections/{YYYY-MM}-objections.md`, one month file whoever was in the room, rather than one file per objection. Recurrence is the whole value of an objection log, and a rolling file makes it visible by reading as well as to `distil`. Each row names the organisation and the role that raised it, because an objection becomes a candidate only when a second organisation raises it, per [[06-learning/CLAUDE.md]].

### 5. What was not understood

Where they restated it wrong, where they asked the same thing twice, where they went quiet after an answer.

Different from section 1: a value can land while a mechanism stays opaque. This section is what gets fixed in the deck, section 1 is what gets fixed in the positioning.

## Where the output lands

| Piece | Home | Why there |
|---|---|---|
| the whole scorecard | a `## Pitch response` section of the call summary in `09-sources/call-summaries/` | it derives from that call and from nothing else. Splitting it would make correcting one verdict a two-file edit |
| the verdict and the stake | `pitch-verdict:` and `pitch-stake:` in that summary's frontmatter | the body carries the evidence, the frontmatter carries the index, and the index is only readable when both travel together |
| objections | `06-learning/voice-of-the-market/objections/{YYYY-MM}-objections.md`, appended | company capture. It becomes a candidate on the second ORGANISATION and is counted onto [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]] by `distil` |

**The cross-call read has no home, because it is a QUESTION and not a document.** "Is the pitch landing" is answered by scanning `pitch-verdict:` across the summaries, the way `reindex.py` already scans frontmatter for the catalog. A monthly roll-up file would be a cache of a query over files that are already the source of truth, and a cache nobody rebuilds is a page that lies. `09-sources/` is SEARCHED by contract, which is exactly this use.

What the read CONCLUDES does have a home, and it is not here. A recurring objection is counted onto the objection library and promotes from there at the operator's quarterly pass. A decision taken because of it goes to `07-memory/decisions/`. Neither is a scorecard, both are earned.

## What this schema does not do

- It does not name a deal stage. [[.claude/skills/process-call/variants/prospect.md]] owns that.
- It does not judge the call outcome against its objective, which is a different question from whether the value landed.
- It does not write to `01-foundations/` or `02-wiki/`. A pattern that recurs goes through `08-inbox/knowledge/`.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- Gap sentinel, ground fields, absolute dates: [[.claude/rules/knowledge-format.md]]
- The company learning files and their decay: [[06-learning/CLAUDE.md]]
- Where a recurring objection is counted: [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]]
- The company's own pitch, the reference the verdict reads against: [[02-wiki/01-product-marketing/01-context/01-messaging/elevator-pitches.md]]
- Evidence contract for summaries: [[09-sources/CLAUDE.md]]
- Stage-aware extraction, the other axis: [[.claude/skills/process-call/variants/prospect.md]]
