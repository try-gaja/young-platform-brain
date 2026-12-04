---
status: canonical
scope: company
description: "Contract of data: machine KPIs, human objectives"
last-reviewed: 2026-09-11
tags: [data, contract, metrics]
related: []
marker: CANONICAL
---

# 10-data, the numbers

    objectives.md   NSM and OKRs, company and department. Human gate
    kpis/           measured values. MACHINE-FED, never written by hand

## What belongs here

Anything that is a NUMBER and gets watched over time. If somebody would ask "is it going up?", it lives in this folder.

| Kind | Where | Example |
|---|---|---|
| Product usage | `kpis/` | weekly active users, activation rate, feature adoption |
| Audience | `kpis/` | newsletter subscribers, followers, list growth |
| Pipeline and revenue | `kpis/` | meetings held, win rate, cycle length, ARR, churn |
| Marketing | `kpis/` | traffic, conversion by source, cost per meeting |
| Delivery | `kpis/` | time to first value, tickets, health score distribution |
| The intent behind all of it | [[10-data/objectives.md]] | the north star metric, the OKRs, company and department |

**The split is who writes it.** `kpis/` is fed by whatever measures the thing. [[10-data/objectives.md]] is written by a person deciding what to aim at. A number and the intention behind it are two different artifacts, and merging them produces a target somebody quietly edits to match the result.

**What does NOT belong here**: the reasoning about a number. Why the win rate moved is a decision in `07-memory/decisions/` or an analysis in the department that owns it. This folder holds the value, not the argument.

## Rules

- `kpis/` is written by automations only. A number typed by a human here is a number nobody can trace, and it will be believed anyway. The folder is born with the first routine that feeds it, not before.
- [[10-data/objectives.md]] is the opposite: humans set intent, machines never touch it.
- A number quoted in a doc links here rather than being restated, so there is one place to correct when it moves.
