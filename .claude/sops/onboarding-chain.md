---
status: emergent
scope: company
description: "The chain from a website to a brain that sells"
last-reviewed: 2026-11-22
tags: [sops, setup]
related: []
---

# onboarding-chain, from a website to a brain the skills can run on

> The conductor, not the orchestra. This file orders the SKILLS and carries zero logic. What each stop looks for lives in the pages it fills, how it reads a source lives in its skill, how a page is written lives in `brain-fill` and its prompts. The tickets of [[05-projects/complete-your-brain/map.md]] run these stops, each ticket its own.

## 1. Entry contract

**A company with a public website**, named with its website, and its LinkedIn company page when it has one, in the `## The company` section of [[05-projects/complete-your-brain/map.md]], which ticket 1 fills. A client, a prospect a demo brain is built for, and a reader of the open template all enter the same way. A company with no public website starts at stop 7, from its own documents.

## 2. The stops

| # | Ticket | Skill | Produces, and where it lands | Skip condition |
|---|---|---|---|---|
| 1 | `public-sources` | `scout/company` | the identity and offer evidence in `05-projects/complete-your-brain/01-research/`, written into its pages by `brain-fill` and confirmed; one record per person of the leadership team in `03-entities/people/team/`, by `sync/entity` | every page it fills is already confirmed |
| 2 | `public-sources` | `scout/competitors` | three competitors proposed, confirmed by the operator, then read; their pages and the alternatives | every page it fills is already confirmed |
| 3 | `public-sources` | `scout/audience` | the audience evidence, the competitors' customers included; the ICP, segments, exclusion rules, buying committee, role pages, personas and account scoring | every page it fills is already confirmed |
| 4 | `public-sources` | `scout/narrative` | the claims, proof and giveaways; differentiators, positioning, messaging, UVP, then the pages built on them and the demand generation pages | every page it fills is already confirmed |
| 5 | `public-sources` | `scout/voice` | the voice evidence; brand guidelines, taglines, pillars, subtopics, funnel | every page it fills is already confirmed |
| 6 | `public-sources` | `brain-fill` | the step 1 report in `05-projects/complete-your-brain/03-artifacts/`, with `latest.md` and one `history.md` line | never: it closes ticket 1 |
| 7 | `your-documents` | `ingest`, then `brain-fill` | each document the ticket asked for by name, landed as a dated source and written into its page | no document was handed over |
| 8 | `your-crm` | `audit/crm`, `audit/data-model`, `win-loss/cohort`, `sync/entity` | the CRM analysis, the data model and the three records, the verdicts on the audience pages, the entity pages of the deals | no key and no export |
| 9 | `your-calls` | `call-mining`, on the back catalogue | the answers to its questions, one dated file per kind under `06-learning/`, and the evidence file for `brain-fill` | no notetaker is connected and no transcript was exported into `09-sources/raw/` |
| 10 | `your-calls` | `distil/learning`, then `brain-fill` | the wiki pages of the kinds from what recurred, then the strategist pages from the evidence file | stop 9 was skipped |
| 11 | `your-contacts-and-outreach` | `list-build`, `icp-qualifier`, `sync/entity`, `audit/sends`, then `brain-fill` for the step report | the entities that pass the ICP, our best emails and DMs | neither the mailbox nor the LinkedIn archive is available |
| 12 | `your-answers` | `brain-fill`, with `plan.py` | each answer written into its page, the operator as its source | the operator answers when they choose |

**Stop 8 is the only stop that TESTS rather than collects.** Every other stop adds what the brain did not have. `win-loss/cohort` reads the deals that already closed and gives a verdict on what ticket 1 wrote from the public web, which is the first evidence a new brain gets that is an outcome rather than a claim. It writes no page and edits nothing it tested.

**What no stop can answer goes to stop 12 the moment it is found**, as a question under its page in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]].

## 3. brain-fill and the operator, between every two stops

A research stop hands over a PATH, the evidence file, and never a payload. `brain-fill` writes the pages that file names, as the strategist of [[.claude/skills/brain-fill/prompts/strategist.md]], and asks the operator to confirm them through AskUserQuestion. **The next stop starts only on the operator's yes**, after `brain-fill` has written the corrections, because the next skill reads the confirmed pages from disk: the competitors read the offer, the audience reads the competitors, the narrative reads the first three, the voice reads the claim.

**What a research stop returns belongs to the CHAT, and the operator sees the pages.** Its trace, its URL list, its call budget and its inventory of what it did not find are working material for the fill, and never what the operator is shown.

**An absence is a finding only where the page asked for a FACT that would exist if it were true.** No named customer, no case study, no logo: those are written as facts. No published style guide is not one, because the page that wanted it asks for the voice, and the voice is derivable from every sentence the company has published.

## 4. Stop rules

The three rules are stated once in [[.claude/rules/sop-format.md]] section 4 and are not restated. What is specific to this chain:

- **The order is the dependency.** A stop run early does not fail: its skill proceeds, declares `[UNAVAILABLE]` for the pages it could not read, and lands thinner evidence.
- **The documents and the CRM come before the calls.** They say how the company sells and which stages its deals move through, and the calls are read against those pages, so an objection is recorded at the stage it was heard in.
- **The learning folder is written before the pages.** Stops 9 and 10 land the evidence and count what recurred, and only then is a page written. A page written straight off one call states as true what one person said once.
- **Persist immediately**: one evidence file per stop and the pages at each confirmation. An interrupted run resumes at the first stop whose pages still carry `What this page is for`.
- **Stop 3 can run TWICE, and only on the operator's request**: the deeper pass of ticket 1, on [[.claude/skills/scout/prompts/deep-dive-brief.md]], into a second evidence file, after which `brain-fill` rewrites the pages from both; where the operator named the personas and segments before the run, it runs beside the first pages and the pages it reads are written once.
- **A STOP record ends the stop, never the chain.** The cause is fixed and the same stop runs again.

## 5. Exits

| Exit | What happens | Where the operator goes |
|---|---|---|
| **A ticket closed** | its last stop ran and its Feedback line is written | the next ticket of the map that is not blocked |
| **A ticket skipped** | its source is missing, the reason written in the map | its pages become questions in ticket 6 |
| **Stopped** | a skill emitted a STOP record | the cause is fixed and the same stop runs again |
| **Paused** | the operator left between two stops | the next session resumes at the first unconfirmed stop |

## 6. Audit trail

Every run leaves, in [[05-projects/complete-your-brain/history.md]], one line per stop fired or skipped with its skip condition, and one `[decision]` line per correction the operator made.

## References

- The contract this file obeys: [[.claude/rules/sop-format.md]]
- The project whose tickets run these stops: [[05-projects/complete-your-brain/map.md]]
- Which ticket, skill and source fill each page: [[.claude/skills/brain-fill/schemas/page-sources.md]]
- The questions stop 9 asks: [[.claude/skills/call-mining/schemas/questions.md]]
- The evidence file shape: [[09-sources/CLAUDE.md]]
