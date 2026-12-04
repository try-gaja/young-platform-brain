---
status: emergent
scope: company
description: "scout competitors: the field and the alternatives"
last-reviewed: 2026-11-26
tags: [skills, contract]
related: []
---

# competitors, the field and the alternatives

Variant of [[.claude/skills/scout/SKILL.md]], opened at stop 0.

## Suffix

`05-projects/complete-your-brain/01-research/{YYYY-MM-DD}-{company-slug}-competitors.md`

## Target pages, the checklist comes from these

- [[02-wiki/01-product-marketing/01-context/04-competitive/_TEMPLATE/competitor.md]]
- [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]]

**The section on where a competitor WINS is researched with the same effort as the rest**, which the honesty rule of [[02-wiki/01-product-marketing/01-context/04-competitive/README.md]] requires. A competitor page that only lists weaknesses is a page nobody believes twice.

## Surfaces, and the order

1. **The company's own comparison pages first.** Open the site's comparison section, a `/compare` or `/vs` page, an alternatives page or a "{Company} vs X" post, found in the navigation, the footer, the sitemap or a search on the domain for "vs": the names there are the competitors the company already sells against, chosen by the company itself, and they are the primary source of the candidates. **Then the rivals' pages about the company**: a search off the company's domain for "{Company} vs" and "alternativa a {Company}" returns the pages competitors publish against it, and what they say is kept as theirs. Then **find the field.** With the search provider, describe the ideal page rather than keywords: "a company that sells {what} to {whom}". Add the named candidates.
2. **Search FOUR clusters, not one.** A search that only describes the ideal page returns the nearest neighbours, and a set made only of nearest neighbours is a set of companies the buyer has never heard of. The four:
   - **The nearest neighbours**, from the description above.
   - **The names of the market**, whoever this buyer would name without being prompted. They are often a worse fit and a better answer, because they set the price and the vocabulary everybody else answers to.
   - **The other KIND.** A services company competes with the software that does its job, and a software company competes with the agency that does its job. That cluster never shares vocabulary with the first one, so a keyword search will never surface it.
   - **Whatever the operator names**, when the request or the `Competitors` field of the company section holds names. Those are researched whether or not they fit the description, because a competitor the operator meets in deals is a competitor.
3. **Propose the three closest** by overlap with what the company sells and to whom, at least one from a cluster other than the nearest neighbours where one qualifies; **where the company's comparison pages name three or more competitors, the three are chosen among them**, and the other names of those pages go to the alternatives with the reason. Then **ask the operator before reading them**: the first subagent run ends here and returns the candidates, and the main conversation asks with AskUserQuestion, "I found these three competitors: A, B and C, each with one line on why. Are they right, or should I look for others?" The three confirmed go into `Competitors` of the company section of [[05-projects/complete-your-brain/map.md]] and are the three researched; no more are searched. Record EVERY candidate in the Candidates table, kept or left out, with the reason and WHICH CLUSTER it came from: a parked domain, a different buyer, a different offer. **Where `Competitors` already holds three names the operator confirmed before the run**, the run does not stop: it fills the Candidates table from the four clusters and reads the three, in one subagent.
4. **For each confirmed competitor**: its own site, its pricing page and FAQ, the clients it names, its "for X teams" pages, then what third parties report: directories, review sites, articles. The clients, the "for X" pages and the pricing tiers are written in their own section, because `brain-fill` deduces the company's ICP, exclusion rules and buying committee from them, [[.claude/skills/brain-fill/prompts/audience.md]]. **A price found only on a third party is `reported`, never `observed`.**
5. **The alternatives**: what the buyer does instead of buying anyone, from job ads, salary benchmarks, freelance marketplaces, tools, and what the company itself says about doing nothing.
6. **At most 15 scraper calls and 10 search calls**, plus at most 30 raw HTML fetches with `curl`, counted apart.

## What fires it

P3 of [[05-projects/complete-your-brain/02-tickets/01-public-sources.md]], after `company` has said what this company sells and to whom, and before `audience`, which reads the competitors' customers. Alone, when a competitor page is older than the market.
