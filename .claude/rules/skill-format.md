---
paths: [".claude/skills/**"]
status: canonical
scope: company
description: "How a skill is written: flat name, tiers, evals"
last-reviewed: 2026-11-22
tags: [rules, skills, format]
related: []   # maintained by lint
---

# skill-format.md, how a skill is written

## 1. What a skill is

| Rule | Scope | Enforced by |
|---|---|---|
| A DOER carrying the PATH, never the knowledge: a business fact moves to `01-foundations/` or `02-wiki/` and the skill points at it. The SOP orders skills ([[.claude/rules/sop-format.md]]), the skill orders stops, a stop opens ONE variant of ONE foundation | `.claude/skills/**` | §9 |
| Does it change when the company changes? Company truth (WHICH answer) goes to the brain, invariant method (HOW) stays in the skill. Asked before the residency test of §4, it keeps a skill portable | new material | reading |
| Minimo lintabile, non barocco: every field maps to a check | this rule | `brain-lint` |

## 2. Two axes, and domain lives in the name

| Rule | Scope | Enforced by |
|---|---|---|
| `tier`: `infrastructure` writes SHARED surfaces (`sync/crm` writes everyone's CRM), immutable, caretaker-only, never clonable. `shared` = the org library, proposal-gated. `personal` = a desk, free-write, referencing foundations, never copying them | `SKILL.md` | `frontmatter-profile` |
| `validation` picks the gate, §7. FLAT: only `.claude/skills/<skill-name>/SKILL.md` is discovered, a subfolder hides its skills | `SKILL.md`, skills dir | `frontmatter-profile`, harness, `skill-folders` |
| A skill's name says in plain words what it gives the person who runs it, kebab-case: a verb for a system job (`ingest` `query` `sync`), a self-explanatory name for a GTM job (`recap` `competitor-watch` `crm-hygiene`). Domain is never a prefix or a field. A job a user looks for by name is its own skill; VARIANTS, one file each in `variants/`, are kept for one job whose input changes and whose output stays the same kind, as `outreach` | names | `retired-field`, `variant-folder` |

## 3. Frontmatter schema (mandatory on every SKILL.md)

    ---
    name: process-call                       # kebab-case, = folder name
    description: <verb-first, key use case first, triggers, "Not for:">
    when_to_use: <trigger phrases + example requests, any language>
    goal: <1 line, the intent>
    outcome: <artifact + EXACT path>
    audience: customer-facing                # deliverables only
    inputs:
      required: [transcript]                 # missing -> hard STOP + flag the gap
      recommended: [deal-id, prior-summary]  # missing -> proceed + [UNAVAILABLE]
    tier: shared                             # infrastructure | shared | personal
    validation: verifiable                   # verifiable | outcome-anchored
    status: draft                            # draft | active | deprecated
    mcps_used: [breakcold, fireflies]        # declared tools + egress
    feeds_into: [ingest]                     # optional, lint skill graph, NEVER a router
    version: 1                               # optional, versions are the experiments
    last_updated: YYYY-MM-DD                 # optional
    model: sonnet                            # optional hint, never Opus on bulk-read
    ---

| Rule | Scope | Enforced by |
|---|---|---|
| `description`: verb-first, key use case first, explicit `Not for:`, written for DISCOVERY. With `when_to_use` (trigger phrases, appended by the harness) at most 1,536 characters. Undertriggering is worse than overtriggering | `SKILL.md` | `description` (check 2) |
| `outcome` = the EXACT path the skill writes (§6). Inside `01-foundations/` `02-wiki/` `03-entities/` `07-memory/` it obliges ground, [[.claude/rules/knowledge-format.md]] §4 | `SKILL.md` | §9 |
| `audience` is required only when the `outcome` path is a DELIVERABLE (`04-customers/`, `12-workspace/01-workstreams/content/02-artifacts/`), never because of `mcps_used`. Absent = `internal`, never written. It fires weight rule 1 | `SKILL.md` | `audience` (check 17) |

| `audience` | Imposes |
|---|---|
| `customer-facing` | facts below `0.9` verified before handoff, formatting part of the deliverable, HTML or slides checked rendered |
| `prospect` | the above, plus ego protection: the problem named at category or stage level, never personal |
| `investor` | the above, plus every number traced to its primary source, never a downstream summary |

| Rule | Scope | Enforced by |
|---|---|---|
| `inputs`: a missing `required` = hard STOP with the gap flagged, a missing `recommended` = proceed and declare `[UNAVAILABLE]` | runs | skill stops |
| `status` moves by a HUMAN, never a clock: `draft` by the author, `active` once it ran with passing evals (the clean operator or the caretaker), `deprecated` by the caretaker with the replacement named. The folder is KEPT while any reader still points at it, and DELETED in the bundle that repoints the last one, which is the only state in which deleting loses nothing. Staleness (30 days uninvoked) is measured by the `weekly-skill-review` routine from `skill-usage`, never written: deprecation is a choice, not disuse | `SKILL.md` | `frontmatter-profile`, `skill-usage.sh` |
| `mcps_used` reconciles with [[.mcp.json]] and [[.claude/tools/connections.md]], and web access lists a web tool. No `egress:` field: the governed-egress contract, domains and rate, lives once in [[.claude/tools/routing.md]] and every skill that touches the web reads it there | `SKILL.md` | pending: `connector-pair` |
| RETIRED, never reintroduced: `trigger` `kind` `owned_by_agent` `review_gate` `domain` `primitive` `ontology_type` `layer`, and `scope` (a skill uses `tier`). Discovery reads only `name` + `description` | frontmatter | `retired-field` (check 10) |

## 4. Folder anatomy (never a naked skill)

    .claude/skills/{skill-name}/
    ├── SKILL.md              # REQUIRED, path-only, under 200 lines (§5)
    ├── variants/            # one file per variant, the SET is this folder
    ├── evals/                # REQUIRED, one folder per case, NN-slug/, run by `claude plugin eval` (§7)
    ├── memory.md             # REQUIRED, learnings + rejected patches
    ├── worked-examples/      # optional, field-born example + mirror skeleton
    ├── prompts/              # optional, skill-private
    ├── schemas/              # optional, skill-private
    └── scripts/              # optional, deterministic parts as CODE

| Rule | Scope | Enforced by |
|---|---|---|
| `SKILL.md`, the case folders of `evals/` with the `evals/evals.json` that lists them, and `memory.md` are required | every skill | `skill-folders` (check 4) |
| `prompts/` and `schemas/` hold this skill's material only: a second skill moves it to `02-wiki/{department}/`, a second department to `01-foundations/`, [[.claude/rules/knowledge-format.md]] §2. What the learning loop writes into is never skill-private, the `structural` tier stalling every promotion | private folders | §9, [[.claude/rules/security-baseline.md]] §9 |
| `variants/` holds ONE file per variant, named for it, and the FOLDER IS THE SET: nothing else declares it, so nothing can disagree with it. Stop 0 resolves the name and opens that file. A skill with one variant keeps the stops in `SKILL.md` and the folder is absent | variants | `variant-folder` |
| `schemas/` keeps what a variant is NOT: a shape every variant fills (`quality-gate.md`), a method one stop runs ([[.claude/skills/write/schemas/hook-method.md]]), a format the output takes ([[.claude/skills/research/schemas/brief-format.md]]). Read the two the same way and a lister cannot tell a situation from a shape | private folders | reading |
| Residency test: delete the skill, is the file still true? No = its private procedure ([[.claude/skills/process-call/variants/prospect.md]]). Yes = knowledge for the brain. No `references/`, a deliberate divergence from the Anthropic guidance, whose skills travel without a brain. `worked-examples/` point and never copy, promoted through `06-learning/`, never `assets/` | skill files | reading |
| `memory.md` ships EMPTY in this template, because people download the skills: a lesson of whoever built the skill goes to its body or its `schemas/`. It is READ at the first stop, WRITTEN only on an operator correction, a STOP record or a new learning, append-only, overflow archived in the folder. A recurring lesson is PROPOSED through `08-inbox/skills/`, never self-applied | `memory.md` | first stop, `inbox-route.sh` |

## 5. SKILL.md body (the path)

| Rule | Scope | Enforced by |
|---|---|---|
| Path-only, under 200 lines, zero copied knowledge: a longer body is leaking knowledge, extract it | body | §9 |
| Sections, in this order: `## How it works` (the stops), `## Output` (the `outcome` home, a router if dynamic, the STOP record), `## References` in Format A, `- Description: [[full/path.md]]`, never backticks or an italic footer. When to use the skill and when not live in `description` and `when_to_use` only: the body loads after Claude has picked the skill | body | §9 |
| A stop opens ONE VARIANT of ONE foundation (`icp/exclusion-rules.md`, never `icp/`), 1-2k tokens. 3+ sources require a compaction stop: the generator works from a task brief, and the check covers the BRIEF. Log what was opened AND skipped. The DEPOSIT close reinforces the edges touched | stops | §9 |
| Deterministic parts are CODE in `scripts/`. NEVER a hardcoded domain truth (names, pillars, format codes, stages, routing targets): open the foundation that owns it | body | §9 |
| One door per domain (client delivery = ONE door). Defaults at every choice, skill-as-function via `inputs`. Imperatives that explain WHY, no ALL-CAPS, worked examples where format matters. No Invoke, Dependencies, refresh cadence or chain-position prose (that is `feeds_into`) | body | reading |

## 6. Output-routing is a HARD rule, STOP is a first-class outcome

| Rule | Scope | Enforced by |
|---|---|---|
| No skill without an output home (`outcome` with a path), a router when dynamic. It writes there OR emits a motivated STOP record, never a silent empty output | skills | §9, `log-line-shape` admits `{skill}/stop` |
| Synthesis skills declare what they do NOT know, plus freshness from inline metadata | synthesis skills | reading |

## 7. Evals

`evals/NN-slug/`: one folder per case, in the format of `claude plugin eval`, as the guide [how-to-build-a-skill](https://github.com/pietroacerbis/how-to-build-a-skill) section 7 builds them. `prompt.md` holds the request as the operator types it, under the runner's frontmatter (`description`, `tags`, `max_turns`, `timeout_seconds`, `allowed_tools`). `graders/` holds one check per file. `case.yaml` and `scaffold.sh` seed the case's workspace with a copy of the brain when the skill needs it. Each case runs with the skill and without it: the difference in score is what the skill adds. `evals/evals.json` lists the case folders and holds no check.

| Rule | Scope | Enforced by |
|---|---|---|
| 10 to 15 realistic cases, one per mistake seen in `memory.md`, at least one per STOP the skill declares and one where a sibling skill should fire instead. A day-0 set of 2 or 3 cases is legal, as long as it runs | `evals/` | `skill-folders`, [[CLAUDE.md]] working standard 3 |
| A case where the skill fires carries `graders/fired.md` (`tool_used: Skill`) and at least one grader on the result; a case where it must not carries `graders/not-fired.md`, scored in both arms | cases | reading |
| Rule graders certify the form (`regex`, `file_exists`, `tool_used`, `tool_order`) and cost nothing; an `llm` judge checks the substance, one claim per grader | graders | reading |
| A suite runs from a copy of the brain without `.git`, never from the live repo; a real action never leaves the machine, the report stays local (`--no-publish`) and its results outside git | runs | `scaffold.sh` refuses a source holding `.git` |
| `verifiable` (`sync`, `process-call`, `dedup`, `brain-lint`, format skills): the evals govern alone. `outcome-anchored` (`outreach`, `write`, `research`): the evals certify FORM, outcome over weeks is the judge, small N stays directional, never auto-recalibration. A merged skill declares the tier that PROTECTS most and the validation that CLAIMS least | `validation` | reading |

## 8. Naming

| Rule | Scope | Enforced by |
|---|---|---|
| kebab-case, flat, `SKILL.md`, `evals/NN-slug/`, `worked-examples/`. English, Italian only in `when_to_use`. Two-digit knowledge paths, never `0-foundations/`. Root [[index.md]] lowercase | skills | [[.claude/rules/naming-and-paths.md]] §4 |

## 9. Checklist for `brain-lint`

| Check | Enforced by |
|---|---|
| Frontmatter keys and values, the description cap, no retired field, flat complete folder, registered in [[index.md]] | `frontmatter`, `frontmatter-profile`, `description`, `retired-field`, `skill-folders`, `catalog` |
| `mcps_used` reconciled, `feeds_into` without orphans or cycles, never a router | pending: `connector-pair`, `orphans` |
| `outcome` written or a STOP record, ground declared for the four folders, the body rules of §5, single-consumer `prompts/` and `schemas/`, banned-formulas clean with swap-test above 30% | reading |
