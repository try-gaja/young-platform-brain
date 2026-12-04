---
status: canonical
scope: company
description: "How a flow is written: SOP contract, stops, audit trail"
last-reviewed: 2026-11-22
tags: [rules, sops]
paths: [".claude/sops/**"]
related: []   # maintained by lint
---

# sop-format.md, how a flow is written

## 1. What an SOP is

| Rule | Scope | Enforced by |
|---|---|---|
| SOP = the BUSINESS FLOW: funnel-ordered, it sequences skills and carries ZERO logic, which lives in foundations | `.claude/sops/` | §6 |
| Test: a CHAIN. Skill A produces what skill B consumes and the SOP declares the handoff (`list-build` → `icp-qualifier` → `research` → the booked call) | SOPs | reading |
| A doer several skills call (pre-write contract, formatting gate, lookup) is a skill or an invariant, never a flow | doers | reading |
| `.claude/sops/{flow}.md`, one per BUSINESS FLOW, never per play. Event-triggered plays are automations, [[11-code/CLAUDE.md]] | SOPs | reading |
| The SOP orders skills, the skill orders stops, each stop opens ONE variant of ONE foundation. A stop names a skill by its flat name | stops | harness discovery |

## 2. When a flow earns an SOP

| Rule | Scope | Enforced by |
|---|---|---|
| Written AFTER the flow was walked (journal + artifact), never pre-emptively | SOPs | §6 |
| `.claude/sops/` is born empty and grows one walked flow at a time. An SOP no longer walked is retired | `.claude/sops/` | reading |

## 3. An SOP declares four things

| Rule | Scope | Enforced by |
|---|---|---|
| 1. Entry contract, input-agnostic: every source enters stop 1, a new use case is a new INPUT, never a new SOP. It states what a valid input is | SOPs | §6 |
| 2. Stops: ordered, each naming its SKILL (and variant), no copied content. Membership = the HANDOFF axis alone, the artifact arriving from the previous stop. TIMING (per artifact or batched) decides nothing: `post-performance-track`, handed the post of `write/post`, is a batched stop, `distil`, handed nothing, is none | SOPs | §6 |
| A skill handed nothing runs on a cadence in `12-workspace/RHYTHM.md`, referenced where it closes a loop, never numbered | cadence skills | reading |
| 3. Output and residency: live state → the CRM, method artifacts → the desk in `12-workspace/`, lessons → `06-learning/` | SOPs | §6 |
| 4. Audit trail: stops fired, stops skipped and why, what was opened and what skipped | runs | §6 |

## 4. Stop rules (lazy evaluation)

| Rule | Scope | Enforced by |
|---|---|---|
| Conditional: each stop declares its skip condition, and a skip is a recorded decision | stops | §6 |
| Waterfall: cheap checks first (exclusion gate, then enrichment, then drafting), so a kill at stop 2 never pays for stop 5 | stops | reading |
| Persist immediately: each stop writes on completion, resume from the progress manifest | stops | reading |

## 5. One-way arrows and invocation

| Rule | Scope | Enforced by |
|---|---|---|
| The SOP points at skills and foundations, nothing points back. Who uses a skill: [[index.md]] and run-log telemetry | SOPs | reading |
| Not harness-invocable: flow work STARTS by opening the SOP | flow requests | [[CLAUDE.md]] routing step 3 |

## 6. Checklist (lint-checkable)

| Check | Enforced by |
|---|---|
| Frontmatter per [[.claude/rules/knowledge-format.md]]: `description` `status` `scope` `paths` | `frontmatter`, `frontmatter-profile` |
| Walked before written. Entry contract input-agnostic. Every stop fires a skill or opens a variant, zero inline knowledge. Skip conditions per stop. Residency respected. Audit-trail section present | reading |
