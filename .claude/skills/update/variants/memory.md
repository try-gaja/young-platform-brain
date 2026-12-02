---
status: emergent
scope: company
description: "Memory variant: the level, the cap, the dual write"
last-reviewed: 2026-11-22
tags: [skills, memory]
related: []
---

# memory, every write lands at the right level

Skill-private file of `update`. Opened at stop 0 when the variant is `memory`, and it is the only variant file the run reads. The levels, the caps and the row shapes belong to [[07-memory/CLAUDE.md]]: this file points at that door and never restates it.

## The target ladder, stop 0: resolve the level

Open the section "Two levels, and the test that tells them apart" of [[07-memory/CLAUDE.md]] and apply its table. The test is WHO the fact belongs to, never what it is about: a correction given to an operator is theirs even when it concerns the company, and a decision the company took is the company's even when one person took it alone.

The homes: [[07-memory/MEMORY.md]] · `12-workspace/04-memory/MEMORY.md` · an archive file beside either · `07-memory/decisions/{YYYY-MM}/YYYY-MM-DD-{slug}.md`, written only when the operator asks for the decision file in chat.

The level is unclear and the operator does not say: `STOP: level unresolved`.

## The shape, stop 1

Open the section "Format, per section" of [[07-memory/CLAUDE.md]], find the row of the resolved target and follow it. A decision file follows [[07-memory/decisions/README.md]] and its template.

## What a near match means here, stop 2

A near-identical meta-rule gets its trigger sharpened rather than a second row. An active-work task already tracked is updated in place. The same holds for a decision, a learning and an open question.

## The gate, stop 3: the dual write and the cap

**A correction is two writes in one bundle**, as the section "The dual write on a mistake" of [[07-memory/CLAUDE.md]] says: the compact row in the operator's Mistakes log, meta-rule and trigger, the trigger a condition and never a story, and the full case in `12-workspace/04-memory/archive/mistakes/{YYYY-MM}.md`. Without the second, the rows grow into paragraphs; without the first, nothing is enforceable at write time.

A mistake written here is `trust: trusted` from birth: it passed through the person who made the correction and through a wording they could see. A mistake proposed by [[.claude/skills/sift/SKILL.md]] from sensor exhaust starts `trust: candidate` and reaches the table only through the inbox, so [[.claude/skills/reconcile/SKILL.md]] can score one lane against the other.

**Then the cap**, read from the section "Caps" of [[07-memory/CLAUDE.md]]. Count the current rows and carry the state into the confirmation, `[12/25]`. One below the cap: write and flag. At the cap: `STOP: cap reached`, propose archiving first and write nothing yet. A rule already internalized, or one a check now enforces, moves to the archive with what replaced it.

## The confirmation, stop 5

    update/memory | {operator} Mistakes log [14/25] | "Check the record before stating a state" + case in archive

## STOP records of this variant

- `STOP: level unresolved`: the fact could belong to either level and the question goes unanswered. Nothing is written.
- `STOP: cap reached`: the section is full and archiving has not been approved.

## References

- The two levels, the caps, the row shapes and the dual write: [[07-memory/CLAUDE.md]]
- The company memory file: [[07-memory/MEMORY.md]]
- The decision file and its sections: [[07-memory/decisions/README.md]]
- The other lane, born candidate: [[.claude/skills/sift/SKILL.md]]
- The scorer that reads the two grades: [[.claude/skills/reconcile/SKILL.md]]
