---
status: canonical
scope: company
description: "Contract of learning: field staging that decays and promotes"
last-reviewed: 2026-11-22
tags: [learning, contract]
related: []
marker: CANONICAL
---

# 06-learning, what the field teaches

Staging tier between raw experience and settled truth. An episode here is dated evidence that loses retrieval weight unless it gets promoted, [[.claude/rules/knowledge-format.md]] section 6. Every dated file here is an episode: the ranked view of a kind lives on its wiki page, never in this folder.

## Captured here, and what makes a candidate

**Field lessons are captured here directly**: objections, voice of customer, competition encountered, feature requests, buying triggers and win-loss reads are knowledge the whole company needs from the first call, so they are appended to the month file of their kind in this folder, whoever was in the room, and a win-loss read lands by its date and account. They have a subject, so they can be counted. Measurements of YOUR OWN output, post and campaign performance above all, have no counterpart to count.

The MEASUREMENT has no subject to count, but the READING of it does, and the subject is the OPERATOR: "posts carrying a meme outperform text posts" is a claim about how one person writes until a second operator reproduces it. So the numbers go to `10-data/kpis/content/`, the per-operator reading is born on that operator's desk, and only the cross-operator pattern arrives here. Campaign performance follows the same three-way split. Feature requests and recurring stuck points land in `product/feature-requests/`, dated with the client named.

**Conversion is read in the CRM and gets no folder here**: conversion by channel, by segment and by stage are rows the CRM already shows.

**One occurrence is an episode, and a SECOND subject makes it a candidate.** A second account raising the same objection, a second prospect using the same phrase, a second closed deal showing the same pattern: only then is the lesson counted onto the kind's wiki page. The episodes stay in their month file and decay.

The threshold is the foundation rule of [[.claude/rules/knowledge-format.md]] section 2 lowered one level: that rule promotes a truth when a second DEPARTMENT reuses it, this one makes a lesson a candidate when a second SUBJECT reproduces it.

**The subject is the ORGANISATION, and the desk that recorded it is never part of the count.** Two operators in the same meeting both writing down the same objection heard one person say it once, so it counts once. The same buyer repeating it on a later call is still one organisation, and so is a second person inside it: that source goes on the line and waits, never discarded. What makes a candidate is a SECOND organisation, because two companies share no budget cycle, no stack and no vocabulary, so a lesson appearing in both is a claim about the market instead of about one account. **The count is derived, never stored**: each line carries its `source:` pointers, each pointer resolves to the organisation behind it, and a line that names no subject can never be counted, so it can never become a candidate.

**The names stay here, the count goes to the wiki page.** A month file names the organisation and the person behind every row, which is what lets the next month's count recognise a second company. The wiki page carries the count and the lesson, and no company name.

## What lands here

    06-learning/
      voice-of-the-market/           README.md
        objections/                  YYYY-MM-objections.md
        voice-of-customer/           YYYY-MM-voice-of-customer.md
      competition/                   README.md
        competition-encountered/     YYYY-MM-competition-encountered.md
      triggers/                      README.md
        buying/                      YYYY-MM-buying-triggers.md
      win-loss/                      README.md
        win-reasons/                 YYYY-MM-DD-{account}.md
        loss-reasons/                YYYY-MM-DD-{account}.md
      product/                       README.md
        feature-requests/            YYYY-MM-feature-requests.md
      performance/                   README.md
        content/                     YYYY-MM-performance.md

| Kind | What it holds | Its wiki page |
|---|---|---|
| `voice-of-the-market/objections/` | the objections buyers raised, with the answer that worked where one did | [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]] |
| `voice-of-the-market/voice-of-customer/` | the language patterns that hold ACROSS personas and across desks, which calibrates the copy to the words buyers actually use | [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]] |
| `competition/competition-encountered/` | who a buyer named out loud as the other way to solve the problem, and on what axis they compared you. The alternatives that are no competitor are rows here while their kind has no folder, [[06-learning/competition/README.md]] | [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]] |
| `triggers/buying/` | what was happening inside the company when they took the call, and what changed between two calls with the same account. It overlaps by design with [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]], which reads the same event from OUTSIDE | [[02-wiki/02-demand-generation/01-context/02-signals/buying-triggers.md]] |
| `win-loss/win-reasons/`, `win-loss/loss-reasons/` | one read per closed deal, filed by its outcome | no page |
| `product/feature-requests/` | what a client asked the product to do, and where they got stuck, from client calls | no page |
| `performance/content/` | what holds about the content ACROSS operators. A reading of one person's posts stays in `12-workspace/03-learning/content-performance/`, and the numbers live in `10-data/kpis/content/` | no page |

The kinds of a group that get no folder yet are named in the group's README: [[06-learning/competition/README.md]], [[06-learning/triggers/README.md]] and [[06-learning/performance/README.md]].

Personal voice deltas never arrive: they distil on the desk into the voice file of each workstream, one per SURFACE, content against outreach. A correction to one operator's draft says nothing about how anybody else writes, and a post reaches a room that chose to be there while a cold email arrives uninvited.

## The lifecycle

1. **Every week, log.** The field lessons of each call of the week are appended to the month file of their kind, as the buyer said them, `status: emergent`. No gate here.
2. **Every month, check.** [[.claude/skills/distil/SKILL.md]], variant `learning`, resolves every row not yet counted to its organisation, groups the rows that say the same thing, ranks the lessons by distinct organisations, and compares them with the kind's wiki page. What the operator confirms is written to that page; the second-organisation rule ORDERS the candidates and the judgment sits with the person. A kind with no page stops the check on it, by name.
3. **Every quarter, promote.** The operator decides which lessons on a wiki page move into `01-foundations/`. Promotion updates ONE atom, and every page that links it inherits.
4. **Decay**: what never recurs loses retrieval weight and stays as history. It is not deleted, it just stops steering.

## What a write in here owes

1. **Arrival from the calls through one writer.** [[.claude/skills/call-mining/SKILL.md]] writes every kind a call feeds, once a week on the calls it has not read yet, as stop 1 of [[.claude/sops/learning-chain.md]], and once on a back catalogue, each row with its pointer back to the call. [[.claude/skills/process-call/SKILL.md]] writes the summary of one call and no row here. A win-loss read arrives from [[.claude/skills/win-loss/SKILL.md]], one per closed deal.
2. **The kind folder and the date in the name**, [[.claude/rules/knowledge-format.md]] section 7.
3. **Meaning here, numbers in `10-data/kpis/`.** A measurement never lands in this folder, only what it means.
4. **Promotion by the operator's confirmation**, at the monthly check for a wiki page and at the quarterly pass for a foundation, never by a write the operator did not see.

## Rules

- Nothing here is authoritative on its own. A skill that needs a truth opens the foundation, not the episode.
- Promotion is a human gate.
