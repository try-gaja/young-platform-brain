---
status: emergent
scope: company
description: "The deal file cohort.py reads, column by column"
last-reviewed: 2026-11-22
tags: [skills, icp]
related: []
---

# The deal file

Skill-private shape for `icp-builder`. Stop 2 writes `deals.csv` in a scratch folder outside the repository, one row per closed deal, and hands it to [scripts/cohort.py](../scripts/cohort.py). Every value is read from the CRM or the export the operator handed over; the field slugs come from [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] and [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]].

| Column | What goes in it |
|---|---|
| `deal_id` | the CRM id of the deal, the source a claim on the page points back to |
| `company`, `domain` | the account the deal belongs to |
| `outcome` | `won` or `lost`, read from the deal's closing stage |
| `industry` | the company's industry, as the CRM writes it |
| `headcount` | the size band, written the same way on every row so the counts group |
| `country` | the country of the headquarters |
| `funding_stage` | the last round, or empty |
| `value` | the deal amount, a number, one currency for the whole file |
| `created`, `closed` | `YYYY-MM-DD`, the cycle is the days between them |
| `signer_role` | the role of the person who signed, from the contact's buy role or title |
| `source` | how the deal was sourced, as the CRM records it |

An empty cell is a field the CRM does not hold for that deal. It is counted as `/` and never filled by this skill.
