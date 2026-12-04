---
status: emergent
scope: company
description: "Inbound variant: they came to us, and that is data"
last-reviewed: 2026-11-22
tags: [skills, playbook]
related: []
---

# inbound, they came to us

Variant of [[.claude/skills/research/SKILL.md]], opened at stop 0 when they came to us. It is the only variant file the run reads.

## What fired it

A request that came to US: a form, a reply to a post, a DM, an intro that landed in the inbox, an email nobody prospected for.

## What is different before anything is researched

**The request itself is evidence, and it is the only variant that starts with a primary source about intent.** What they asked for, in their words, is a fact about what they think their problem is. It is read first and quoted into the reading, because everything the tools return afterwards is weaker than it.

**Two things the request decides, and they are read before stop 1.**

| Question | Why it changes the run |
|---|---|
| What did they ASK for | it names the pain in their vocabulary. The reading maps it to ours and keeps both |
| How did they get here | a reply to a post, a referral and a cold form fill are three different levels of context, and they decide how much has to be established |

**This variant is FAST by contract.** An inbound answered in three days has lost most of what made it inbound, so stop 1 ends at the rung that answers and the router fires at most twice. Where a full POV is warranted, it is a `pre-outreach` run scheduled afterwards and never a reason to delay the answer.

## What the reading must carry, stop 4

**Whether they are in the ICP at all**, read off the gate that already exists and never re-run here: the verdict in the CRM, or `icp-qualifier` if there is none. An inbound from outside the ICP is answered honestly and fast rather than researched.

**One hypothesis about why they came NOW**, which is the same three rules as every other variant: stacked, marked `[HYPOTHESIS]`, and specific enough that changing the company name breaks it.

**The one thing to establish in the answer**, and only one. An inbound reply that tries to qualify, diagnose and book in the same message reads as a form response.

## The home and the legs, stop 5

`12-workspace/01-workstreams/gtm/02-prospecting/accounts/{slug}/pov.md`, the same file `pre-outreach` owns, so a later deep pass edits the reading rather than writing a second one beside it. The run says in the file that it was an inbound and what was NOT researched.

**Three legs ON, one OFF.**

1. `history.md` through `sync` variant `entity`: the request itself as a dated `[outcome]` row with its source, because an inbound is an event on the account, [[03-entities/org/_TEMPLATE/history.md]] rule 4.
2. The page body: the hypothesis as a `[HYPOTHESIS]` line in § Summary, `trust: candidate`.
3. § State once, at the end.
4. **`sync` variant `crm` off unless the record does not exist.** An inbound creates the record when there is none, and otherwise writes nothing: no score is recomputed on a fast pass, and a thin value overwriting a verified one is the failure this holds off.

Then hand `outreach`, variant `inbound-response`, the request in their words and the one thing to establish.

## STOP records of this variant

- `STOP: outside the ICP` when the gate already says so and the request does not contradict it. The answer is honest and fast, and no research is spent.
- `STOP: no request` when the run was opened as inbound and nothing was actually received. Route to `pre-outreach` or `signal`.

## References

- The gate this variant reads and never re-runs: [[.claude/skills/icp-qualifier/SKILL.md]]
- The variant of the message this one feeds: [[.claude/skills/outreach/variants/inbound-response.md]]
- Why an inbound is an `[outcome]` row: [[03-entities/org/_TEMPLATE/history.md]]
