---
status: emergent
scope: company
description: "Refresh variant: the competitor pages stay current"
last-reviewed: 2026-11-22
tags: [skills, competitor]
related: []
---

# refresh, a known name is re-read and its page rewritten

Variant of [[.claude/skills/competitor-watch/SKILL.md]], opened at stop 0 when the variant is `refresh`, and the only variant file the run reads.

## What fired it

The page is past its monthly refresh, or one name moved: a launch, a round, a rebrand, a new price, an acquisition, a founder post that changes the words. A name the operator accepted from a `spot` is born through this same variant, with no previous snapshot to diff against.

## What the evidence must carry, stop 4

The nine sections of [[.claude/skills/competitor-watch/schemas/evidence-format.md]], each with a claim carrying its URL and fetch date or a declared gap. Section 8, what changed since the previous snapshot, is read against the last evidence file the page's `ground-default` names, or against the page itself where no evidence file exists.

## The page, stop 5

The page is `02-wiki/01-product-marketing/01-context/04-competitive/{slug}.md`, copied from [[02-wiki/01-product-marketing/01-context/04-competitive/_TEMPLATE/competitor.md]] on a first fill, its sections filled from the evidence:

| Page section | From the evidence |
|---|---|
| the bold line and `Last verified` | the type, what they sell and to whom, the run date |
| Company profile | identity and summary |
| Positioning | positioning and anchor, buyer |
| Key differentiators | key differentiators, in their words |
| Pricing | business model and pricing |
| Traction and proof | traction and proof |

- **The delta rule.** A section is rewritten only where the evidence changed. `Last verified` moves on every run, changed or not: a date that did not move is the one thing a reader cannot tell from a page nobody re-read.
- **The page says what is true now.** What changed lives in the evidence file and the [[log.md]] line, never as a sentence on the page about what it used to say.
- **The rules of a page** are those of [[02-wiki/01-product-marketing/01-context/04-competitive/README.md]]: their words in quotes, an empty field declared, nothing that is our argument.
- **The type line** is the only judgment: one of the types the README defines, with the reason on the same line, a fact the evidence carries. A type that changed is named in the run's report with what changed it.
- **Weight.** `ground-default` at `0.9`, `source:` the evidence file: what we observed on their surfaces is the object of the page. Traction opens its own marker at `0.75` where a number is only their own declaration, at `1.0` where a primary source carries it, and at `0.55` where an aggregator alone does, named.

## The battlecard, after the page

Open `02-wiki/03-sales-enablement/01-context/06-battlecards/{slug}.md` when it exists.

- **The public half** is proposed from the evidence: the price in `Pricing` with how sure we are, `In one line`, and the `Last reviewed` date. Shown in chat as a diff, written only after the operator's ok.
- **A move named in `What would change this card`** that the evidence shows happened: said first, in one line, because the card may now be wrong.
- **The deal half**, where they win, where you win, what they say about you, how you answer, landmines, do not say, comes from won and lost deals and is never written from public sources. A finding that contradicts it is flagged in chat for whoever owns the card.
- No card for the slug: say so. A card is born from deals, per [[02-wiki/03-sales-enablement/01-context/06-battlecards/README.md]], and this run does not open one.

## STOP records of this variant

- `STOP: nothing moved`: every section matches the previous snapshot. `Last verified` moves, the log line says so, and the page is otherwise untouched.
- `STOP: egress cap`: the cap was reached with sections unfilled. The evidence file names them, the page keeps the previous snapshot for those sections, and the run reports which.
- `STOP: not a competitor`: the name resolves to a repository, a library or a service firm. Routed, no page.
