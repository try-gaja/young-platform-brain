---
status: emergent
scope: company
description: "Completing this brain, from the public web to your answers"
last-reviewed: 2026-11-22
tags: [project, onboarding]
related: []
---

# Complete your brain, the map

The project that fills this brain. It ships with the brain, so every link to it resolves before the work starts. [[QUICKSTART.md]] ends by opening it at its first ticket that is not done.

- **What it produces**: the pages of `01-foundations/` and `02-wiki/` filled from the company's own sources, the entities of the people and companies it deals with, the research in `01-research/`, the reports in `03-artifacts/`, and in ticket 6 the questions only the team can answer
- **Why now**: every skill of the brain reads these pages before it runs
- **Done when**: tickets 1 to 5 are closed or skipped with their reason, and ticket 6 holds no open question
- **Owner**: <the operator who runs the onboarding>
- **Not this project**: the work on the brain once it is filled, which grows by being used

Which ticket, skill and source fill each page: [[.claude/skills/brain-fill/schemas/page-sources.md]]. The order of the skills inside each ticket: [[.claude/sops/onboarding-chain.md]].

## The company

Written by ticket 1. Where `Founders` is empty, the `company` variant of [[.claude/skills/scout/SKILL.md]] finds them and writes them here.

| Field | Value |
|---|---|
| Name | Young Platform |
| Website | https://youngplatform.com/ |
| LinkedIn | https://www.linkedin.com/company/youngplatformcme |
| Founders | Andrea Ferrero, Co-CEO and co-founder (https://www.linkedin.com/in/youngplatform-andreferre/); Alexandru Stefan Gheban, Co-CEO, CFO and co-founder (https://www.linkedin.com/in/ste-youngplatform/); Samuele Raimondo, CTO and co-founder (https://www.linkedin.com/in/samueleraimondo98/); Andrea Carollo, Head of Backend and co-founder (https://www.linkedin.com/in/andrea-carollo-5356b2151/); Daniele Rinaldi, Head of Trading and co-founder (https://www.linkedin.com/in/daniele-rinaldi-442649154/); Marco Ciarmoli, Head of Security and Infrastructure and co-founder (https://www.linkedin.com/in/marco-ciarmoli/) |
| Competitors | Bitpanda Business, CheckSig, Conio; Coinbase, Kraken, Binance, Hercle, the company's own bank, a deposit account or government bonds, and doing nothing are alternatives |

## Standing rules

1. **Read first**: this map, [[05-projects/complete-your-brain/latest.md]], the brief of the ticket in `02-tickets/` and the Feedback line of the ticket it is blocked by.
2. **Every confirmation goes through AskUserQuestion**, the written section in its preview, as [[.claude/skills/brain-fill/prompts/strategist.md]] says. A page starts only after the one it reads is confirmed.
3. **What a ticket cannot find becomes a question in ticket 6**, one fact per question with the value already written in it, never a blank page and never a guess left unmarked.
4. **A ticket closes with its feedback**: its Status cell, a **Feedback** line in its section and one line in [[05-projects/complete-your-brain/history.md]].

## Tickets

Status: ✅ done, ⏳ running, 🟢 ready to open, 🔒 blocked, 🗓 moved to a later date.

| # | Ticket | What it does | Output | Status | Blocked by |
|---|---|---|---|---|---|
| 1 | `public-sources` | the pages the public web fills, read from the site, LinkedIn, the press and three competitors | 42 pages, the research in `01-research/`, the step 1 report | ✅ | none |
| 2 | `your-documents` | the documents the team works from, asked for by name and turned into pages | 11 pages | 🔒 | 1 |
| 3 | `your-crm` | the CRM, read through a read-only key | the data model, the three records, awareness stages, the ICP tested on the closed deals, the entities of the deals | 🔒 | 1 |
| 4 | `your-calls` | the recorded calls, mined for what buyers said | 6 pages, the learning folders, new email and DM frameworks | 🔒 | 2, 3 |
| 5 | `your-contacts-and-outreach` | the team's mailbox and its LinkedIn data archive | the entities of the people and companies that pass the ICP, our best emails and DMs | 🔒 | 1 |
| 6 | `your-answers` | the questions every other ticket left open, page by page | the answers written into their pages | 🟢 | none |

## The tickets

### 1 `public-sources`

[[05-projects/complete-your-brain/02-tickets/01-public-sources.md]]. In a brain we hand over it is ✅, and its log is the step 1 report in `03-artifacts/` and its line in the history.

**Feedback.** 2026-11-27: 75 pages in the brain, 24 still to write, 1 of 5 prospecting stops can run; the 24 are waiting for the documents, the CRM, the calls and the contacts. 18 questions get different answers from Young Platform's own surfaces, the business client count, the self-description and the staking yield above all, each with the version the brain took in [[05-projects/complete-your-brain/03-artifacts/2026-11-27-step-1-report.md]].

### 2 `your-documents`

[[05-projects/complete-your-brain/02-tickets/02-your-documents.md]].

### 3 `your-crm`

[[05-projects/complete-your-brain/02-tickets/03-your-crm.md]].

### 4 `your-calls`

[[05-projects/complete-your-brain/02-tickets/04-your-calls.md]]. The calls are read against the stages of the CRM and the documents, so an objection is recorded at the stage it was heard in.

### 5 `your-contacts-and-outreach`

[[05-projects/complete-your-brain/02-tickets/05-your-contacts-and-outreach.md]].

### 6 `your-answers`

[[05-projects/complete-your-brain/02-tickets/06-your-answers.md]]. Open from the first day: every run adds its questions, and the operator answers them when they want to finish the brain.
