---
status: emergent
scope: company
description: "Pre-outreach variant: the durable POV on an account"
last-reviewed: 2026-11-22
tags: [skills, playbook]
related: []
---

# pre-outreach, the deep account-level pass

Variant of [[.claude/skills/research/SKILL.md]], opened at stop 0 when the team decided to work an account and nobody has written to them yet. It is the only variant file the run reads.

It produces a POV: what is happening to this company, what we think that means, who decides, and what we do about it.

## What fired it

An account `icp-qualifier` returned `in` on, or an entity page the brain already holds whose reading has gone cold. The qualification is not required in front of it: half the accounts worth a POV are already known.

## What the reading must carry, stop 4

**The Account Score, recomputed.** The qualification score was computed on batch firmographics with its gaps flagged. Here the data is verified, so the score is recomputed on the same scale, [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]], and the verified value replaces the batch estimate. The segment is corrected too when verified facts contradict it. While that page carries no rows the score is `[UNAVAILABLE]` and the run continues.

**The shape of the committee**, never the per-person depth: who owns the outcome our product touches, the ladder above and below them, who can block, who is missing, who is warm and who is cold. The roles are those of [[01-foundations/02-audience/03-archetypes/buying-committee.md]]. Map to whoever owns that outcome, never to the account's own customer. Flag `[VERIFY]` generously: titles deceive, and a co-founder routinely holds a role their title does not name.

**The move.** The highest-impact play the account is ready for, and it earns a call: it never sells in a message. Fitted to the awareness stage of [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]] and to the Rules of the sequence of [[02-wiki/02-demand-generation/01-context/01-motion/prospect-experience.md]]. What the move proposes is one of the use cases of [[02-wiki/01-product-marketing/01-context/01-messaging/use-cases.md]], one per row of the messaging matrix: pick the one the account's segment and stage make current, so the play names work the company does instead of a generic offer. What it hands over is one of the wedges of [[02-wiki/02-demand-generation/01-context/01-motion/entry-wedges.md]].

**The catalogue opens here and not before: [[.claude/skills/research/schemas/move-design.md]].** Cold entry is ranked by impact, and a wrong move costs one attempt. Re-entry is chosen by the state of an existing thread, and a wrong move costs the account.

**A signal is context for the reading and never the opener.** Open on the problem the signal implies.

## The home and the legs, stop 5

`12-workspace/01-workstreams/gtm/02-prospecting/accounts/{slug}/pov.md`, one per account, edited rather than accumulated, so its name carries no date.

All four legs are on.

1. `history.md` through `sync` variant `entity`: each signal a dated `[signal]` row with its source, the chosen move a `[decision]` row with its reason.
2. The page body: the diagnosis as a `[HYPOTHESIS]` line in § Summary, `trust: candidate`.
3. § State once, at the end.
4. `sync` variant `crm` last: the recomputed score and any segment correction.

Then hand `enrich-persona` the committee shape and the signal stack, and name what it still has to find per person.

## STOP records of this variant

- `STOP: no combination`, shared with the skill: a POV on a single public trigger is what everybody else sends.

## References

- The move catalogue, cold entry and re-entry: [[.claude/skills/research/schemas/move-design.md]]
- The scale the Account Score is recomputed on: [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]]
- The roles of a purchase: [[01-foundations/02-audience/03-archetypes/buying-committee.md]]
- The use cases a move can propose: [[02-wiki/01-product-marketing/01-context/01-messaging/use-cases.md]]
- The wedges a move hands over: [[02-wiki/02-demand-generation/01-context/01-motion/entry-wedges.md]]
- The awareness stage and the rules of the sequence: [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]], [[02-wiki/02-demand-generation/01-context/01-motion/prospect-experience.md]]
