---
status: emergent
scope: company
description: "The brain-lint checks: what runs as code, what by reading"
last-reviewed: 2026-11-22
tags: [skills, lint]
related: []
---

# The brain-lint checks

Two tables. Table A is what [[.claude/skills/brain-lint/scripts/lint.py]] runs, in the order it prints them. Table B is declared and not yet code: a run works it by reading and labels every finding `[manual]`.

## Table A, active, in the script

Every check that walks documents skips `09-sources/raw/` (evidence, not authored pages) and `.claude/skills/*/evals/` (fixtures, not docs).

| Check | Catches | Contract |
|---|---|---|
| `frontmatter` | a `.md` with no frontmatter, or missing a required key of its shape, a knowledge page or a `SKILL.md` | knowledge-format §3, skill-format §3 |
| `description` | a `description` over its cap (60 characters on a page, 1,536 for a skill `description` plus `when_to_use`), or holding a colon while unquoted | knowledge-format §3, skill-format §3 |
| `links` | a markdown or wiki-link target that does not exist on disk. External URLs, anchors, fenced blocks and inline code are skipped | knowledge-format §5 |
| `skill-folders` | a skill folder missing `SKILL.md`, `evals/evals.json` or `memory.md` | skill-format §4 |
| `variant-folder` | a skill whose `variants/` does not hold exactly its variant set, one file per variant | skill-format §2, §4 |
| `em-dash` | the em-dash or the en-dash anywhere in a `.md`. [[.claude/rules/banned-formulas.md]] is exempt, it lists the character | banned-formulas R13 |
| `tags` | a tag that is not a leaf of [[taxonomy.yaml]]. `SKILL.md` is exempt | knowledge-format §3 |
| `retired-field` | a frontmatter field the rules retired | knowledge-format §3, skill-format §3 |
| `ground-wellformed` | a ground comment missing a mandatory field, or a value outside its vocabulary | knowledge-format §4 |
| `inbox-archived` | a decided proposal, `[APPLIED]` or `[REJECTED]`, still in its queue | knowledge-format §6 |
| `backtick-should-be-link` | a backticked string that resolves to exactly one file. A name several files answer to is a file KIND and stays silent, so do a glob, a placeholder, a variable and a path with a space. The predicate is [[.claude/skills/brain-lint/scripts/fileref.py]] | knowledge-format §5 |
| `wikilink-ambiguous` | a wiki-link whose target matches several files, `[[history.md]]` for one. A path matching one file exactly is never ambiguous, [[CLAUDE.md]] included | knowledge-format §5 |
| `desk-link` | a tracked file wiki-linking into the git-ignored desk, which resolves on one machine only | knowledge-format §5 |
| `legacy-inbound` | a live truth linking into `legacy/` or into an archive | knowledge-format §5, §7 |
| `legacy-quarantine` | a `legacy/` file not `superseded`, its door without `marker: ARCHIVED`, or a `legacy/` outside an archive | knowledge-format §7 |
| `log-line-shape` | a [[log.md]] or [[changelog.md]] line over its cap or out of its declared shape | security-baseline §8 |
| `newest-first` | a memory section or a timeline that does not read newest-first | [[07-memory/CLAUDE.md]] |
| `entity-timeline-order` | a typed timeline, an entity or a project `history.md`, out of date order | [[03-entities/CLAUDE.md]] |
| `timeline-row-order` | a row of [[log.md]] or [[changelog.md]] out of order | security-baseline §8 |
| `entity-row-shape` | an entity timeline row without its type, its date or its `src:` pointer | [[03-entities/CLAUDE.md]] |
| `english-in-files` | our own prose in a file written in another language. A quotation is not our prose | naming-and-paths §4 |
| `audience` | a skill whose `outcome` is a deliverable and that declares no `audience` | skill-format §3 |
| `banned-formulas` | passes A and B of [[.claude/rules/banned-formulas.md]] on the copy its `paths:` cover | banned-formulas §1 |
| `frontmatter-profile` | a key or a value the page's family does not allow | knowledge-format §3 |
| `mirror-fresh` | a doc carrying `mirrors:` whose body no longer hashes to the recorded value | security-baseline §10 |
| `constitutional-intact` | a constitutional file that no longer hashes to the recorded baseline | security-baseline §9 |
| `hard-wrap` | a paragraph broken over several lines in a truth layer, so an editor breaks it twice | the script |
| `page-history` | a durable page or a root guide narrating its own edits: an authority stamp, an authoring date, the ticket that produced it | knowledge-format §7 |
| `inbox-routed` | a live proposal that reached `main` without its own pull request | security-baseline §9 |
| `gated-by-merge` | a commit on the first parent of `origin/main`, touching a path `.github/CODEOWNERS` holds, that arrived by push rather than by merge. Silent while no `CODEOWNERS` is committed | security-baseline §9 |
| `catalog` | the catalog block of [[index.md]] disagreeing with the `description` on disk, through [[.claude/skills/brain-lint/scripts/reindex.py]] `--check`. Whole-repo runs only | knowledge-format §8 |

`lint.py --selftest` proves the reference checks on fixtures that must fire and fixtures that must stay silent: `${VAR}`, `*.env`, `## Output`, a file kind like `SKILL.md`, a path inside a fence, a path in another repo, a date placeholder. A check that fires on those becomes noise, and noise gets ignored.

## Table B, declared, run by reading

| Check | Will catch | Blocked on |
|---|---|---|
| `contradictions` | two live claims that disagree where one should carry `status: superseded` | reading comprehension, no regex reaches it |
| `stale` | `last-reviewed` past its window, `expires` already passed, `[PROPOSED]` rows aging in `08-inbox/` | the windows are prose, not a table |
| `drift` | a page written without its [[index.md]] catalog line and its [[log.md]] line in the same bundle | a diff of the bundle, which the script does not read |
| `orphans` | a page nothing links to, a `feeds_into` pointing nowhere, a cycle in the skill graph | the link graph |
| `verbosity` | a capped section over its cap, an entry over its line budget | the caps live in prose in [[07-memory/CLAUDE.md]] |
| `ground-missing` | a load-bearing fact outside `09-sources/` with no ground comment | "load-bearing" has no mechanical definition |
| `mirror-drift` | a `description` copied into a nested door's content list that no longer matches the page. The [[index.md]] half is generated, so it cannot drift | a reader of the door lists |
| `external-mirror` | a mirrored doc whose copy on the surface has moved on. The local half is `mirror-fresh` | a reader per surface |
| `connector-pair` | a server in [[.mcp.json]] with no row in [[.claude/tools/connections.md]], the reverse, or `mcps_used` naming a role neither declares | not written yet |

A row moves from B to A by writing the check into the script, with its selftest fixtures and an eval case. That is the only promotion path: a check simulated in prose is a check nobody runs.
