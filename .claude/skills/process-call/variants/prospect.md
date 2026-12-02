---
status: emergent
scope: company
description: "Prospect cells, one per deal stage"
last-reviewed: 2026-11-22
tags: [skills, pipeline, call-summary]
related: []
---

# prospect, four cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

**`subcase` on a prospect call IS the CRM deal stage, one value to one value**, the slug the stage table of [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] gives it. One key, not two: a second stage key beside it drifts, and `sync/crm` reads this key to decide whether a stage moves.

    discovery · demo · proposal · negotiation

**The four cells follow the open stages of the deal record's starting model.** A company whose stages carry other names maps each open stage to the cell whose work it does, writes its own slug as the subcase, and names the mapping in one line of `## Provenance`. A stage table still empty: take the cell the call itself shows, and say the table is empty.

**`closed-won` and `closed-lost` are NOT cells.** Nobody holds a closed-won call: closing is a CRM state written from the negotiation cell, and the win-loss read is `win-loss`, variant `deal`, run on the operator's command and never from here.

**The deal record already exists in every cell below.** It is created on the event the stage table names as creating a deal, which is also where demand generation, how attention becomes a conversation ([[02-wiki/02-demand-generation/README.md]]), hands over to sales enablement, the deal ([[02-wiki/03-sales-enablement/README.md]]). A sales conversation with no deal record is not a `prospect` call: it is `research` if it is an ECP interview, and `networking` if it is anything else.

**The method is not here.** Every cell points at the wiki page that owns what to ask. This file owns the SHAPE: which fields, which blocks, which output legs. Delete `process-call` and this file says nothing true, which is the test that keeps it private.

## The blocks these cells open

| Block | Where it is defined |
|---|---|
| `## Market read` | [[.claude/skills/process-call/schemas/market-read.md]], declared by all four cells |
| `## Pitch response` | [[.claude/skills/process-call/schemas/pitch-response.md]], gated per cell |
| `## Referrals` | [[.claude/skills/process-call/schemas/referrals.md]], declared by all four cells |

Everything else is the spine, fixed for every call and declared in [[.claude/skills/process-call/SKILL.md]] section Output.

---

## discovery

The first real meeting after the booking. Method: [[02-wiki/03-sales-enablement/01-context/01-sales-process/discovery-framework.md]].

**Blocks**: `## Qualification` always, `## Market read` always, `## Referrals` always, `## Pitch response` only if the pitch was walked.

### `## Qualification`, seven fields, cap 200 words

| Field | What you are looking for | The rule that makes it useful |
|---|---|---|
| **Pain and trigger** | what is broken, and why it became urgent NOW | the trigger event is worth more than the pain. Verbatim |
| **Current stack** | what they use, what it cost, what they built themselves | a do-it-yourself stack that works is a harder competitor than a vendor |
| **Buying committee** | who signs, who runs it daily, who champions it, **who is missing from the room** | the last one is the field nobody writes and the one that decides the deal |
| **Budget and authority** | order of magnitude, and whether the person in the room can commit it | two questions, not one. They are conflated every time |
| **Success criteria** | how they will tell in ninety days whether this worked | push for something countable |
| **Fit against the ICP** | which segment of [[01-foundations/02-audience/01-icp/icp.md]], and **where it does not fit** | the mismatch is the datum. A page that only records the match cannot disqualify anything |
| **Dated signals** | hiring, funding, a stack change, a reorganisation | each one with its own date, never "recently" |

### Output legs

| Leg | Behaviour |
|---|---|
| summary, sync/entity, log and index | always |
| `sync/crm` | `discovery` to `demo` **only if the demo was booked in this call**. A good conversation is not a stage move |
| objections, voice of customer, competitive | appended to the month files of `06-learning/`, once whoever was in the room |
| knowledge proposal | only when decisive, and it goes to chat before the inbox |
| seeds | at most two, lookup first |
| referrals | the entity and the `[signal]` row on the referrer only at `introduction-offered` or `name-usable`, per the block's own rule |

Off by construction: company decision, company memory, feature request. One firing anyway is a line in `## Provenance` saying why.

### Cell STOPs

- Budget unresolved: the field is `/` plus a line in `## Provenance`. **Never estimated.**
- Committee incomplete: write who is missing. Silence reads as complete.
- Alternative not named: `/`, per the rule in the market-read block.
- No clean verbatim for a field: paraphrase and **say it is a paraphrase**. A corrupted line inside quote marks is a fabricated quote.

---

## demo

The product in front of them. Method: [[02-wiki/03-sales-enablement/01-context/05-collaterals/sales-deck-outline.md]].

**Blocks**: `## Product reaction` always, `## Market read` always, `## Referrals` always, `## Pitch response` normally on.

### `## Product reaction`, five fields, cap 200 words

| Field | What you are looking for | The rule |
|---|---|---|
| **What convinced** | name the part of the value that landed | name it, never average it. "They liked it" is not a reading |
| **What did not** | where they went flat, where they changed subject | the silence is the signal, and it is the half that never gets written |
| **What they asked to see twice** | the single most predictive line in a demo | a second look is a buying signal that costs them nothing to give and is therefore honest |
| **Objections** | verbatim, with who said it | also appended to the objections month file |
| **Who else has to see it** | decision makers not in the room | this is the demo's real output: the next room, not this one |

### Output legs

Same as `discovery`, with one change: **objections is the heavy leg on this cell** and an empty objections field on a demo is worth a line in `## Provenance` rather than a silent `/`. A demo that produced no resistance either did not reach anybody who decides, or the resistance was not asked for.

`sync/crm`: `demo` to `proposal` only if the proposal call was booked in this call.

---

## proposal

The offer on the table. Method: [[02-wiki/03-sales-enablement/01-context/01-sales-process/closing.md]], the offer in [[02-wiki/03-sales-enablement/01-context/05-collaterals/proposal-template.md]] and [[02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md]].

**Blocks**: `## Offer reaction` always, `## Buying path` always, `## Market read` always, `## Referrals` always, `## Pitch response` only when the pitch was re-walked for a stakeholder who had not heard it.

### `## Offer reaction`, four fields

| Field | What you are looking for |
|---|---|
| **Reaction to the shape** | scope, term, what they asked to remove. The removal request is where the value they do not see is named |
| **Reaction to the price** | and whether anybody put a question to it at all. Nobody asking is not agreement |
| **What they took away to read** | the document, to whom, by when |
| **What the offer was compared to** | rides into `## Market read` as the alternative, and stays here as the sentence they said |

### `## Buying path`, four fields

| Field | What you are looking for |
|---|---|
| **Who reviews it** | legal, security, procurement, finance, named |
| **How long that takes** | in their words, with a date if they give one |
| **Second-level approvers** | who says yes after the person in the room |
| **What could stop it that is not us** | a freeze, a reorganisation, a quarter boundary |

### Output legs

Same spine. `sync/crm`: `proposal` to `negotiation` when the offer is in their hands and a next conversation is booked.

**Cell STOP that matters here**: a proposal call where the price was never discussed is written as such, explicitly, in `## Provenance`. It is the most common shape of a proposal call that feels good and moves nothing.

---

## negotiation

The last cell. Method: [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-handling.md]].

**Blocks**: `## Price tension` always, `## Close plan` always, `## Market read` always, `## Referrals` always, `## Pitch response` off.

### `## Price tension`, three fields

| Field | What you are looking for | The rule |
|---|---|---|
| **Where the number sits** | theirs, ours, the gap | with the actual figures, never "close" |
| **Which kind of tension** | price against value, or a real budget ceiling | two different problems with two different answers, and they are told apart by whether the money exists at all |
| **Terms they want changed** | term length, payment, exit, SLA, data | each one with what it would cost us |

### `## Close plan`, three fields

| Field | What you are looking for |
|---|---|
| **The concrete next step, with a date on it** | no date means no close plan, and that is written rather than smoothed |
| **Who has to sign** | and whether they have ever signed something this size |
| **What is still owed by us** | with an owner and a date |

### Output legs

Same spine. `sync/crm` writes the closed state when the deal actually closes in this call, won or lost, and writes nothing when it merely feels close.

**The win-loss read is NOT written here.** It is `win-loss`, variant `deal`, run on the operator's command, because a read written by the run that just processed the losing call inherits that call's framing. What this cell owes instead is one line in `## Provenance` saying a win-loss read is available to be written and on which deal.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- Competitive alternative and market intel: [[.claude/skills/process-call/schemas/market-read.md]]
- Who the call hands us to work next: [[.claude/skills/process-call/schemas/referrals.md]]
- Pitch scorecard and its stake field: [[.claude/skills/process-call/schemas/pitch-response.md]]
- What to ask in a discovery: [[02-wiki/03-sales-enablement/01-context/01-sales-process/discovery-framework.md]]
- The stage list, the event that creates a deal and what moves it between stages: [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]]
- The department boundary: [[02-wiki/02-demand-generation/README.md]], [[02-wiki/03-sales-enablement/README.md]]
- The month files the field lessons are appended to: [[06-learning/CLAUDE.md]]
- The demo and proposal method: [[02-wiki/03-sales-enablement/01-context/05-collaterals/sales-deck-outline.md]], [[02-wiki/03-sales-enablement/01-context/01-sales-process/closing.md]], [[02-wiki/03-sales-enablement/01-context/05-collaterals/proposal-template.md]], [[02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md]]
- Gap sentinel, absolute dates, ground fields: [[.claude/rules/knowledge-format.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
