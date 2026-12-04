---
status: canonical
scope: company
description: "The constitution: tree, routing, constitutionals"
last-reviewed: 2026-09-13
tags: [governance]
related: []
---

# The {{company}} Brain

Shared constitution of the {{company}} brain.

## The tree

| Home | What lives there |
|---|---|
| `.claude/` | THE SYSTEM: `rules/` · `skills/` (flat, one level) · `sops/` (flows) · `hooks/` · `tools/` ([[.claude/tools/routing.md]], [[.claude/tools/connections.md]]) |
| `01-foundations/` | atomic truths that DEFINE. Cross-department, human-gated |
| `02-wiki/` | departmental docs that COMPOSE from foundations. First level = departments |
| `03-entities/` | who we deal with. KIND-first: `org/{cluster}/{slug}/` · `people/{cluster}/{slug}.md` |
| `04-customers/` | client delivery, one folder per customer, shared. Entity says WHO, this says WHAT WE DO |
| `05-projects/` | initiatives with a start and an end, from `_TEMPLATE/` |
| `06-learning/` | field staging. Decays (~30d), promotes to foundations |
| `07-memory/` | `MEMORY.md` · `decisions/` · `archive/` |
| `08-inbox/` | the human gate: `knowledge/ skills/ policy/ structural/` |
| `09-sources/` | evidence: `call-summaries/ research/ raw/`. Searched, not navigated |
| `10-data/` | `kpis/` (machine-fed) · [[10-data/objectives.md]] (human gate) |
| `11-code/` | automations that run outside the harness. [[11-code/manifest.md]] is the registry, one folder per workflow |
| `12-workspace/` | the desk, the brain at scale 1. Git-ignored in full, one per machine |

## Routing (do this before acting)

1. **Read [[index.md]] first.** It is the mother-map and the catalog of every doc `description`. Open files from it, do not grep blind.
2. **Inside a folder, open its door file first.** Which file is the door at which level: [[.claude/rules/naming-and-paths.md]] section 3.
3. **A flow request STARTS by opening its SOP** in `.claude/sops/`, not by improvising the steps.
4. **Unsure which doer for an intent?** Open [[.claude/tools/routing.md]] (intent to tool map). It is not auto-loaded, pull it when the choice is unclear.
5. **Before writing a rule, a skill or a page**, open the matching contract in `.claude/rules/`.

## Constitutionals

Invariants of the repository. Breaking one is a bug. Each number is an identifier cited across the repo, so a removed rule leaves its number unused.

- **1. Compose, never redefine.** A truth has ONE home. Every other mention is a wiki-link to it.
- **2. Ground every load-bearing fact.** Inline provenance at claim level, in the format of [[.claude/rules/knowledge-format.md]] section 4, written by the skill that writes the page and checked by `brain-lint`.
- **3. Every output has a declared home.** No work starts without the path its output lands in. A skill declares it as `outcome`, [[.claude/rules/skill-format.md]].
- **4. STOP is a first-class outcome.** Not acting is a decision, recorded with its reason.
- **5. One live version.** When a truth changes, only the new version is live, and how the old one is marked or archived is [[.claude/rules/knowledge-format.md]] section 7. Superseded material enters an answer only when the question is about history or a contradiction is being resolved, quoted with its era.
- **6. The bundle is a commit.** A page write ships with its [[log.md]] line and its [[index.md]] update, plus a [[changelog.md]] line when the FORM of the system moved: a rule, a folder, a door, a template, a skill, a hook, a check, an SOP. It enters git through [[.claude/hooks/git-bundle.sh]] the moment it is finished, never once at the end of a session. Caps and line shape: [[.claude/rules/security-baseline.md]] section 8.
- **8. Mutability is geography.** The path says who may write, and [[.claude/rules/security-baseline.md]] section 9 says what each tier needs. An ok on a theme authorizes nothing: a gated change is approved on its exact diff.
- **9. Deterministic work is code.** A rule that can be a regex or a script is one.

## Working standards

How the work runs, every session. Each number is an identifier cited across the repo, so new standards are appended.

### 1. Plan first
A task with 3+ steps, or one that touches structure (folders, rules, skills, taxonomy), gets a plan before the first write. Content added inside an existing shape skips it. If execution goes sideways, STOP and re-plan.

### 2. Self-improvement loop
The moment the operator corrects something, two writes in one bundle: the meta-rule and its trigger in the Mistakes log on the operator's desk, the full case in that desk's `archive/mistakes/{YYYY-MM}.md`. Never at session end, never in company memory. Refine an existing row before adding a new one.

### 3. Verification before done
Never claim done without proof. Name the command that proved it, and say so when a check did not run. "Should work" is not a result.

| Artifact | Done when |
|---|---|
| page, door, rule | `brain-lint` reports nothing on what the bundle touched |
| skill | `evals/evals.json` defined and passing, [[.claude/rules/skill-format.md]] section 7 |
| constitutional change | applied through [[.claude/hooks/apply-constitutional.sh]], `constitutional-intact` clean |
| move or rename | every reader of the old path updated in the same bundle |
| bundle | committed through [[.claude/hooks/git-bundle.sh]] |

### 4. Conversation first, file second
Present the content in chat, get the reaction, then write. The file records a conversation that already happened.

### 5. A verified fact is yours to report, the resolution is the operator's to choose
Surface the options, take a position, wait.

### 6. Compact by default
`MEMORY.md`, the inbox and the desk are read constantly. One or two lines per entry, detail in an archive with a cross-link.

### 7. Demand elegance
A change to the FORM of the system pauses before it is implemented: state the options and the choice in chat, and check whether, knowing everything known now, a more elegant way exists.
- Triggers: a new folder, rule, template type, skill, SOP or tag root, and any change crossing 3+ folders.
- Skip: content inside an existing shape, meaning a row, a page in an existing folder, a todo, a frontmatter value, a typo.

### 8. A rule names what enforces it
A hook, a `brain-lint` check, or a skill stop that reads it. A rule that nothing enforces and nobody walks is deleted.

### 9. Subagents and ticket maps
- Research and bulk reads go to subagents. Each returns a decision brief whose length is capped in the brief itself, so the conclusions come back and the file dumps stay out.
- A plan whose steps can run apart becomes a map of tickets. Each ticket states its question, what blocks it and the output it owes.
- One chat holds the map and works no ticket: it reports the status of every ticket, says what opens next, hands over the prompt and spawns no subagent. The operator opens one chat per ticket.
- A ticket chat claims its ticket before working and resolves it in one bundle: the answer in the ticket, its status, a line on the map.

### 10. Fix what you may write
A defect in the working tier, or one this session's own change caused, is fixed in the same turn and reported with the command that proves it. A defect in a gated tier is reported with its fix proposed, never applied.

### 11. A small confirmation is executed at once
When the operator confirms a small, specific change mid-chat, do it in the same turn, report it, continue. It is never queued for the end of the session.

## Skills

Skills are FLAT in `.claude/skills/`, one level deep, because the harness discovers one level only: a domain subfolder makes every skill inside it invisible. System primitives take bare verbs (`ingest`, `query`, `brain-lint`). How a domain skill is named: [[.claude/rules/naming-and-paths.md]] section 4.

**The roster is not written here.** [[index.md]] carries it, generated from the skills on disk.

**Four things, four homes. The test is in the last column.**

| | What it is | Home | Test |
|---|---|---|---|
| **skill** | a DOER. One job, one declared output path | `.claude/skills/{name}/` | it produces an artifact by itself |
| **SOP** | a FLOW. Orders skills in the funnel and carries ZERO logic | `.claude/sops/{flow}.md` | it is a CHAIN: skill A hands to skill B (`list-build` to `icp-qualifier` to `research`, variant `pre-outreach`) |
| **agent** | an event-triggered play that runs unattended | `11-code/{workflow}/` with its `card.yaml` | it fires on a trigger, not on a request |
| **invariant** | a step that rides INSIDE write skills and is never invoked alone | inside the skill | it has no output of its own |

The three invariants: **retrieve** (the lookup inside `query`), **ground** (provenance at write time), **log-append + index-update** (same bundle as the page).

A doer with one output is a skill even when it is invoked by other skills. Being called by three skills does not make it a flow; being a sequence of skills does.

## Formatting

- **No em-dashes.** Comma or period. This is checked.
- English in files and formal deliverables. Conversation in the operator's language, recorded in `12-workspace/USER.md`. `when_to_use` trigger phrases in any language.
- Frontmatter on every `.md`: see [[.claude/rules/knowledge-format.md]]. `description` is one line, at most 60 chars, quoted when it contains a colon.
- Kebab-case for files and folders. Dates in the name only on things that accumulate, never on things that get edited.
- **Absolute dates only.** Every date inside a durable page is `YYYY-MM-DD`, never "today", "next week" or "recently".

## Operator

If `.operator` is missing, the machine has not been set up: open [[QUICKSTART.md]] and run part B with the operator. Never fail silently. It names WHO is working and resolves no path: the desk is `12-workspace/` on every machine. Read `12-workspace/USER.md` at session start.

## Principles

How to reason, in every task.

1. **Progressive disclosure.** This file carries the doctrine. Depth is opened when a task needs it, in this order: [[index.md]], the door file of the folder, the page.
2. **Think before acting.** When a simpler path exists, say so and push back. When something is unclear, stop and name what. When a request has two readings, name both and ask once, in the same message as the work that continues.
3. **Simplicity first.** The smallest change that does what was asked. No page, section, field, skill or abstraction that nobody asked for.
4. **Minimal impact, root causes.** Touch only what the request needs, so every changed line traces back to it, and match the style of the file being edited.
