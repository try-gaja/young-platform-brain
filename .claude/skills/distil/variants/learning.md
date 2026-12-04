---
status: emergent
scope: company
description: "Learning variant: the month files counted against the wiki"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# learning, the month files of 06-learning counted against the kind's wiki page

Skill-private schema for `distil`. Opened at stop 0 when the variant is `learning`, and it is the only variant file the run reads. It is the monthly check of the lifecycle in [[06-learning/CLAUDE.md]].

## The queue

The kinds table of [[06-learning/CLAUDE.md]] names every kind, its folder `06-learning/{group}/{kind}/` and its wiki page, and the door's tree names the files each folder holds. Read both at stop 0 and never list the kinds from memory. One kind when the operator names one.

The queue is every row with no `counted:`, `held:` or `archived:` stamp in the month files of those folders, and in the dated deal files of the `win-loss/` group.

**Never the desk delta files**, `12-workspace/03-learning/content-deltas/` and `outreach-deltas/`. A correction one operator made to a draft says nothing about anybody else, so they belong to the `voice` variant, which writes them into a workstream voice file.

## The destination, opened whole at stop 0

The kind's wiki page, the one its row of the kinds table names, read whole before anything is grouped. A lesson already on it is never written twice: a candidate that matches a row of the page raises that row's count.

A kind whose row names no page is `STOP: no page`, reported by name, and the run goes on with the other kinds. This variant never creates a page and never creates a folder.

## The grouping axis, stop 2

Two rows are one LESSON when they say the same thing, whatever words carry it.

Before grouping, resolve the SUBJECT of every row: the organisation it names, confirmed through its `source:` pointer, whose call summary carries `account` in its frontmatter and leads to the page under `03-entities/org/`. A row with no organisation named and no pointer that resolves is unresolvable.

## The gate, stop 3

**Distinct ORGANISATIONS behind the lesson**, counted after grouping, unioned across the grouped rows, and unioned with the organisations behind the rows of earlier months already stamped `counted:` for the same lesson: the page carries no names, so the month files are where the earlier organisations are read.

One organisation is an episode and a SECOND makes it a candidate. The count orders the candidates and the judgment stays with the operator. Who recorded a row never counts, and neither does a repeat by the same buyer or a second person inside the same organisation: the cases are written once, in [[06-learning/CLAUDE.md]].

## The three verdicts, stop 5

| Verdict | What happens |
|---|---|
| `count` | the lesson enters the kind's wiki page, or raises the count of the row already there, and every row behind it is stamped `counted: YYYY-MM-DD` in its month file |
| `hold` | the rows stay, stamped `held: YYYY-MM-DD`, out of the ranking until another organisation joins them |
| `archive` | the rows are stamped `archived: YYYY-MM-DD` and leave the queue for good. They stay in their month file and decay |

## The write, stop 6

The operator sees each changed row of the page as it will be written. Then it is written in the shape the page already has:

- the lesson in the page's own columns, with its count of distinct organisations;
- no company name, no person and no quote that identifies the buyer: the names stay in the month files, [[06-learning/CLAUDE.md]];
- above the row, the ground marker of [[.claude/rules/knowledge-format.md]] section 4, because the page sits in `02-wiki/`: `observed` the date of the earliest row, `status: active`, `trust: candidate`, `weight` the lowest of the rows grouped, `source` the month files the rows sit in, never a call summary, whose name carries the account.

**The rows are stamped and never moved.** An episode stays in its month file, so the next month's count reads it and it decays by its date.

## The bundle, stop 7

The page, the stamped month files and one line in [[log.md]] naming each page written; [[index.md]] only when a page's `description` changed. No [[changelog.md]] line: the form did not move, only its contents.

## STOP records of this variant

- `STOP: no page` when a kind's row in the kinds table names no wiki page. Names the kind, writes nothing for it.
- `STOP: unresolvable rows only` when every candidate row failed subject resolution. Lists the rows and the pointers that did not resolve.

## References

- The kinds, their folders and files, their wiki pages, the gate and its cases, the lifecycle and the decay: [[06-learning/CLAUDE.md]]
- Where the organisation behind a source pointer lives: [[03-entities/CLAUDE.md]]
- The ground marker a wiki row carries: [[.claude/rules/knowledge-format.md]]
- The shared stops this variant plugs into: [[.claude/skills/distil/SKILL.md]]
