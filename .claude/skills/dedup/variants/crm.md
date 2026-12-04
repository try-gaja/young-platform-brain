---
status: emergent
scope: company
description: "CRM dedup: the anchors, the survivor rule, the fold"
last-reviewed: 2026-11-22
tags: [skills, entity]
related: []
---

# crm, folding duplicate CRM records

Skill-private schema for `dedup`. Opened at stop 0 when the variant is `crm`, and it is the only variant file the run reads.

## The anchors this variant trusts, stop 1

| Object | Anchor, in order | Never an anchor |
|---|---|---|
| company | the resolvable DOMAIN, then the LinkedIn company page, the identifiers of [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]] | the display name. Two companies can share one, and one company writes its own four ways |
| person | the LinkedIn profile, then the VERIFIED email, the identifiers of [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]] | an unverified email, and the display name. An email belongs to the job and stays with the mailbox when a person leaves |
| deal | the company relation plus the stage window | the deal name, which is computed and identical across every deal of one company |

**A pair matching only on the name is `NAME-ONLY`** and is reported without a fold.

## The orphan case, which is why this variant exists

An enrichment that reads person profiles can create a company record per SECONDARY AFFILIATION on the profiles it reads, linked to nobody. Such records are not duplicates of each other: they are duplicates of companies we already hold, or records of companies nobody will ever work.

**So this variant reads a third bucket beside fold and distinct: `ORPHAN`**, a record with no contact, no deal, no activity and no owner. An orphan that anchors to a company we hold is folded. An orphan that anchors to nothing is proposed for deletion as its own verdict, and the fold record keeps its name and its domain so the proposal can be checked later.

## The survivor rule, stop 3

**The record carrying the most VERIFIED state wins**, in this order, and creation date is never a tiebreak:

1. the one with a deal on it, because a deal carries a stage a person set
2. the one with activity, because a thread is history that cannot be recreated
3. the one whose account score and segment came from a verified pass rather than a batch estimate
4. the one with contacts attached

## What a fold moves, stop 5

Every field the loser holds and the survivor does not, per the field-level merge of `sync/crm`: **an omitted field keeps its value and a thin batch value never overwrites a verified one.** Multi-value fields append.

**The notes field is the exception and it is never folded.** It belongs to the team, per the conventions of [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], and merging two people's notes into one field is how a note stops being trusted.

Activities and threads move with the loser. A deal does not: two deals on one company is a state a person created and it is reported, never merged.

## STOP records of this variant

- `STOP: two deals` when the pair each carry a deal. Reported with both stages, folded never.
- `STOP: unverified anchor` when the only shared anchor is an unverified email.

## References

- What the CRM records and which fields are identifiers: [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]], [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]]
- The skill that performs the write: [[.claude/skills/sync/variants/crm.md]]
- The shared stops this variant plugs into: [[.claude/skills/dedup/SKILL.md]]
