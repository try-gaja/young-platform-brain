---
status: emergent
scope: company
description: "The three inputs of engagement.py, column by column"
last-reviewed: 2026-11-22
tags: [skills, scoring]
related: []
---

# The inputs of the arithmetic

Skill-private shape for `engagement-tracker`. Stops 1 to 3 write these three files in a scratch folder outside the repository, and stop 4 hands them to [scripts/engagement.py](../scripts/engagement.py). Nothing here is a value: every number is copied from [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]] at run time.

## accounts.csv

| Column | What goes in it |
|---|---|
| `domain` | the account's domain, the join key with every touch |
| `name` | the account as the CRM names it |
| `open_deal` | `yes` when a deal on the account sits in an open stage of the deal record, `no` otherwise |

## touches.csv

One row per touch inside the window, plus the meetings booked ahead of today.

| Column | What goes in it |
|---|---|
| `domain` | the account the person belongs to, read off their email domain or the CRM relation |
| `person` | who did it, an email or a profile URL, so the cap applies per person |
| `channel` | the channel as the page's outcome tables name it, `mail`, `crm`, `calendar`, `linkedin` in a ranked run |
| `outcome` | in a scored run, the outcome name exactly as the page writes it; in a ranked run, what happened in two words, `replied`, `meeting held` |
| `direction` | `in` when they did it, `out` when we did |
| `date` | `YYYY-MM-DD`, the day it happened, or the day the meeting is booked for |
| `source` | the id a person can reopen: the activity, the thread, the event |

## scoring.json

Written only in a scored run, from the page.

    {
      "stages": [{"name": "<stage>", "min": <lower bound>}, ...],
      "override": {"stage": "<stage>", "outcome": "<outcome that marks it>", "open_deal": true},
      "outcomes": [{"channel": "<channel>", "outcome": "<outcome>", "points": <n>, "cap": <n or null>}, ...]
    }

- `stages`: every stage the page scores, with the lowest score that reaches it. A stage the page does not score is not listed here.
- `override`: the stage the page sets directly, the outcome that sets it and whether an open deal is required. Absent when the page declares none.
- `cap`: instances counted per person and outcome inside the window; `null` when the page leaves it uncapped.
