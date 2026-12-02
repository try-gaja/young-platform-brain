---
status: emergent
scope: company
description: "Messaging variant: what the competitors say, across them"
last-reviewed: 2026-11-22
tags: [skills, competitor, messaging]
related: []
---

# messaging, what the competitors say, read across the pages

Variant of [[.claude/skills/competitor-watch/SKILL.md]], opened at stop 0 when the variant is `messaging`, and the only variant file the run reads.

## What fired it

A messaging or positioning session is about to open, and its input is what the competitors say today: which words each one owns, what their blogs and founders return to, which pages they build for search, who has a manifesto and what it claims, and what nobody says.

## Read across, not down

`refresh` reads one name down its sections. `messaging` reads one section across every competitor with a page, the messaging and taglines section of each evidence file, plus the positioning and buyer sections beside it. **It dispatches a research agent only for a name whose evidence is older than 30 days or thin on messaging**, with the brief of `refresh` and the messaging fields named as the reason for the fetch.

## What the report must carry, stop 4

The report in the shape of [[.claude/skills/competitor-watch/schemas/messaging-report.md]]. Four checks before it is written:

1. **Every quoted line is verbatim and dated**, with the URL it was read on. A paraphrase in quotes is a fabrication.
2. **A word is attributed to every company that uses it**, never only to the one that uses it loudest.
3. **What is vacant is an observation, never an opportunity.** The report says which claims nobody makes; whether the company should make them is the messaging session's decision.
4. **A claim about a competitor that will travel into the company's messaging is tested against their founder reading it**: concede first what they actually do, then state the narrower claim that survives.

## The home, stop 5

1. **The report**, `09-sources/research/{YYYY-MM-DD}-competitor-messaging.md`, dated because reports accumulate and a later one never edits an earlier one.
2. **The mirror, only when the Document store is connected** in [[.claude/tools/connections.md]]. `scripts/mkdoc.sh` turns the report into HTML without its frontmatter and prints the body's SHA-256; the Document store's connector uploads the HTML; the report's frontmatter gains `mirrors:` with the surface, the URL, the sync date and that hash, which the `mirror-fresh` check reads. Not connected: the report stays in the repository and the operator gets its path.
3. **No page is written by this variant.** A fresh evidence file it caused is handed to `refresh`, which owns the page.

## STOP records of this variant

- `STOP: evidence too old`: more than half the competitors fall outside the window and the cap does not allow refetching them. The report is not written on stale words; the run names which pages need `refresh` first.
- `STOP: mirror refused`: the upload failed. The report stays in the repository without `mirrors:`, and the operator gets the path.
