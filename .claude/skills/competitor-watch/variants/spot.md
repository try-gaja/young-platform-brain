---
status: emergent
scope: company
description: "Spot variant: who entered the market unseen"
last-reviewed: 2026-11-22
tags: [skills, competitor]
related: []
---

# spot, the market is searched for names we do not hold

Variant of [[.claude/skills/competitor-watch/SKILL.md]], opened at stop 0 when the variant is `spot`, and the only variant file the run reads.

## What fired it

The question is who is NEW, never what a known name did. A buyer named a company nobody here recognises, a launch used the company's own words, or the cadence of the desk rhythm came round.

## Search the words, not the companies

`refresh` starts from a name and reads its surfaces. `spot` starts from the vocabulary of the category and reads who is using it: the words the company's positioning claims, the words the competitors claim, and the words funders use to describe what they want built. The families and the surfaces are in [[.claude/skills/competitor-watch/prompts/spot-brief.md]], one agent per family.

**Freshness is a gate.** The window opens at the date of the last spot file in `09-sources/research/`, or 180 days back on a first run, and nothing older than the window is a candidate: it was seen, or it did not exist for the buyer either.

**The universe is what the brain already holds.** A name is not a candidate when it has a page in `02-wiki/01-product-marketing/01-context/04-competitive/`, sits in [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]], or was decided in an earlier spot file. Each agent is handed that list before it writes a line. A name buyers named in `06-learning/competition/competition-encountered/` that has no page is a candidate first, whatever the search returns.

## What the run must carry, stop 4

One candidates table, one row per name:

| Column | What goes in it |
|---|---|
| name and domain | as the company writes them |
| what it says it is | verbatim, in quotes, with the date |
| who it says it sells to | verbatim, or `never stated` |
| why it surfaced | the word, the list or the buyer that returned it |
| stage | round, launch date, team size, each with its URL |
| type guess | one of the types of [[02-wiki/01-product-marketing/01-context/04-competitive/README.md]], marked `[HYPOTHESIS]`, because the operator decides |

Under the table, the names that surfaced and were dropped, with the reason: already held, not a company, outside the window, a service firm.

## The home, stop 5

**The candidates file is the home**, `09-sources/research/{YYYY-MM-DD}-competitor-spot.md`, and this variant writes nothing else. No page is opened and no shortlist moves: the run ends with the table in chat and a STOP that asks for the verdicts. A name the operator accepts is born through `refresh`, which writes its page.

## STOP records of this variant

- `STOP: no new entrant`: nothing absent from the universe inside the window. The file is still written, with the families and the surfaces opened, so the next run knows what was covered.
- `STOP: candidates for the operator`: the ordinary end, the table on file and in chat, nothing decided.
