---
status: emergent
scope: company
description: "The chain from a source to a booked call"
last-reviewed: 2026-09-11
tags: [sops, outbound]
related: []
---

# prospecting-chain, from a source to a booked call

> The conductor, not the orchestra. This file orders the SKILLS and carries zero logic. What a gate verdict means, how the Fit score is computed, which signals count, how a sentence is built: each lives in one page and is opened by the stop that needs it, never restated here.

**This chain and [[.claude/sops/deal-chain.md]] split on the DEAL RECORD**: everything before it is this chain, everything from it onward is the other one. The deal record is created at Discovery-scheduled, which is the booked call, so the threshold has a witness in the data instead of a convention.

## 1. Entry contract

**Any source that resolves to one or more companies with a name and a resolvable domain.** A cold list, an event or conference page, an export from the enrichment provider or a CSV, a VC portfolio, a single company link, a prompt describing a slice of the ICP, an inbound signal on a known account, a referral, a batch of engagers.

New use cases are new INPUTS and never new SOPs. A source that cannot produce a name and a domain is not an entry to this chain: it is research, and it goes to `09-sources/`.

## 2. The stops

| # | Skill | Produces, and where it lands | Skip condition |
|---|---|---|---|
| 1 | `list-build` | the normalised list, one row per company with name, domain, one-liner and a Page column linking a known entity page, at `12-workspace/01-workstreams/gtm/02-prospecting/lists/{slug}.md` | the input is already a normalised list, or a single account already known to the CRM |
| 2 | `icp-qualifier` | the gate verdict, the segment, the Fit score, the Fit Explainer, the org Summary and the org fields. The list file is enriched in place and the org payload goes to the write layer | the account already carries a current verdict and score, and nothing in its firmographics moved |
| 2b | `signal-scan` | the signals of [[02-wiki/02-demand-generation/01-context/02-signals/signal-library.md]] found on the qualified accounts, dated, sourced and ranked, at `02-prospecting/{YYYY-MM-DD}-signals.md`; each fired signal hands to stop 3 | the account already carries two primary signals inside the window the signal library sets |
| 3 | `research/pre-outreach` | the POV: signals, diagnosis, committee shape, the account-level play. At `02-prospecting/accounts/{slug}/pov.md` on the desk, with the durable half propagating per [[03-entities/CLAUDE.md]] | the verdict is not `in`. A `conversation` account waits for the answer to the foundation's question, and `outside` and `kill` never arrive here |
| 4 | `enrich-persona` | the per-person buckets, the differentiated angle and the contact payload, at `02-prospecting/accounts/{slug}/enrichment.md` | the person is not on the committee the POV mapped, or the account has no POV yet |
| 5 | `outreach` | the NEXT touch and only that, appended at `02-prospecting/accounts/{slug}/outreach-log.md` | no angle exists yet, or the contact's thread is waiting on them rather than on us |

**Every stop takes a handoff.** Stops 1 to 5 run once per account and stop 2b once over the qualified accounts; `distil/voice` in section 6 takes no handoff, which is why it is outside the numbered list. The two axes that separate those cases are set out in [[.claude/sops/content-chain.md]] section 3, where a batched stop actually occurs.

**The gates, one per stop, and each one is the skill's own.** Stop 2 passes only IN. Stop 3 needs two primary signals and a diagnosis specific enough that changing the company name breaks it. Stop 4 needs a real B1 to B3 or B5 anchor, because a company-level signal alone is context and not personalisation. Stop 5 runs the ten-point gate and stops for a human ok before it saves anything, and it writes ONE touch: a timeline fixed today for a message going out later is fixed against a world that will have moved on both sides. The definitions live inside the skills and are not copied here.

### Beside the stops

- **Upstream, each produces an entry to stop 1**: `tam-mapping` (the TAM as a company list), `campaign-strategist` (the segment, the angle and the offer of a campaign; the angle also reaches stops 4 and 5), `champion-job-change` (the new companies of the people who moved), `event-follow-up` (the attendees of an event).
- **On a cadence, over the qualified accounts**: `engagement-tracker`, then `account-tiering`, which write the engagement stage and the tier through `sync` variant `crm`; the tier orders which accounts reach stop 3 first.
- **The return leg of stop 5**: `reply-handler` classes the replies; an interested reply leads to the booked-call exit, an objection goes back to stop 5.

## 3. sync/crm, the write layer and never a stop

`sync/crm` is invokable at ANY point in this chain and is not a stage of it. Whenever a stop produces a CRM-bound payload it flushes what is ready, incrementally and idempotently: the org after stop 2, the contact after stop 4, the activity after stop 5. It generates nothing and it enforces the conventions in [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]].

**It never creates a deal.** A deal record is born at Discovery-scheduled and that instant is the exit of this chain, so creating one here would mean the write layer moving an account across the boundary the two SOPs are split on.

## 4. Stop rules

The three rules are stated once in [[.claude/rules/sop-format.md]] section 4 and are not restated. What is specific to this chain:

- **The waterfall kill point is stop 2**, and it is the whole reason the chain is ordered this way. A KILL at stop 2 costs a light firmographic pass. The same account reaching stop 5 before anyone notices costs a deep POV, a per-person enrichment and a drafted sequence.
- **Persist immediately means the desk folder**, one per account, and the three artifacts are written as they complete. A chain interrupted after stop 3 leaves a POV that is worth reading on its own.
- **Every skip is recorded**, in the run report and in the account's own artifacts. A stop nobody fired and nobody explained is indistinguishable from a stop that failed.

## 5. Exits, and there are three

| Exit | What happens | Where the account goes |
|---|---|---|
| **A call is booked** | the deal record is created at Discovery-scheduled, the desk folder is promoted whole from `02-prospecting/accounts/{slug}/` to `03-pipeline/{slug}/` per `12-workspace/01-workstreams/gtm/README.md` | [[.claude/sops/deal-chain.md]] takes over at its stop 1 |
| **Dead at the gate** | `outside` or `kill` at stop 2, with the reason recorded | nothing further is spent. The verdict stays on the record so the account is not re-sourced, and a later signal that changes the fact the gate read is a new INPUT to stop 1 |
| **Suspended** | a `conversation` verdict waiting for the answer the foundation's question asks for, or no reply after the last touch | it waits for that answer. A signal on the account is a new INPUT to stop 1, and never a new flow |

## 6. The return leg

The delta between the drafted message and what the operator actually sent goes to `12-workspace/03-learning/outreach-deltas/`, per `12-workspace/03-learning/README.md`. **It is read back by two different things and they answer two different questions.**

| Reader | When | What it decides |
|---|---|---|
| stop 5 itself, at its own stop 8 | the moment the draft comes back corrected | this one correction, into `12-workspace/01-workstreams/gtm/01-knowledge/voice.md`. It holds one draft and can see no pattern |
| [[.claude/skills/distil/SKILL.md]] | the cadence in `12-workspace/RHYTHM.md` | what RECURS across separate drafts becomes a rule with a count behind it |

A delta that generalises past this operator, a phrase that works on anybody rather than a habit of theirs, is proposed for the craft documents in `02-wiki/02-demand-generation/01-context/03-outbound/` through the human gate, which is how the next campaign starts from what worked instead of from a blank page.

**This is the closest this chain comes to closing, and it is partial.** [[.claude/sops/content-chain.md]] section 3 says it is the only one of the three that closes, and that stands: a post produces feedback within days and there are enough posts for a pattern. What returns here is the VOICE and never the verdict, because whether an account was worth working is answered months later by the deal chain.

**No message text ever reaches the brain.** A sent message leaves one typed line on the entity's `history.md` and the copy stays on the desk and in the CRM that sent it. The rule and its reason belong to the desk contract and are not restated here.

## 7. Audit trail

Every run reads as an audit trail, and selection is auditable rather than only execution. The report names, per run: which stops fired, which were skipped and on which condition, which documents were opened at each stop, which gate verdicts were returned, and what the write layer flushed and when.

## References

- The contract this file obeys: [[.claude/rules/sop-format.md]]
- The bench that holds the work: `12-workspace/01-workstreams/gtm/README.md`
