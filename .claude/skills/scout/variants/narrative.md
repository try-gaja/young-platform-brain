---
status: emergent
scope: company
description: "scout narrative: each claim and the proof behind it"
last-reviewed: 2026-11-22
tags: [skills, contract]
related: []
---

# narrative, the claims and their proof

Variant of [[.claude/skills/scout/SKILL.md]], opened at stop 0.

**A claim with no proof is recorded as a claim with no proof.** The absence is the finding, and it is what the positioning work needs most.

## Suffix

`05-projects/complete-your-brain/01-research/{YYYY-MM-DD}-{company-slug}-narrative.md`

## Target pages, the checklist comes from these

- [[01-foundations/04-narrative/uvp.md]], [[01-foundations/04-narrative/positioning.md]]
- [[01-foundations/04-narrative/messaging.md]], [[01-foundations/03-offer/differentiators.md]], read against the three competitors of the competitors evidence file
- [[02-wiki/02-demand-generation/01-context/01-motion/entry-wedges.md]], from what the company gives away, point 5 below

## Surfaces, and the order

1. **Proof on the site**: case studies, results with numbers, testimonials with the name, role and company of who is quoted, named clients and logos, awards and certifications. **An award is read at the awarding body's own page**, and the evidence carries the body's wording: the category, the rank, who shared it.
2. **Proof outside the site**, with the search provider: reviews on the platforms where buyers of this category review vendors, articles that name a client, public client posts. **Each is `reported` unless the client wrote it.**
3. **The pages written per audience, industry or use case**, and what each promises. The messaging per seat is read from them.
4. **What it says makes people buy**: the events named in its FAQ, blog and posts, and the moments its case studies start from.
5. **What it gives away**: a quiz, an audit, a template, a webinar, a free tier, and the offers in its ads, the Meta Ad Library and the LinkedIn Ad Library in a real browser, two scraper calls kept for them; each with what the visitor gets and what is asked in return. **Meta**: the company's domain in quotes with `search_type=keyword_exact_phrase` first, which isolates its own ads when the name is a common word, then the company's name as a keyword, for the ads of others that name it, a client's own post among them. **LinkedIn**: the name plus one word of the sector, never `accountOwner` alone, which can return another company of the same name; the payer the ad names is recorded. When the scraper and Playwright both fail, the operator's Chrome; a library that refuses every route is recorded as refused. **The company page's LinkedIn posts** are read too, for a report, a guide or a download the site does not list.
6. **At most 15 scraper calls and 10 search calls**, plus at most 30 raw HTML fetches with `curl`, counted apart.

## What fires it

P5 of [[05-projects/complete-your-brain/02-tickets/01-public-sources.md]], after `audience` has said who the claims are aimed at.
