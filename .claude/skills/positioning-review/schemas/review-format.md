---
status: emergent
scope: company
description: "The shape of a positioning review, and its tags file"
last-reviewed: 2026-11-22
tags: [skills, positioning]
related: []
---

# The positioning review

Skill-private format for `positioning-review`. Written at stop 7 to `09-sources/research/{YYYY-MM-DD}-positioning-review.md`, dated because reviews accumulate and a later one never edits an earlier one. It is evidence, so it carries no ground marker: the marker goes on the page an approved edit lands on.

## Frontmatter

    ---
    status: emergent
    scope: company
    description: "Positioning review, {YYYY-MM-DD}"
    last-reviewed: {YYYY-MM-DD}
    tags: [research, positioning]
    related: []
    ---

## The sections, in this order

1. **Read this first.** Five to eight findings that change what the company says, each naming its counts. No table.
2. **What resonates.** `| Claim | Page | Organisations | Calls | In their words |`, the quotes verbatim, separated by a middle dot, the organisation and role after each.
3. **What falls flat or confuses.** The same table, plus what the buyer mapped the claim onto.
4. **What buyers say that the pages never claim.** The pattern, the organisations, the quotes.
5. **Competitors' moves.** `| Competitor | Move | Date | Source | Named in calls |`, and the age of each competitor page read.
6. **Market moves.** `| Move | Date | Source | Which component it touches |`.
7. **The five components.** One subsection each, in Dunford's order, with its verdict and the evidence.
8. **Proposed edits.** One block per edit: the page and section, ADD or REPLACE, the component, the evidence, then a `diff` fence with the current line after `-` and the proposed line after `+`.
9. **Method.** The window, the calls read and their organisations, the pages and learning files opened, what was searched and fetched, what was skipped, and what this review does not know.

## The tags file, stop 3

`tags.csv`, written in a scratch folder outside the repository and handed to `calls.py tally`. One row per quote placed against a claim.

| Column | What goes in it |
|---|---|
| `claim` | the claim's id on the claims sheet, `P1` for the positioning statement, `D2` for the second asset in front |
| `org` | the organisation that said it, the same spelling on every row |
| `call` | the path of the call summary or learning file the quote comes from |
| `tag` | `resonates`, `flat`, `confuses` or `contradicts` |
| `quote` | the buyer's words, verbatim |
