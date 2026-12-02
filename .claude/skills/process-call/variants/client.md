---
status: emergent
scope: company
description: "Client cells, one per moment of the delivery"
last-reviewed: 2026-11-22
tags: [skills, client, call-summary]
related: []
---

# client, eight cells

Skill-private schema for `process-call`. One section per `subcase`, and the skill opens ONLY the section of the current one.

    kickoff · onboarding · training · working-session · qbr · escalation · renewal · churn

**The evidence base is thin, stated so the thinness is legible.** The empty cells are written from the shape of the delivery we actually run, not from imagination about it, and each one says what it has never met. Rewrite a cell from its first real call rather than trusting it.

**Two vocabularies that are not the same list.** The client subcase is a moment of OUR delivery. It is not the client's own call-type taxonomy, which is a thing we may design FOR them inside an engagement: a working session that designs their discovery call is still a `working-session`. The test is whose process the call is about.

**The method is not here.** Delivery method lives in [[02-wiki/05-customer-success/README.md]] and each engagement's instance lives at `04-customers/{slug}/`. This file owns the SHAPE.

## The blocks these cells open

| Block | When |
|---|---|
| `## Account health` | every cell. The one block that never turns off on a live client |
| `## Adoption` | `kickoff`, `onboarding`, `training` |
| `## Expansion` | `working-session`, `qbr`, `renewal` |
| `## Market read` | never by default. Opens on content when a client names what else they are evaluating, and the reason goes in `## Provenance` |
| `## Pitch response` | only on an expansion pitch to a new buying centre. Product education inside delivery is not a pitch |
| `## Referrals` | every cell. A client who is getting value is the densest source of names we have |

## `## Account health`, four fields, cap 150 words

Shared by all eight cells, because a live account is either getting healthier or it is not and every call says which.

| Field | What you are looking for | The rule |
|---|---|---|
| **Who is using it, and who is not** | by name and by role, not "the team" | the seller who is not adopting a core surface is the finding, and it is the one noticed last |
| **What moved since last time** | and what did not | the second half is the one that predicts churn |
| **Risk** | champion going quiet, a stakeholder change, a reorganisation, a renewal date approaching | with the date it becomes a problem |
| **Who is the internal owner** | the person who runs this without us | an engagement with no internal owner churns, and this field is where that is seen early |

## `## Adoption`, three fields

| Field | What you are looking for |
|---|---|
| **What was set up, what is blocked** | with the blocker NAMED and OWNED. A blocker with no owner is not a blocker, it is a complaint |
| **Who was trained on what, and who was absent** | absence is the datum |
| **First reactions to the real product** | as opposed to the demo. This is where the demo gets audited by reality |

## `## Expansion`, three fields

| Field | What you are looking for |
|---|---|
| **Outcomes with numbers** | the raw material for proof, and the thing most often left in a transcript |
| **Signals** | another team, another market, another use case named out loud |
| **Seats and licences** | current count, planned change, and who decides it |

---

## kickoff

Day one of the engagement.

**Extra fields**, on top of the blocks above:

- **What they expect to get, in their words**, and whether it matches what was sold. A gap here on day one is the single best predictor of a bad engagement.
- **Who is actually in the room for delivery**, as opposed to who signed.
- **Their success criteria**: how they will tell in ninety days. Push for something countable.
- **Constraints**: access, tooling, security review, holidays, anyone who has to approve.
- **The first deliverable and its date.**

## onboarding

Setup and first contact with the real product. The blocks above carry it: `## Adoption` is the substance and `## Account health` is the read.

**Extra field**: requests and gaps, what they asked for that does not exist. Each one is a feature request and goes to the leg below.

## training

**This cell has never met a real call.** Written from the shape of the two beside it. Rewrite it from the first one.

**Extra fields**:

- **What was taught and what stuck**: ask them to do it, never ask whether they understood.
- **Where they got stuck**, verbatim. A stuck point that repeats across clients is product work, not training work.

## working-session

A recurring session with a live client that is neither kickoff, onboarding nor training. The most common cell on a healthy account.

**Extra field**: what was DESIGNED in the room and what left as homework, kept apart.

## qbr

**Never met a real call.** A scheduled review of the engagement with the people who pay for it, as opposed to the people who use it.

**Extra fields**:

- **What was promised at signature, against what was delivered**, item by item, with the gap named.
- **The number they will quote internally** to justify the spend. If nobody can say it, that is the finding.
- **Who was in the room from their side**, and whether the economic buyer showed up. A QBR the buyer skips is a renewal risk with a date on it.
- **What they want next quarter**, in their words.

## escalation

**Never met a real call.** Something broke, or somebody is unhappy enough to call a meeting about it.

**Extra fields**:

- **What actually happened**, reconstructed with dates, kept separate from how it was received.
- **What it cost them**, in their words and in numbers where they give any.
- **What we committed to**, with an owner and a date, and what we explicitly did NOT commit to.
- **Whether the relationship or the product is the problem.** Two different repairs, and they are told apart by whether the same event would have been forgiven three months earlier.

## renewal

**Never met a real call.** The conversation about continuing, with money on the table.

**Extra fields**: everything in `## Expansion`, plus the terms they want changed, plus who signs the renewal and whether that is the same person who signed the first time. A renewal signed by a different person is a new sale wearing a renewal's clothes.

## churn

**Never met a real call.** They are leaving, or telling us they might.

**Extra fields**:

- **Why, in their words**, verbatim first, our reading second, and the two never blended.
- **When the decision was actually taken**, which is almost never the date they told us.
- **What would have changed it**, asked directly.

**The win-loss read is NOT written here**, same rule as the prospect negotiation cell. One line in `## Provenance` says a read is available and on which account, and `win-loss` writes it on the operator's command.

## Output legs, all eight cells

| Leg | Behaviour |
|---|---|
| summary, sync/entity, log and index | always |
| `sync/crm` | the call log and the contact next steps only. **No stage move**: a client is not in the deal pipeline, and an expansion is a NEW deal proposed and never opened automatically |
| feature request | to `06-learning/product/feature-requests/{YYYY-MM}-feature-requests.md`, append-only, company tier, each item dated and carrying the client name |
| voice of customer | to `06-learning/voice-of-the-market/voice-of-customer/{YYYY-MM}-voice-of-customer.md`, append-only. A live client saying what the product is for is the highest-grade voice of customer we get |
| objections | **normally off.** Delivery friction from somebody who already bought is not resistance to buying, and putting it in the objections log corrupts a file whose only value is counting what prospects say before they sign |
| company decision, company memory, knowledge proposal | only when decisive, and through chat |
| seeds | at most two, lookup first |
| competitive | to `06-learning/competition/competition-encountered/{YYYY-MM}-competition-encountered.md`, only if `## Market read` opened |
| `## Referrals` to the entity layer | at `introduction-offered` or `name-usable`, per the block's own rule. `mentioned` stays in the summary alone |

## What this schema does not do

- It does not judge the call. There is no verdict on a client call.
- It does not change the account's status in the CRM. It proposes, a human runs it.
- It does not write the delivery artifacts. Those live in `04-customers/{slug}/` and are written by the delivery work, not by a call summary.

## References

- The skill that consumes this: [[.claude/skills/process-call/SKILL.md]]
- The three shared blocks: [[.claude/skills/process-call/schemas/market-read.md]], [[.claude/skills/process-call/schemas/pitch-response.md]] and [[.claude/skills/process-call/schemas/referrals.md]]
- Delivery method, the clock of the METHOD and not of the instance: [[02-wiki/05-customer-success/README.md]]
- The engagement instance, one folder per client: [[04-customers/CLAUDE.md]]
- The company learning files, feature requests and voice of customer: [[06-learning/CLAUDE.md]]
- Entity clusters and the notability gate: [[03-entities/CLAUDE.md]]
