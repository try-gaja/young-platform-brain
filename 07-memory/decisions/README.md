---
status: active
scope: company
description: "How a company decision is recorded"
last-reviewed: 2026-11-22
tags: [memory, navigation]
related: []
---

# decisions, one file per decision

One file per decision that needed context, alternatives and consequences written out, `{YYYY-MM}/YYYY-MM-DD-{slug}.md`, in the month folder of its date. This folder ACCUMULATES, so it carries its own index and the root index points here with one line rather than one line per decision.

## What earns a file

**A company decision is STRATEGIC: a pivot, a market, a price, a hire.** Process and policy stay in the project record that produced them. A rule about how the PRODUCT behaves is process, however well argued.

The test is not how much was argued. It is whether the decision binds the company rather than one piece of work.

## What a decision file holds

| Section | What it answers |
|---|---|
| frontmatter `status` | `proposed`, `active`, `superseded`, `expired`, `rejected` or `needs-review` |
| **The decision** | one paragraph, what was decided, in the present tense |
| **What it beat** | the alternatives that were on the table and why each lost. A decision with no rejected alternative was not a decision |
| **Why now** | the thing that forced it. A decision with no forcing event was a preference |
| **What it obliges** | who has to do what differently from today |
| **How it would be reversed** | what evidence would make this wrong. Written at the moment of deciding, while it is still honest |

## The shape

Copy [[07-memory/decisions/_TEMPLATE/decision.md]] into the month folder of its date and name it `YYYY-MM-DD-{slug}.md`. The template carries the six sections above plus one the table does not: **what this does not decide**, which is what stops a file being quoted for a neighbouring question nobody agreed to.

## The rules

1. **Supersede in place.** A reversed decision keeps its file, takes `status: superseded`, and points at the one that replaced it. Never delete, never edit the original to say the new thing.
2. **The one-line summary also lands in [[07-memory/MEMORY.md]]**, in the Decisions log, capped at 20 rows. Over the cap the oldest move to `07-memory/archive/`.
3. **Dates are absolute.** `YYYY-MM-DD`, never "last quarter". The date in the filename is the date it was taken.
4. **A decision taken inside a project is logged in that project's `history.md` first.** It reaches this folder only when its scope is company-wide.
