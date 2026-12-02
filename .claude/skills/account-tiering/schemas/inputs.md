---
status: emergent
scope: company
description: "The two inputs of tiering.py, field by field"
last-reviewed: 2026-11-22
tags: [skills, scoring]
related: []
---

# The inputs of the placement

Skill-private shape for `account-tiering`. Stops 1 to 3 write these two files in a scratch folder outside the repository, and stop 4 hands them to [scripts/tiering.py](../scripts/tiering.py). Every value is read at run time from [[02-wiki/04-revenue-operations/01-context/02-scoring/account-tiering.md]], the CRM and the newest engagement run.

## accounts.csv

| Column | What goes in it |
|---|---|
| `domain` | the account's domain, the join key with the previous run |
| `name` | the account as the CRM names it |
| `verdict` | the gate verdict, `in`, `conversation`, `outside` or `kill`; empty when none is recorded |
| `fit_score` | the Account Score, 0 to 100, empty when the account carries none |
| `fit_state` | `verified` or `provisional`, as the record says |
| `engagement` | the stage of a scored engagement run, or `high` or `low` from the fallback, empty when nothing was read |
| `engagement_basis` | `stage`, `touch`, `signal` or `none`: where the reading came from |

## cuts.json

    {
      "fit_high_min": <the score at and above which fit is high>,
      "engagement_high": ["<stage>", ...],
      "tiers": {"high/high": "<tier>", "low/high": "<tier>", "high/low": "<tier>", "low/low": "<tier>"},
      "order": ["<tier>", "<tier>", "<tier>", "<tier>"]
    }

- The cell key is fit, then engagement.
- `order` is the order the page ranks the tiers in, the one the report is sorted by.
