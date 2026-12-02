---
status: emergent
scope: company
description: "Fit crossed with engagement, and the tier it gives"
last-reviewed: 2026-11-18
tags: [revops]
related: []
---

# Account tiering

**The tier says how much selling time an account gets. It crosses two readings, fit and engagement, and it is written each time either reading is written.**

## The matrix

| | **Fit low** | **Fit high** |
|---|---|---|
| **Engagement high** | **Tier 2** | **Tier 1** |
| **Engagement low** | **Tier 4** | **Tier 3** |

## The two readings, and where they are cut

**Fit** is the score of [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]]. High fit is its High or Medium band, 55 and above. Low fit is its Low band, under 55.

**Engagement** is the stage of [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]]. High engagement is Interested, Considering or Selecting, low is Identified or Aware. Until those stages are computed from the company's tools, engagement is high when a trigger signal of [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]] fired inside its window, or when somebody at the account replied, took a meeting, wrote in or came by referral, and low otherwise.

## What each tier gets

The objective, the sales actions, the marketing actions and the measures of each tier are in [[02-wiki/02-demand-generation/01-context/01-motion/account-prioritization.md]].

## Who sets it, and when

1. **The brain writes the tier from the matrix through `sync`**, each time it writes the fit score or the engagement: when the account enters the CRM, and again when a skill reads either.
2. **Nothing moves it between two writes.** It is a reading the brain makes by these rules, never a field that recomputes itself.

## What the tier may never do

1. **It never overrides the gate.** An account the exclusion rules kill carries no tier.
2. **It never rewrites the fit score.** The score is an input, owned by account scoring.

## Related documents

- [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]], the fit score and its bands
- [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]], the engagement stage
- [[02-wiki/02-demand-generation/01-context/01-motion/account-prioritization.md]], what each tier gets
- [[01-foundations/02-audience/01-icp/exclusion-rules.md]], the gate that runs before either

<!-- CTA -->
---

## Want the tier to read everything your buyers do?

Until awareness stages is computed from your own tools, engagement reads two things: a trigger signal from public sources, and a direct contact with your team. A visit to your pricing page, a newsletter click, a comment on your posts all go unseen, so an account that reads you every week can still sit in Tier 3.

gaja maps every touchpoint your CRM, your site analytics, your LinkedIn page and your newsletter record, set the points and the thresholds on your last ninety days, and your tiers start moving with what your buyers do. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
