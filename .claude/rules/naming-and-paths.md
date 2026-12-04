---
status: canonical
scope: company
description: "Names and homes: tree, numbering, birth checklists"
last-reviewed: 2026-11-22
tags: [rules, naming, paths]
related: []   # maintained by lint
---

# naming-and-paths.md, names and homes

## 1. The tree

| Rule | Scope | Enforced by |
|---|---|---|
| `.claude/` = the shared system and Claude Code configuration. Numbered tree = knowledge, plus `11-code/` for runs outside the harness. Top folders: [[CLAUDE.md]] | root | reading |
| The local Claude Code plugin and its marketplace catalog live together in `.claude/mods/`. Their manifests live in `.claude/mods/.claude-plugin/`, registered through [[.claude/settings.json]] | harness configuration | Claude Code marketplace loader |
| Families `01-identity/ 02-audience/ 03-offer/ 04-narrative/`. Departments, the five areas: `01-product-marketing/ 02-demand-generation/ 03-sales-enablement/ 04-revenue-operations/ 05-customer-success/` | `01-foundations/`, `02-wiki/` | reading |
| `04-customers/` is flat, a slug per signed customer, from `_TEMPLATE/` | `04-customers/` | reading |
| Two-digit, append-only: the next free number, a renumber only by authored decision, the full `NN-name` in every path | numbered folders | reading |
| Numbered sub-folders in `01-foundations/`, `02-wiki/`, `12-workspace/` and desk workstreams, named elsewhere | trees | reading |
| A department is born with `01-context/` (what is true around it), `02-docs/` (what it made, how it runs), an empty `03-archive/`. Sub-folders in `01-context/` only once flat is unreadable | departments | reading |
| Retired material: the `archive/` beside its family, pre-pivot imports in `archive/legacy/` (no exit), our superseded docs at its root | families | `legacy-quarantine` (check 20) |
| `archive/` takes the LAST sibling number, renumbering when a sibling is born. `legacy/` unnumbered | archives | reading |

## 2. New-department birth checklist

| Rule | Scope | Enforced by |
|---|---|---|
| ZERO root changes to add or delete a department, else stop. Birth: `mkdir 02-wiki/{NN}-{department}/` per [[.claude/rules/knowledge-format.md]], [[index.md]] lines at ingest, a desk workstream by entitlement, evidence `09-sources/`, relations `03-entities/`, flows `.claude/sops/` | departments | `catalog` |

## 3. Per-folder file doctrine (one job, one name)

| Rule | Scope | Enforced by |
|---|---|---|
| Door by LEVEL: nested `CLAUDE.md` on every top-level numbered folder, new ones too. `README.md` on a sub-folder written into. Never both, none if only navigated | folders | declared, [[.claude/rules/knowledge-format.md]] §9 |
| `CLAUDE.md` door: what, shape, doctrine, routing. Thin, no counts. Root at most 200 lines. None in `.claude/` | top folders | reading, `bash-safety.sh` |
| Knowledge macro-folder door: `## Contents`, a line per doc, the doc's `description` | knowledge doors | [[.claude/skills/brain-lint/scripts/reindex.py]], `catalog` |
| `README.md` door: format, writer, lifecycle, how to fill it | sub-folders | reading |
| Root [[index.md]]: a line per top folder, every `description` outside accumulating folders. `index.md` is a KIND: cite by full path | repo | `catalog`, `wikilink-ambiguous` |
| EPISODE folders (dated files) and SUBJECT folders (a directory per thing, like `03-entities/`, one index per family) keep their own `index.md`, one root line each. Test = kind, never count | accumulating folders | `reindex.py`, `catalog` |
| `_overview.md` = a variant parent's SPINE: invariants, routing. The underscore only for `_overview`, `_TEMPLATE` | variant parents | reading |
| System docs state FORM, never STATE: what goes stale unedited lives only in a field built for state, naming what moves it | rules, doors, skills | reading, no lint by decision |

## 4. Names

| Rule | Scope | Enforced by |
|---|---|---|
| kebab-case. Uppercase `SKILL.md` `CLAUDE.md` `README.md` `MEMORY.md` `USER.md`, and the reader guides at the root, [[QUICKSTART.md]] the first. Lowercase [[index.md]], [[log.md]], [[changelog.md]], `.claude/tools/` | paths | reading |
| Skills FLAT at `.claude/skills/{skill-name}/SKILL.md`, the one level discovered: a skill's name says in plain words what it gives, and domain is never a prefix, [[.claude/rules/skill-format.md]] §2 | skills | harness, `skill-folders` |
| Routine = an automation, its `card.yaml` in `11-code/` = its contract. SOP = a flow. "variants", never sub-skills | vocabulary | reading |
| Dates in names only on what ACCUMULATES, never on what is EDITED: [[.claude/rules/knowledge-format.md]] §7 | filenames | reading |
| English in files. Chat in the operator's language, recorded in `12-workspace/USER.md`. `when_to_use` triggers in any language. `CLAUDE.md` canonical, [[AGENTS.md]] redirect on demand | files | `english-in-files` |

## 5. Operator identity

| Rule | Scope | Enforced by |
|---|---|---|
| `.operator`: one git-ignored root line, the slug, set once. WHO, never a path. Missing: the machine is not set up, run [[QUICKSTART.md]] part B, never guess | machine | `.gitignore`, [[.claude/hooks/session-context.sh]] |
| Desk = `12-workspace/`, ONE operator: a second needs the level back or their own repo. No `_private/`: read by all, written by the owner | desks | reading |

## 6. Git hygiene

| Rule | Scope | Enforced by |
|---|---|---|
| [[.gitignore]]: `.operator` `.env` `.claude/telemetry/` `*.usage.json` `11-code/*/runs/`, OS and editor noise | repo | `.gitignore` |
| Birth: secrets scan before the first commit, PII-free, `.operator` created, `.gitignore` proven by staging, telemetry hook proven | new repo | checklist |
| [[.claude/tools/connections.md]] = the stack: which vendor fills each role, its state and how it is wired, keys and pairs per [[.claude/rules/security-baseline.md]] §4, §10 | connectors | pending: `connector-pair` |

## 7. Rules governance

| Rule | Scope | Enforced by |
|---|---|---|
| CLOSED SET: `naming-and-paths` `knowledge-format` `skill-format` `sop-format` `security-baseline` `banned-formulas` `input-scan`. A new file = Pietro's explicit ok | rules | `constitutional-intact` |
| `brain-lint` walks every rule. Unwalked or uncheckable = retired | rules | `brain-lint` |
| `paths:` loads a rule on demand. Always-on: `naming-and-paths`, `security-baseline` | rules | harness |
