---
status: emergent
scope: company
description: "The chain from a deal record to a close"
last-reviewed: 2026-09-04
tags: [sops, pipeline]
related: []
---

# deal-chain, from a deal record to a close

> The conductor, not the orchestra. It orders the SKILLS and carries zero logic. The stage map, the discovery method, the objection method and the packaging each live in one page and are opened by the stop that needs them, never restated here.

**This chain starts where [[.claude/sops/prospecting-chain.md]] ends**, at the deal record, and the two files never overlap on a stop.

## 1. Entry contract

**A deal record exists.** The instant is machine-readable and it is the same one the boundary between GTM and sales is drawn on: a deal is created at Discovery-scheduled and never before.

**The entry is agnostic about how the account got here.** Outbound through [[.claude/sops/prospecting-chain.md]], inbound straight to a booked call, a referral, a warm intro, a conversation that started at an event. The chain does not branch on the origin: stop 1 carries two modes and the second one exists precisely for an account that arrives with no POV behind it.

## 2. The stops

| # | Skill | Produces, and where it lands | Skip condition |
|---|---|---|---|
| 1 | `research/meeting-prep` | the two-minute brief: hypothesis, attendees mapped to their seats, discovery questions, likely objections, red flags. At `03-pipeline/{slug}/` on the desk | never skipped on a first call. On a recurring call inside a live thread the brief is the DELTA since the last one, not a rebuild |
| 2 | `process-call` | the dated summary in `09-sources/call-summaries/`, then the propagation bundle the skill declares: entity page, typed `history.md`, CRM, the content seeds. The learnings of the call wait for the weekly `call-mining` run | the conversation left no transcript and no notes. A call nobody recorded still owes the entity a typed line |
| 3 | `recap` | the recap drafts within 30 minutes of the call: the group email on the recap template, the single-thread note, the above-the-line note. Never sent by a skill | the call was internal, or the next step was agreed live and needs no written record on their side |
| 4 | `next-move/sales` | the next move on the deal, in chat: the gap to advance, the multi-thread map, the move for the scenario in front of it | not a linear stop. It fires on a CADENCE and on an EVENT, never because stop 3 finished |
| 5 | `win-loss/deal` | one read of the deal, dated by its close, in `06-learning/win-loss/win-reasons/` or `loss-reasons/` | the deal is not closed. It fires once, at Closed Won or Closed Lost, and never mid-cycle |

**Stop 4 is the one that does not queue.** The weekly review, the multi-threading and the critical scenarios are the same skill because they are the same question asked at three cadences: what is missing to advance. A deal sitting between calls is inside stop 4, not between stops.

### Beside the stops

They take no handoff from the stop before them, so they sit outside the numbered list:

- `call-review`, after stop 2, on the same transcript: the call coached against the method for its stage, the discovery script and the qualification method on a discovery call.
- `proposal-builder`, when stop 4 names the proposal or the RFP answer as the move.
- `forecast` and `one-to-one-prep`, on the manager's cadence beside stop 4.
- `customer-handoff` at the Closed Won exit, which writes the charter, then `renewal-radar`, and `churn-prevent` for a customer at risk.

## 3. sync/crm, the same write layer

Identical to its role in [[.claude/sops/prospecting-chain.md]] and not redefined here. What is specific to this chain: the deal record itself, the Stage advance, the deal note and the ownership handoff when the advance clears Discovery are all writes, so they belong to `sync/crm` and to no stop above it.

## 4. Stop 5 does not close the loop, and that is deliberate

`win-loss` is a terminal stop and the honest reading of it is that this chain has no closing leg yet.

**Why it is a stop.** The SOP is funnel-ordered and a close is a funnel moment. Leaving it out means no flow in this repo names the skill, and a doer nobody's chain names is a doer nobody fires.

**Why it does not close anything.** [[.claude/rules/sop-format.md]] section 1 tests a chain by whether skill A produces what skill B consumes. Stop 5 consumes what the deal produced and hands to nobody: its own boundary refuses to re-weight the scoring, the signals or the audience on a single deal, because acting on n=1 over-fits. The row and the observation accumulate until there is deal volume, and the re-weighting pass that would feed them back into [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]] and [[02-wiki/02-demand-generation/01-context/02-signals/signal-library.md]] belongs to a learning loop with that volume behind it, not to this chain.

**So the comparison that matters is [[.claude/sops/content-chain.md]]**, which closes on every post because its feedback arrives per artifact. This one cannot, because a deal is not a post: there are too few and each one takes months. Stated here so nobody reads the missing arrow as an omission.

## 5. Exits

| Exit | What happens | Where the account goes |
|---|---|---|
| **Closed Won** | the desk folder is promoted whole from `03-pipeline/{slug}/` to `04-customers/{slug}/` per [[04-customers/CLAUDE.md]] | delivery, whose METHOD lives in [[02-wiki/05-customer-success/README.md]] and whose instance lives in the customer folder |
| **Closed Lost** | stop 5 fires, then the account returns to nurture with a re-engagement trigger named | back to the suspended state of [[.claude/sops/prospecting-chain.md]]. A trigger firing on it re-enters that chain, never this one |
| **Stalled past the scenario ladder** | stop 4 moves it to Uncommitted with a specific reconnect date | same as Closed Lost, without the analysis, because nothing closed |

## 6. The return legs

Three: the field lessons land in the company layer, where a second account can count them, and the seeds on the desk of the operator who was in the room:

- **Objections** to `06-learning/voice-of-the-market/objections/{YYYY-MM}-objections.md`, written once a week by `call-mining`, stop 1 of [[.claude/sops/learning-chain.md]], per [[06-learning/CLAUDE.md]].
- **Verbatim voice of the customer** to `06-learning/voice-of-the-market/voice-of-customer/{YYYY-MM}-voice-of-customer.md`, same rule.
- **Content seeds** to `12-workspace/05-inbox/{YYYY-MM}-seeds.md`, which is the entry contract of [[.claude/sops/content-chain.md]].

A lesson reaches its kind's wiki page only when a second organisation repeats it, counted by `distil/learning` at stop 3 of [[.claude/sops/learning-chain.md]], per [[06-learning/CLAUDE.md]].

## 7. Audit trail

Per run: which stops fired, which were skipped and on which condition, which documents each one opened, the Stage the deal held before and after, what the write layer flushed, and which of the three return legs produced something. Stop 4 additionally reports the gap to advance it named and whether the previous week's gap closed.

## References

- The contract this file obeys: [[.claude/rules/sop-format.md]]
- The method of the deal, department side: [[02-wiki/03-sales-enablement/README.md]]
