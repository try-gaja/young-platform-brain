---
status: canonical
scope: company
description: "Registry of active automations. Empty is valid"
last-reviewed: 2026-09-11
tags: [contract, automation]
related: []
---

# Manifest, active automations

**If it runs, it is here.** An empty table means nothing is running, which is a valid and honest state. Nothing executes from a file nobody registered.

| Workflow | Trigger | Runtime | Status | Last run | Last success |
|---|---|---|---|---|---|
| _(none yet)_ | | | | | |

## What a row owes

A workflow enters this table when two things are true: its folder exists at `11-code/{workflow}/` with a `card.yaml`, and it has run at least once. Before that it is an intention rather than an automation, and an intention listed here makes the table lie.

Each workflow folder holds its card, its script, its `prompts/` and its `runs/`. `runs/` is gitignored, because a run record is machine exhaust and it does not travel.

## The anti-zombie rule

This table is read as a claim that every row is ALIVE. A row whose workflow has not run since its declared cadence is a zombie, and a zombie is worse than an empty table: somebody is counting on work that stopped happening and nothing said so. `Last success` is the column that catches it, so it is filled by the run and never by hand.
