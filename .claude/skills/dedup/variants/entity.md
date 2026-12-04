---
status: emergent
scope: company
description: "Entity dedup: two pages, one subject, one path left"
last-reviewed: 2026-11-22
tags: [skills, entity]
related: []
---

# entity, folding duplicate pages under 03-entities/

Skill-private schema for `dedup`. Opened at stop 0 when the variant is `entity`, and it is the only variant file the run reads.

## The anchors this variant trusts, stop 1

The § Anchors section every page carries, read in the order [[03-entities/CLAUDE.md]] gives it:

1. Same LinkedIn ID, `linkedin:`: the same subject.
2. Different LinkedIn IDs: different subjects, even on a shared domain, which is the case of a group and its subsidiaries.
3. Same `domain:` with `linkedin:` empty on one side: read the ID first, then decide.
4. Same `crm:` id with nothing above in conflict: the same subject.
5. Only the name matches: `NAME-ONLY`, a question to the operator.

**The slug is not an anchor**, because two slugs is exactly the symptom being folded.

**One shape of duplicate is invisible to an anchor match and has to be looked for by hand**: the same person filed under two clusters, a page in `people/contacts/` and another in `people/network/`, which no shared anchor will surface if only one of the two pages carries anchors at all. A page with an empty § Anchors is reported as unanchorable rather than skipped. A company has one folder, `03-entities/org/{slug}/`, so two company pages are always two slugs.

## The survivor rule, stop 3

**The page with the longer typed HISTORY wins**, because `history.md` is append-only and grounded and it is the half that cannot be recreated. For a person, where both carry history, the survivor is the one in the cluster the RELATIONSHIP implies today, and the other one's rows are folded into it in date order.

Creation date is never a tiebreak here either.

## What a fold moves, stop 5, and the path is the hard part

The timeline rows, in date order, newest first, each keeping its own `src:`; the anchors, every `crm:` id included; the roster of `org-chart.md`. **A fold carries provenance and never mints it.** § Summary is rewritten from the merged `history.md`, and § State is rewritten once, opening `As of` the day of the fold, per the State rules of [[03-entities/CLAUDE.md]]. A row both pages hold, same `src:` and same text, is kept once.

**Then the readers of the dead path, in the SAME bundle.** A folded page leaves a path that documents, skills and other entity pages still link to, and a move that does not update them is a move that broke the graph. Grep the old slug across `03-entities/`, `04-customers/`, `09-sources/`, `05-projects/` and the desk, and update every reader before the bundle closes. This is the rule [[.claude/rules/naming-and-paths.md]] states for any move, applied to a fold.

**A person's cluster move is PROPOSED and never executed here**, which is the same refusal `sync/entity` carries. Where the fold implies one, it is named and handed to a human.

## STOP records of this variant

- `STOP: unanchorable` when a page carries no anchors. It is reported by name, and the anchor is added before the pair can be judged.
- `STOP: readers unresolved` when the old path has readers the run cannot enumerate. Nothing is folded, because a fold with a broken link behind it is worse than two pages.
- `STOP: cluster move` when the fold implies moving a person to another cluster.

## References

- Entity homes, clusters, the anchors and their order: [[03-entities/CLAUDE.md]]
- The write contract for every row that moves: [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]]
- A move is not finished until its readers are updated: [[.claude/rules/naming-and-paths.md]]
- The skill that performs the write: [[.claude/skills/sync/variants/entity.md]]
- The shared stops this variant plugs into: [[.claude/skills/dedup/SKILL.md]]
