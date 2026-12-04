---
status: canonical
scope: company
description: "Contract of the desk: the brain at scale 1, local"
last-reviewed: 2026-09-11
tags: [workspaces, contract]
related: []
marker: CANONICAL
---

# 12-workspace, the desk

ONE desk, and it is the desk of whoever owns this machine. A desk is the brain at scale 1: the same shapes, personal scope.

**The desk carries no operator name in its path, and the cost is worth stating.** `12-workspace/` is git-ignored except for this door, so a second operator's desk is never on this disk. The name lives in `.operator` at the repo root, which the hooks read to say WHO is working, and nothing resolves a PATH from it. The desk is `12-workspace/` on every machine, which is what lets a skill write `12-workspace/04-memory/sessions/` without asking whose it is.

**A flat desk has room for ONE operator.** A second person needs either a level back in the path or a repository of their own, and that is a decision to take rather than a gap to discover later.

**The desk does not ship. B4 of [[QUICKSTART.md]] at the repository root creates it**, and this door is the only thing in here that travels.

## Shape, and it MIRRORS the brain

**A desk carries the brain's own families, in the brain's own order, numbered.** A flat pile of folders makes infrastructure and workbenches indistinguishable at `ls`, and the fix is the mirror rather than a tidier pile. An operator who knows where a thing lives in the repo knows where it lives on a desk, and does not keep two mental models.

    12-workspace/
      USER.md            modus operandi and stable preferences. Read at session start
      index.md           this desk's catalog, written by reindex.py on this machine, git-ignored with the rest
      01-workstreams/    the departments at scale 1. One folder per standing workbench
      02-projects/       personal-scope projects, from 05-projects/_TEMPLATE/
      03-learning/       what the field taught THIS operator. Tier one of two
      04-memory/         MEMORY.md + sessions/{YYYY-MM}/ + remaining-todos.md + scrutiny.md + archive/
      05-inbox/          what was captured and not yet placed: seeds, notes, fragments
      06-sources/        raw/ and research/, the personal fractal of 09-sources/

| Brain | Desk | |
|---|---|---|
| `01-foundations/` | **absent** | a desk never DEFINES. A desk that starts defining truths has broken the model |
| `02-wiki/` | `01-workstreams/` | the departments at scale 1 |
| `03-entities/` | **absent** | an entity is company scope, at every stage of the relationship |
| `05-projects/` | `02-projects/` | |
| `06-learning/` | `03-learning/` | |
| `07-memory/` | `04-memory/` | |
| `08-inbox/` | `05-inbox/` | |
| `09-sources/` | `06-sources/` | |
| `10-data/` `11-code/` `04-customers/` | **absent** | machine-fed, automations, shared delivery |

**The two absences are the contract, not a gap.** Foundations and entities are exactly what a desk must never own, and a mirror that omits them says so at `ls` instead of in a paragraph nobody opens.

`USER.md` stays at the root, outside the numbering: it is a stable profile rather than one of the families, and it is what a session reads first.

## The workstream

A `{workstream}/` is a STANDING workbench, not a project: it has no end date. Content, GTM, product, fundraising research. Which workstreams exist on a desk is an entitlement decision, not a free-for-all: the caretaker grants them.

**A workstream declares its own shape in its `README.md`, and the sub-folders are numbered.** There is no default set of altitudes any more. A fixed set of altitudes was tried and retired: on a real bench two of the three sat empty while the evidence went to `03-learning/` and `05-inbox/` and the shipped work to `02-artifacts/`. A default that every real bench declares its way out of is a form nobody fills.

Two rules hold whatever the shape:

1. **What ships graduates out.** Nothing stays on a desk as an archive of somebody else's material.
2. **The shape is declared, never assumed.** A workstream with no README is unreadable, so it does not exist.

### `01-knowledge/` and `02-artifacts/`, the two every bench has

- **`01-knowledge/`** holds what governs this bench: the voice file, the operator's own reference material. It COMPOSES from `02-wiki/` and never redefines it.
- **`02-artifacts/`** holds what the bench produced. It is the word `05-projects/` already uses at `03-artifacts/`. It is deliberately not called `output/`, because that word comes to mean two different things on one desk, what shipped and stayed immutable and reusable collateral used across accounts, and the distinction that matters is the `status` field on the file rather than the folder.

### `{NN}-archive/`, and it always takes the LAST number

Retired material stays with the bench that owns the subject: pre-pivot material in `legacy/` once its successor is written, our own superseded documents at the archive root, [[.claude/rules/naming-and-paths.md]] section 1.

**It takes the last number and it is the one folder that renumbers.** Its number expresses "last" and never a slot, so a sibling born beside it moves the archive and nothing else. Everywhere else, append-only holds.

## `03-learning/`, `05-inbox/` and `06-sources/`

They sit at the desk root and NOT inside the workstream that feeds them, because the brain puts them at the top level too. The counter-argument was that a delta file and the voice file it distils into then live in different folders; the brain answers it one level up, where `06-learning/` feeds `01-foundations/` across exactly the same gap. Staging is a layer, not a property of the subject.

- **`03-learning/`** is organised by KIND, and the set is OPEN. It is declared in `12-workspace/03-learning/README.md` and NOT enumerated here, because a closed set of four was written when only GTM learning existed and was already wrong twice within a fortnight.
- **`05-inbox/`** holds what was captured and not yet placed. Content seeds land here rather than in a workstream's evidence folder: a seed has not been judged yet, and `research/` is for evidence that has.
- **`06-sources/`** is `raw/` and `research/`. `raw/` is read-only material waiting to be processed, with its `processed/` folder and its `12-workspace/06-sources/raw/processing-log.md`. `research/` is study that is not tied to one bench.

## The todo list

`{operator}/04-memory/remaining-todos.md`. Organised **category x priority**: the priorities are the sections, the category is a tag on the line. Eight headings of which six are empty is weight on a file read every day; a tag costs nothing when its category is empty and greps in one move.

### The three priorities

| | Name | Test |
|---|---|---|
| **P0** | blocks | someone or something is stopped until this moves. A commitment made to a third party with a date, or a dependency another workstream is waiting on |
| **P1** | next | the thing after the P0 clear. Real work, not a wish |
| **P2** | backlog | worth doing, nothing waits on it |

**Capture defaults to P2.** Something jotted on a phone is P2 until the operator says otherwise. Without a low default every capture becomes P1 and the classification dies within a fortnight.

A P0 whose date is more than 14 days old is flagged in the `daily-brief`. A P0 stuck for three weeks is not a P0.

### The eight categories, a closed set

| Tag | What it is | Test |
|---|---|---|
| `brain` | work on the workspace itself | it changes a CONTRACT: a rule, a folder shape, a template, a taxonomy, a door file |
| `skills` | skills, tools, agents, routines to try or adopt | it builds or adopts a DOER: a skill, a hook, a script, a routine, an MCP, an external tool |
| `research` | study: repos, papers, sources to read | it produces KNOWLEDGE, not an artifact |
| `product` | the thing we sell: MVP, build, PRD | it touches the product |
| `gtm` | outbound, pipeline, revops, positioning | it moves the pipeline |
| `content` | posts, decks, narrative, brand | it produces published pieces |
| `company` | investors, hiring, advisors, legal, finance | it concerns the company |
| `personal` | logistics, calendar, the operator's own admin | it concerns the operator, not the company |

**The category says what the todo PRODUCES, not what it touches.** A founder works across departments, so almost every todo touches several: the routine that reads phone notes touches the phone, the list, the skills and the way the day runs, and it produces one routine, so it is `skills`. The output decides.

**If it genuinely has two outputs, it is two todos.** That turns ambiguity from a taxonomy problem into the signal that the item is too big.

`brain` against `skills` is the only pair that can blur. "Add a lint check" builds a doer, so `skills`. "Change the rule that check enforces" changes a contract, so `brain`.

### Line format

    - [ ] [tag] **Title**: one line of context, at most 30 words. Owner: X. , YYYY-MM-DD
    - [x] YYYY-MM-DD: **Title** , outcome in one line

`Owner:` only when it is not the desk owner. The date is when the item was captured. Closed items move to `## Done, last 7 days` and are pruned after seven days.

## Rules

- **Read everyone, write owner.** Anybody may read a desk. Only its owner writes it.
- The desk is free-write by geography: no proposal, no gate. That is what makes it a workbench.
- **Desk research is a bench, not a second home for truth.** Durable facts propagate to the entity or foundation that owns them. Without this rule, N desks become N diverging truths.
- The session journal IS the personal latest: there is no `latest.md` on a desk.
- **A workstream folder is NOT created only when the work exists.** A bench is scaffolded whole, its numbered folders included, and it stands empty until work arrives. The reason is that the shape is the affordance. `output/` sat at the desk root for eleven days because no bench existed to receive it, and a folder that appears only once somebody needs it is a folder nobody thinks to look in. It still holds one level up, where a whole workstream is an entitlement the caretaker grants rather than something an operator opens on a hunch.
- **Promotion moves a BLOCK, never a set of files.** A workstream that promotes work to another workstream keeps everything about one subject in one folder, so the promotion is one move and nothing is left behind. `gtm/02-prospecting/accounts/{slug}/` to `gtm/03-pipeline/{slug}/` to `04-customers/{slug}/` is the worked case, declared in `12-workspace/01-workstreams/gtm/README.md`.
- **The third stage of that chain is NOT on the desk**: delivery is shared by construction, [[04-customers/CLAUDE.md]], and none of it belongs on a desk.

## Content seeds land here, not in the inbox at repo level

A seed is captured raw material: a hook, an anecdote, a phrase worth reusing. It is not a proposal to change anything, so it does not pass the human gate. It lands in the capture buffer of the operator who caught it:

    12-workspace/05-inbox/{YYYY-MM}-seeds.md

**One file per operator present**, which is the part a workflow has to get right. A call with one operator writes one file. A call with two writes two, one on each desk, because a seed belongs to the voice that can use it and two people do not hear the same line the same way.

This is ownership, not secrecy. Desks are read by everyone; only the owner writes them. Nothing on a desk is hidden, and personal data never enters the repo in the first place.

## What a write in here owes

1. **The right family.** A fact about the world goes to `06-sources/`, a lesson to `03-learning/`, an unplaced capture to `05-inbox/`, work on a bench to its workstream. A file in the wrong family is invisible to the skill that reads that family.
2. **A date in the name where it accumulates, never where it is edited.** Journals, seeds, learning files and research carry one. Voice files, todo lists and READMEs do not.
3. **Nothing that is TRUE points into an archive.** The archive is frozen; a live page linking it acquires a reference to superseded thinking wearing the authority of the page that linked it.
4. **Promotion out, never a second home.** A durable fact learned on a desk propagates to the entity or foundation that owns it, and the desk keeps the working copy rather than the truth.
