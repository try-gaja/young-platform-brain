---
status: emergent
scope: company
description: "Which ticket, skill and source fill each page"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# Page sources

One row per page of the template: the ticket of the onboarding project, [[05-projects/complete-your-brain/map.md]], that owns the page's answer, the skills that write it and the sources they read. [[.claude/skills/brain-fill/scripts/step-report.py]] reads the Ticket column to group the pages still missing by where they will come from, and [[.claude/skills/brain-fill/scripts/plan.py]] reads it through that script.

## The tickets

| Ticket | Who fills the page | In a brain we hand over |
|---|---|---|
| `public-sources` | `scout` reads the site, LinkedIn, the press and three competitors the operator confirms; `brain-fill` writes each page as a go-to-market strategist and the operator confirms it | written by us |
| `your-documents` | the ticket asks for each document by name, the team uploads it, `ingest` turns it into the page | a skeleton the team fills from its documents |
| `your-calls` | `call-mining` reads the recorded calls into the learning kinds, `distil/learning` raises them to the kinds' wiki pages, and `brain-fill` writes the other pages from the evidence file `call-mining` hands it | a skeleton the team fills from its calls |
| `your-crm` | `audit`, variant `crm`, reads the CRM through a read-only key, and variant `data-model` reads its schema into the data model, the three records and the awareness stages | a skeleton the team fills from its CRM |
| `your-contacts-and-outreach` | the team's mailbox and its LinkedIn data archive: the people it deals with and the messages it sent | a skeleton the team fills from its sends |
| `craft` | nobody: ours, shipped finished, the same at every company | finished |

`your-answers`, the last ticket of the project, owns no page: it collects, page by page, what the other tickets did not find, as questions the operator answers. A document the team does not have, the battlecards and the buyer journey most often, becomes questions there.

## Three rules

**`craft` is ours and arrives finished.** No top block and no guidance, its CTA kept. A company that edits it forks the method rather than filling a page, so `brain-fill` leaves it as it is, and it is never counted as missing.

**The column names who OWNS the answer, never everyone who touches it.** A later ticket that adds to a page already written changes nothing here: signal taxonomy is written in `public-sources`, the calls add the triggers buyers stated, and the row stays `public-sources`.

**A later owner does not mean an empty page until then.** Where earlier evidence already answers a page a later ticket owns, `brain-fill` writes it now as `[HYPOTHESIS]` and the owning ticket confirms it. A page carrying a `<!-- CTA -->` block is the exception: it waits for its own ticket.

## Foundations

### Identity

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[01-foundations/01-identity/identity.md]] | `public-sources` | `scout/company`, `brain-fill` | site, LinkedIn company page, founders' posts, press |
| [[01-foundations/01-identity/problem.md]] | `public-sources` | `scout/company`, `brain-fill` | site, LinkedIn company page, founders' posts, press |
| [[01-foundations/01-identity/category.md]] | `public-sources` | `scout/company`, `brain-fill` | site, LinkedIn company page, founders' posts, press |
| [[01-foundations/01-identity/leadership-team.md]] | `public-sources` | `scout/company`, `brain-fill`, `sync/entity` for the record of each person | About page, founders' LinkedIn profiles |
| [[01-foundations/01-identity/mission-and-vision.md]] | `public-sources` | `scout/company`, `brain-fill` | site, LinkedIn company page, founders' posts, press, founders' interviews; what none of them states goes to `your-answers` |

### Audience

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[01-foundations/02-audience/01-icp/icp.md]] | `public-sources` | `scout/competitors`, `scout/audience`, `brain-fill`; then `win-loss/cohort` in `your-crm` | customers first, then job ads on LinkedIn, the FAQ last, the three competitors' sites; then the closed deals |
| [[01-foundations/02-audience/01-icp/exclusion-rules.md]] | `public-sources` | `scout/competitors`, `scout/audience`, `brain-fill`; then `win-loss/cohort` in `your-crm` | customers first, then job ads on LinkedIn, the FAQ last, the three competitors' sites; then the closed deals |
| [[01-foundations/02-audience/02-segments/_TEMPLATE/segment.md]] | `public-sources` | `scout/audience`, `brain-fill`; then `win-loss/cohort` in `your-crm` | customers and case studies, the three competitors' sites; then the closed deals |
| [[01-foundations/02-audience/03-archetypes/buying-committee.md]] | `public-sources` | `scout/audience`, `brain-fill`; then `win-loss/cohort` in `your-crm` | testimonials with the role of who speaks, job ads, the three competitors' sites; then the closed deals |
| [[01-foundations/02-audience/03-archetypes/champion.md]] | `public-sources` | `scout/audience`, `brain-fill` | testimonials with the role of who speaks, founders' posts about their buyers, the three competitors' sites |
| [[01-foundations/02-audience/03-archetypes/decision-maker.md]] | `public-sources` | `scout/audience`, `brain-fill` | testimonials with the role of who speaks, founders' posts about their buyers, the three competitors' sites |
| [[01-foundations/02-audience/03-archetypes/end-user.md]] | `public-sources` | `scout/audience`, `brain-fill` | testimonials with the role of who speaks, founders' posts about their buyers, the three competitors' sites |

### Offer

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[01-foundations/03-offer/offerings.md]] | `public-sources` | `scout/company`, `brain-fill` | site |
| [[01-foundations/03-offer/packaging.md]] | `public-sources` | `scout/company`, `brain-fill` | pricing and plans page |
| [[01-foundations/03-offer/differentiators.md]] | `public-sources` | `scout/narrative`, `brain-fill` | the three competitors' sites, site, LinkedIn, press |

### Narrative

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[01-foundations/04-narrative/positioning.md]] | `public-sources` | `scout/narrative`, `brain-fill` | case studies, results with numbers, reviews, pages per industry or use case, the three competitors' sites |
| [[01-foundations/04-narrative/messaging.md]] | `public-sources` | `scout/narrative`, `brain-fill` | case studies, results with numbers, reviews, pages per industry or use case, the three competitors' sites |
| [[01-foundations/04-narrative/uvp.md]] | `public-sources` | `scout/narrative`, `brain-fill` | site, the proof `scout/narrative` collects |

## Product marketing

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[02-wiki/01-product-marketing/01-context/01-messaging/messaging-matrix.md]] | `public-sources` | `brain-fill` | offerings, segments, buying committee, personas |
| [[02-wiki/01-product-marketing/01-context/01-messaging/use-cases.md]] | `public-sources` | `brain-fill` | the rows of the messaging matrix |
| [[02-wiki/01-product-marketing/01-context/01-messaging/user-stories.md]] | `public-sources` | `brain-fill` | use cases |
| [[02-wiki/01-product-marketing/01-context/01-messaging/elevator-pitches.md]] | `public-sources` | `brain-fill` | positioning, messaging, differentiators |
| [[02-wiki/01-product-marketing/01-context/01-messaging/taglines.md]] | `public-sources` | `scout/voice`, `brain-fill` | site, positioning |
| [[02-wiki/01-product-marketing/01-context/01-messaging/faq.md]] | `public-sources` | `scout/company`, `brain-fill` | the site's own FAQ, plus the questions the pages above raise |
| [[02-wiki/01-product-marketing/01-context/01-messaging/selling-propositions.md]] | `your-calls` | `call-mining`, `brain-fill` | recorded calls |
| [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]] | `your-calls` | `call-mining`, `distil/learning` | recorded calls |
| [[02-wiki/01-product-marketing/01-context/01-messaging/buyer-journey.md]] | `your-documents` | `ingest`, `brain-fill` | the team's buyer journey document; without one, questions in `your-answers` |
| [[02-wiki/01-product-marketing/01-context/02-personas/_TEMPLATE/profile.md]] | `public-sources` | `scout/audience`, `brain-fill` | testimonials with the role of who speaks, job ads, the three competitors' sites |
| [[02-wiki/01-product-marketing/01-context/02-personas/_TEMPLATE/approach.md]] | `public-sources` | `brain-fill` | the profile, entry wedges, messaging |
| [[02-wiki/01-product-marketing/01-context/03-brand/brand-guidelines.md]] | `public-sources` | `scout/voice`, `brain-fill`; `ingest` in `your-documents` | site; then the brand book the team uploads |
| [[02-wiki/01-product-marketing/01-context/04-competitive/_TEMPLATE/competitor.md]] | `public-sources` | `scout/competitors`, `brain-fill` | the three competitors' sites, LinkedIn, reviews |
| [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]] | `public-sources` | `scout/competitors`, `brain-fill` | the three competitors' sites, site |
| [[02-wiki/01-product-marketing/01-context/05-product/product-features.md]] | `public-sources` | `scout/company`, `brain-fill` | site |

## Demand generation

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[02-wiki/02-demand-generation/01-context/01-motion/account-prioritization.md]] | `public-sources` | `brain-fill` | offerings, entry wedges, ICP, segments |
| [[02-wiki/02-demand-generation/01-context/01-motion/entry-wedges.md]] | `public-sources` | `scout/narrative`, `brain-fill`, which ideates them where the company gives nothing away | what the site gives away, the ads in the Meta and LinkedIn ad libraries |
| [[02-wiki/02-demand-generation/01-context/01-motion/gtm-maturity-ladder.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/01-motion/prospect-experience.md]] | `public-sources` | `brain-fill` | entry wedges, the channels the company runs |
| [[02-wiki/02-demand-generation/01-context/02-signals/buying-triggers.md]] | `your-calls` | `call-mining`, `distil/learning` | recorded calls |
| [[02-wiki/02-demand-generation/01-context/02-signals/signal-library.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]] | `public-sources` | `brain-fill` | ICP, segments, problem, case studies, signal library |
| [[02-wiki/02-demand-generation/01-context/03-outbound/dm-craft.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/03-outbound/dm-frameworks.md]] | `craft` | `call-mining`, `brain-fill` add the company's own | ships written; the calls add to it |
| [[02-wiki/02-demand-generation/01-context/03-outbound/email-craft.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/03-outbound/email-frameworks.md]] | `craft` | `call-mining`, `brain-fill` add the company's own | ships written; the calls add to it |
| [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-dms.md]] | `your-contacts-and-outreach` | `audit/sends` | `messages.csv` of the LinkedIn data archive |
| [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md]] | `your-contacts-and-outreach` | `audit/sends` | the `.mbox` export of the team's mailbox |
| [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-guidelines.md]] | `public-sources` | `brain-fill` | offerings, for the destination language |
| [[02-wiki/02-demand-generation/01-context/03-outbound/outreach-playbook.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/03-outbound/sell-by-chat.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/03-outbound/signal-to-outreach.md]] | `public-sources` | `brain-fill` | signal taxonomy, entry wedges, problem, segments, the offerings |
| [[02-wiki/02-demand-generation/01-context/03-outbound/subject-lines.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/04-content/formats-non-narrative.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/04-content/formats-storytelling.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/04-content/funnel.md]] | `public-sources` | `brain-fill` | pillars, what the site gives away |
| [[02-wiki/02-demand-generation/01-context/04-content/hooks.md]] | `craft` | none | ships written |
| [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]] | `public-sources` | `scout/voice`, `brain-fill` | problem, offerings, founders' posts |
| [[02-wiki/02-demand-generation/01-context/04-content/subtopics.md]] | `public-sources` | `scout/voice`, `brain-fill` | pillars, founders' posts |
| [[02-wiki/02-demand-generation/01-context/04-content/visual-system.md]] | `craft` | none | ships written, its colours read from brand guidelines |

## Sales enablement

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/closing.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/discovery-framework.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/multithreading.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-handling.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]] | `your-calls` | `call-mining`, `distil/learning` | recorded calls |
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/posture.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/01-sales-process/qualification.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/02-scripts/cold-call.md]] | `your-documents` | `ingest`, `brain-fill` | the team's call scripts |
| [[02-wiki/03-sales-enablement/01-context/02-scripts/discovery-call.md]] | `your-calls` | `call-mining`, `brain-fill` | recorded calls; the stock lines ship written |
| [[02-wiki/03-sales-enablement/01-context/02-scripts/gatekeeper-and-voicemail.md]] | `your-documents` | `ingest`, `brain-fill` | the team's call scripts |
| [[02-wiki/03-sales-enablement/01-context/02-scripts/objection-answers.md]] | `your-calls` | `call-mining`, `brain-fill` | recorded calls |
| [[02-wiki/03-sales-enablement/01-context/02-scripts/referral-ask.md]] | `your-documents` | `ingest`, `brain-fill` | the team's call scripts |
| [[02-wiki/03-sales-enablement/01-context/03-templates/ghosted.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/03-templates/post-cold-call.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/03-templates/recap-email.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/03-templates/revival-closed-lost.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/03-templates/three-touch-confirmation.md]] | `craft` | none | ships written |
| [[02-wiki/03-sales-enablement/01-context/04-commercial/discount-rules.md]] | `your-documents` | `ingest`, `brain-fill` | the discount policy |
| [[02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md]] | `public-sources` | `scout/company`, `brain-fill`; `ingest` in `your-documents` | pricing page; then the price list |
| [[02-wiki/03-sales-enablement/01-context/04-commercial/terms.md]] | `your-documents` | `ingest`, `brain-fill` | the contract terms |
| [[02-wiki/03-sales-enablement/01-context/05-collaterals/proof-points.md]] | `your-documents` | `ingest`, `brain-fill` | case studies, the sales deck |
| [[02-wiki/03-sales-enablement/01-context/05-collaterals/proposal-template.md]] | `your-documents` | `ingest`, `brain-fill` | a proposal the team sent |
| [[02-wiki/03-sales-enablement/01-context/05-collaterals/sales-deck-outline.md]] | `your-documents` | `ingest`, `brain-fill` | the sales deck |
| [[02-wiki/03-sales-enablement/01-context/05-collaterals/sow-template.md]] | `your-documents` | `ingest`, `brain-fill` | a statement of work the team signed |
| [[02-wiki/03-sales-enablement/01-context/06-battlecards/_TEMPLATE/competitor.md]] | `your-documents` | `ingest`, `brain-fill` | the team's battlecards; without them, questions in `your-answers` |

## Revenue operations

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]] | `your-crm` | `audit/data-model`, `brain-fill` | the CRM schema; the meanings through `your-answers` |
| [[02-wiki/04-revenue-operations/01-context/01-data-model/company-record.md]] | `your-crm` | `audit/data-model`, `brain-fill` | the CRM schema; the meanings through `your-answers` |
| [[02-wiki/04-revenue-operations/01-context/01-data-model/contact-record.md]] | `your-crm` | `audit/data-model`, `brain-fill` | the CRM schema; the meanings through `your-answers` |
| [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] | `your-crm` | `audit/data-model`, `brain-fill` | the CRM schema and its stages; the meanings through `your-answers` |
| [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]] | `craft` | none | ships written |
| [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]] | `public-sources` | `brain-fill`; then `win-loss/cohort` in `your-crm` | ICP, segments; then the closed deals |
| [[02-wiki/04-revenue-operations/01-context/02-scoring/account-tiering.md]] | `craft` | none | ships written |
| [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]] | `your-crm` | `audit/data-model` | the lifecycle or deal stages the CRM holds; otherwise a question in `your-answers` |

## Customer success

The area ships empty, its door listing the pages it can hold, [[02-wiki/05-customer-success/README.md]]. Each is born in its folder from the company's own customers, and no ticket of the onboarding owns it yet, so no row is counted by the report.

| Page | Ticket | Skills | Sources |
|---|---|---|---|
| `02-wiki/05-customer-success/01-context/01-onboarding/client-onboarding.md` | none | `brain-fill`, when born | the onboarding the team runs |
| `02-wiki/05-customer-success/01-context/01-onboarding/success-plan.md` | none | `brain-fill`, when born | the success plans the team writes |
| `02-wiki/05-customer-success/01-context/02-health/health-stages.md` | none | `brain-fill`, when born | the CRM, the calls with customers |
| `02-wiki/05-customer-success/01-context/02-health/churn-signals.md` | none | `call-mining`, question 2; `brain-fill`, when born | the calls with customers, the lost accounts |
| `02-wiki/05-customer-success/01-context/02-health/account-review.md` | none | `brain-fill`, when born | the reviews the team holds |
| `02-wiki/05-customer-success/01-context/03-renewal/renewal.md` | none | `brain-fill`, when born | the CRM, the renewals |
| `02-wiki/05-customer-success/01-context/03-renewal/expansion-signals.md` | none | `call-mining`, question 2; `brain-fill`, when born | the calls with customers, the upsells |

## Beyond the pages

| Home | Ticket | Skills | Sources |
|---|---|---|---|
| `03-entities/org/{slug}/`, each company with a deal in scope | `your-crm` | `audit`, `sync/entity` | the CRM |
| `03-entities/org/{slug}/` and `03-entities/people/contacts/{slug}.md` | `your-contacts-and-outreach` | `list-build` and `icp-qualifier` on the LinkedIn archive, then `sync/entity` for the contact pages | `Connections.csv` of the LinkedIn data archive, the team's mailbox |
| `06-learning/`, its six groups | `your-calls` | `call-mining`, `distil/learning` | recorded calls |
| [[07-memory/MEMORY.md]], the current state | `public-sources` | `brain-fill` | site, LinkedIn, press |
| [[07-memory/MEMORY.md]], the strategic priorities | none: [[QUICKSTART.md]] asks them | | the operator |

## The CRM analysis source, and the three pages that wait for the client

**A CRM read through a key lands one source, `09-sources/research/{date}-{crm}-crm-analysis.md`, written by [[.claude/skills/audit/SKILL.md]].** In `your-crm`, `brain-fill` writes the pages below from it, every section `[HYPOTHESIS]` until the operator confirms it, and every number copied from the source and never retyped. A page already written takes what the source adds as corrections, through stop 5 of [[.claude/skills/brain-fill/SKILL.md]], one entry at a time. This table names a source and changes no owner: the Ticket column above keeps the last word.

| Page | From the CRM analysis |
|---|---|
| [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] | at the read: each stage of the sales pipeline, the deals that entered it and its measured win rate |
| [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]] | at the read: the size bands, industries and offers that win and lose |
| [[02-wiki/01-product-marketing/01-context/02-personas/_TEMPLATE/profile.md]] | at the read: one proposal per role on the closed deals that no persona covers |
| [[01-foundations/02-audience/01-icp/icp.md]] | after the client answers the contradictions the cohort win-loss raised on it |
| [[01-foundations/02-audience/02-segments/_TEMPLATE/segment.md]] | after the client answers the contradictions the cohort win-loss raised on it |
| [[01-foundations/02-audience/03-archetypes/buying-committee.md]] | after the client answers the contradictions the cohort win-loss raised on it |

**The last three wait because they are what the cohort win-loss tests.** A contradiction it finds on one of them is sent to the client as a question, and the page changes from the client's answer, never from the CRM alone.
