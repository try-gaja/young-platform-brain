---
status: canonical
scope: company
description: "Contract of memory: two levels, caps, decisions, archive"
last-reviewed: 2026-11-22
tags: [memory, contract]
related: []
marker: CANONICAL
---

# 07-memory, what the company remembers

    MEMORY.md     state, priorities, roadmap, open questions, decisions, learnings, metrics
    decisions/    one file per decision, first-class, dated in the name, filed by
                  month: decisions/{YYYY-MM}/YYYY-MM-DD-{slug}.md
    archive/      the folded half, with its own door at archive/README.md

## Two levels, and the test that tells them apart

Memory has two homes and they never merge.

| | Lives in | Holds |
|---|---|---|
| **company** | `07-memory/` | current state, strategic priorities, roadmap, open strategic questions, decisions, company learnings, key metrics |
| **operator** | `12-workspace/04-memory/` | active work, mistakes log, process learnings, open questions, session journals |

**The test is WHO the fact belongs to, not what it is about.** A correction one operator was given belongs to that operator even when it concerns the company. A decision the company took belongs to the company even when one person took it alone.

Operator corrections written into the company file turn a document meant to be investor-readable into one person's log.

**Consequence for the archives.** The company archive holds [[07-memory/archive/decisions-archive.md]] and [[07-memory/archive/learnings-archive.md]] and **no mistakes archive**, because the company does not make mistakes as an entity, people do. The mistakes archive lives on the desk.

**Both archives are one machine and it has a door.** A capped surface plus a folded case file, newest-first, each file declaring its own columns, a cross-link both ways, monthly folders born on demand. Written once at [[07-memory/archive/README.md]], and every desk archive carries a door of its own that points back at it rather than restating it, so no archive file holds a second copy of the contract.

## Caps

Company: Open strategic questions 12 · Decisions log 20 · Recent learnings 30.
Operator: Active work 12 · Mistakes log 25 · Recent learnings 30.

Over a cap, the oldest or already-internalized rows move to the matching `archive/` file with a cross-link. The caps are a backstop; the real pressure valve is retrieval decay.

**The two root timelines are the same machine with a different cap.** [[log.md]] and [[changelog.md]] cap the LINE rather than the row count, 320 and 400 characters, enforced by `brain-lint` check 21. Neither rolls into an archive today, and the reason each does not is written in [[07-memory/archive/README.md]].

Compact-first: these files are read constantly, so verbosity here is context burned on every session. One or two lines per entry. If it needs more, the detail goes to an archive file or a session journal and the entry links it.

## Format, per section

`update/memory` reads this table before every write and obeys it. It lives here and not inside that skill for two reasons: three skills already consume it (`update/memory` writes, `session-end` reads the caps at its slim scan, `scrutinize` hands the corrections of the week's conversations to `update/memory`), and the format of a section is a property of the FILE rather than of whoever writes it. A human editing `MEMORY.md` by hand opens this door and finds the same contract.

**Hard rule: if an entry cannot be compressed to the shape its section allows, it does not belong in that section.** The detail goes to the archive beside it and the compact entry links it. Growing the shape to fit the content is how a capped table becomes unreadable, which is what happened to the pre-pivot era.

| File and section | Shape | Where the full context lives |
|---|---|---|
| company `MEMORY.md` Current state | phase transition only, and it needs explicit approval | the decision file that moved it |
| company `MEMORY.md` Strategic priorities | numbered, one line each, each naming its owner | |
| company `MEMORY.md` Roadmap | one table row per milestone. Row edits only | |
| company `MEMORY.md` Open strategic questions | 1-2 sentences of context, then Owner / Deadline / Next on one line | |
| company `MEMORY.md` Decisions log | one dated line plus a link to its file. No Context, Rationale or Impact blocks | the file in `07-memory/decisions/`, indexed by [[07-memory/archive/decisions-archive.md]] |
| company `MEMORY.md` Recent learnings | one line each | [[07-memory/archive/learnings-archive.md]] |
| company `MEMORY.md` Key metrics | one line each, linking into `10-data/` | |
| operator `MEMORY.md` Active work | 1-2 lines per task, no narrative | the session journal of that day |
| operator `MEMORY.md` Mistakes log | two columns, meta-rule and trigger. **The trigger is a CONDITION, never a story.** No date in the cells | `{desk}/04-memory/archive/mistakes/{YYYY-MM}.md` |
| operator `MEMORY.md` Recent learnings | one line each | `{desk}/04-memory/archive/learnings-archive.md` |
| any `archive/` file | verbose is fine, this is the place for detail. Each archive declares its own COLUMNS in its own header and nothing else, because the shared contract lives in the archive's door | [[07-memory/archive/README.md]] |

## The dual write on a mistake

A correction produces TWO writes in the SAME bundle, never one:

1. the compact row in the operator's `MEMORY.md` Mistakes log: meta-rule plus trigger, and the trigger is a condition, never a story
2. the full case in `{desk}/04-memory/archive/mistakes/{YYYY-MM}.md`: what happened, what it cost, the rule it produced

Without the second, the table has to carry the case and the rows grow into paragraphs. Without the first, nothing is enforceable at write time. A rule that has been internalized, or that a code check now enforces, moves to the archive's retired table instead of being deleted.

## decisions/

A decision is first-class output, not a log line. It records: what was decided, when, why, what it supersedes, and what would reverse it. Company-scope decisions land here DIRECTLY, already gated by who takes them, and do not queue in `08-inbox/`. **A decision file is written only when the operator asks for it in chat**: an agent never initiates one, never proposes one at a session close, and never reads an approval of a list as the request. Project-scope decisions live in that project's `history.md`. **A decision file lives in the month folder of its date**, `decisions/{YYYY-MM}/`, because the folder accumulates and the month is the one axis along which a file never moves; the catalog stays at the root as `index.md`.

## Rules

- Corrections from the operator land in the Mistakes log in real time, not at session end, and on the operator's desk.
- A superseded decision is marked superseded IN PLACE with the new one beside it. The film stays.
- Nothing in memory ever holds a credential. It records that one exists and where it lives, never its value.
