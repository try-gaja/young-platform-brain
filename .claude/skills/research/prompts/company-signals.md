---
status: emergent
scope: company
description: "What to observe at company level and how to read it"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# Company signals, what to look at and what it carries

The company half of the personalisation ladder, read at stop 2 of `research` before the router. The person half lives in `enrich-persona`. Which signals point at this company's problem is company knowledge and lives in [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]]; this file is how any of them is read.

## The one rule that governs everything below

**It is context, never the hook.**

"I saw you raised a Series B" is this material used as an opener, and it is the commonest failure in outbound: the same query is available to every competitor, and it tells the reader we researched rather than that we understood. Open on the problem the observation implies, and let the observation stay underneath.

This is the most scalable material there is and the lowest value for personal relevance. Its job is to make the diagnosis specific, and the diagnosis is what earns the call.

## 1. The job description, read closely

The highest-yield public source, and the one nobody reads properly. A job description is written to attract a candidate, so it describes the real working conditions: what the person will use, what they will do, and what is broken enough to hire for. It leaks what a website never shows.

The Enrichment provider returns the open postings and their titles on the same call as the firmographics. The titles are free. **The bodies are where the value is**, one Scraper call on the careers page away.

### What the titles carry

| Title pattern | What it carries |
|---|---|
| the first hire in the function the product serves | the inflection from nobody owning the problem to somebody owning it, live right now |
| an operations or systems role beside that function | they decided the plumbing matters: somebody owns it, there is budget, and there is a person who can carry the deal |
| a role reposted for months | they cannot fill it. The plan is blocked, not running |
| hiring far ahead of, or far behind, the customers they show | the organisation and its customer base are out of step, which is a diagnosis on its own |

### What the body carries, and this is the part to read

- **The stack, named.** The tools the person will work in. This is the ADOPTED stack, a different fact from the technology detected on the website, which says what runs the marketing site. When the two disagree, the job description wins.
- **The manual work, described by them.** A duty written as "keep updated", "reconcile", "maintain", "log". When that duty is the work the product takes over, it is the strongest entry angle a public source gives: not our claim about their pain, their own posting describing it as a duty.
- **What the role is accountable for.** A posting that asks a new hire to "build the process" says nobody wrote one. A posting that asks them to "follow the process" says one exists. Two sentences apart, opposite diagnoses.
- **Who they report to.** The ladder, stated. It is committee shape for free.

## 2. The other observable families

Each row carries what it is for, because a list of things to look at with no reading attached produces research nobody uses. The full set, family by family, is [[02-wiki/02-demand-generation/01-context/02-signals/signal-library.md]].

| Family | Observable | What it carries |
|---|---|---|
| **Funding and ownership** | rounds, amounts, dates, investors, mergers and acquisitions | the window and the pressure. An investor in common is a warm path, not a fit argument |
| **Headcount** | growth or decline, by function | where they are betting, and which function grows faster than the one that serves it |
| **Positioning** | how they describe themselves this quarter against last | a repositioning means the motion is being rebuilt, which is when tools get chosen |
| **Pricing page** | does it exist, is it self-serve, is there a "contact us" tier | the motion, stated |
| **Customers and case studies** | logos, which segment they actually serve, how recent | who they really sell to, which is often not who they say |
| **Product cadence** | releases, changelog, integrations page | shipping speed, and the integrations page names the stack they assume their customers run |
| **Their own content** | blog, posts, podcasts, webinars, the founder speaking | which problem they are publicly thinking about |
| **Events** | exhibiting, sponsoring, speaking, attending | budget committed to a channel, and a window with two sides: the weeks before, when they prepare and buy, and the weeks after, when what they collected either converts or sits in a spreadsheet |
| **Reviews** | public review sites, and what the complaints are about | what their customers struggle with, in their customers' words |
| **Competitor activity** | who moved, who raised, who they are losing to | the pressure they are under and will not state |
| **Location and expansion** | a new market, a first hire in a new country | a motion that worked at home is about to be tested somewhere else |

## 3. How to read it

1. **Attach a pattern to every observation**, one of the four of the Signal patterns section of [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]]: Change, Gap, Behavior, Trajectory, each with the hypothesis it carries. An observation with no pattern is a fact, not a signal.
2. **Nothing enters alone**, the Signal combinations section of the same page: a single public trigger is a commodity every competitor sees. What carries weight is a combination living in different systems that no single tool surfaces together. A round, plus a first hire in the function, plus a posting that describes the manual duty, is three systems and one diagnosis. A round alone is a press release.
3. **The diagnosis stays a hypothesis.** What was observed is fact. What it means is our inference: it carries `[HYPOTHESIS]` and `trust: candidate`, [[.claude/rules/knowledge-format.md]] section 4, and becomes trusted only through a human gate.
4. **Absence is never an argument.** A stack that could not be detected is unknown and becomes a question for the call. It is never written as a negative and never produces a verdict.

## 4. The handoff

The POV carries these observations with their pattern, their source, their date and the tool that found them. `enrich-persona` opens from the highest person-level anchor it finds and lets this material inform the diagnosis underneath. A touch that opens on company-level material has skipped that work.
