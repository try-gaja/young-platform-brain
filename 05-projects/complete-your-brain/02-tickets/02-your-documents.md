---
status: emergent
scope: company
description: "Ticket 2: the documents the team works from, asked by name"
last-reviewed: 2026-11-25
tags: [project, onboarding]
related: []
---

# Ticket 2, your-documents

This ticket fills the pages only the company's own documents can fill: its scripts, its prices and terms, its sales collateral, its battlecards and its buyer journey. It asks for each document by name, the team uploads what it has, and `ingest` turns each one into its page. A document the team does not have becomes questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]].

**For Claude.** Run it after ticket 1, in the language chosen in [[QUICKSTART.md]]. It is stop 7 of [[.claude/sops/onboarding-chain.md]].

### D1. The list

Show the operator the documents this ticket needs, with AskUserQuestion, `multiSelect`, one option per document they have:

| Document | The page it fills |
|---|---|
| The brand book, or brand guidelines | checks [[02-wiki/01-product-marketing/01-context/03-brand/brand-guidelines.md]], written in ticket 1 from the site |
| The price list | checks [[02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md]] |
| The discount policy: who can approve what | [[02-wiki/03-sales-enablement/01-context/04-commercial/discount-rules.md]] |
| The contract terms or the master agreement | [[02-wiki/03-sales-enablement/01-context/04-commercial/terms.md]] |
| The call scripts: cold call, gatekeeper and voicemail, referral ask | [[02-wiki/03-sales-enablement/01-context/02-scripts/cold-call.md]], [[02-wiki/03-sales-enablement/01-context/02-scripts/gatekeeper-and-voicemail.md]], [[02-wiki/03-sales-enablement/01-context/02-scripts/referral-ask.md]] |
| The case studies, with the numbers customers gave | [[02-wiki/03-sales-enablement/01-context/05-collaterals/proof-points.md]] |
| The sales deck | [[02-wiki/03-sales-enablement/01-context/05-collaterals/sales-deck-outline.md]] |
| A proposal the team sent | [[02-wiki/03-sales-enablement/01-context/05-collaterals/proposal-template.md]] |
| A statement of work the team signed | [[02-wiki/03-sales-enablement/01-context/05-collaterals/sow-template.md]] |
| The buyer journey: how a buyer moves from first touch to signature | [[02-wiki/01-product-marketing/01-context/01-messaging/buyer-journey.md]] |
| The battlecards against the three competitors | one page per competitor from [[02-wiki/03-sales-enablement/01-context/06-battlecards/_TEMPLATE/competitor.md]] |

**Ask wide, then by page.** A company rarely has a document with the name in the list, and often has a deck, a Notion page or an old proposal that answers the same question. Tell the operator that a document in a bad state is useful as it is. Once the files are in, name the pages still empty and ask where that answer lives, one question per group: "I still have nothing on what you charge beyond the list price. Is it written anywhere, even inside a proposal?"

### D2. The upload

**Ask.** "Put the files in `09-sources/raw/` and tell me when they are there. Something that lives in a tool rather than a file: export it or paste it."

**Write.** `ingest` lands each document as a dated source, then `brain-fill` writes each page from it, with [[.claude/skills/brain-fill/prompts/strategist.md]] open. A document that contradicts a page written in ticket 1, a price, a tagline, the name of a service, updates every page that carries the old version in the same write. A document that fits no page of the brain gets a page of its own, specific to the company: `brain-fill` proposes it with AskUserQuestion, its path, its sections and its first lines in the preview, and writes it on the operator's yes. Every brain takes pages the template does not carry.

### D3. The confirmation

**Ask.** One AskUserQuestion per group of pages, scripts, prices, collateral, battlecards and journey, the pages in the preview: "Does this match how your team actually works, or is this the version on paper?" Where the operator says the document is out of date, `brain-fill` writes what they say, and the page carries nothing of the document's version.

### D4. What is missing

**Write.** Each document the team does not have becomes questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]], under its page, one fact per question with the strategist's best answer already written in it. The battlecard against a competitor asks where that competitor wins, where the company wins and how the team answers it; the buyer journey asks what happens between the first touch and the signature, stage by stage.

**Report.** `brain-fill` runs [[.claude/skills/brain-fill/scripts/step-report.py]] `--step 2 --write`: the pages in the brain by area, with their links, what the prospecting skills can run on, what is still missing, and the CTA of this ticket. Then one AskUserQuestion, the counts in the preview: go on with the next ticket, or have the gaja team build it with you, the help option of [[.claude/skills/brain-fill/prompts/strategist.md]] with the service line of this ticket's CTA.

**Prove.** The report exists, every page whose document arrived carries no `What this page is for`, `brain-lint` reports nothing on them, the questions of the missing ones are in ticket 6, and the operator said yes.

<!-- CTA -->
---

## Want the rest of your brain built for you?

Your documents fill the pages above. What is left is the judgment: which segment to go after first, your posture on price, which objections you answer and which you avoid.

gaja does that work on your business, with your team, from the material you just loaded, with the go-to-market engineering method we run on our own brain and on the brains we build for our customers. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
