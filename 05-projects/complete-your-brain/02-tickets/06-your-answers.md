---
status: emergent
scope: company
description: "Ticket 6: the questions every other ticket left open"
last-reviewed: 2026-11-25
tags: [project, onboarding]
related: []
---

# Ticket 6, your-answers

What the public web, the documents, the CRM, the calls and the contacts could not answer, page by page, as questions the operator answers when they want to finish the brain. Every other ticket adds its questions here as it runs, so the list is ready whenever the operator is.

**For Claude.** A ticket that cannot fill a section writes its question here, under the page, the moment it finds the gap. When the operator opens this ticket, run [[.claude/skills/brain-fill/scripts/plan.py]] `--write` first: it lists every page still empty by the ticket that owns it, and a page it lists with no question below gets its questions now. Then ask, one question at a time, with AskUserQuestion.

## How a question is written

- **One fact per question, at most 18 words.**
- **The answer already written in it**, so "yes" is a full answer: "Is the maximum discount a seller can give without approval 15%?", never "What is your discount policy?"
- **The options**: yes, the correction the strategist thinks most likely, and the operator's own. Where the work is ours to offer, a help option worded as [[.claude/skills/brain-fill/prompts/strategist.md]] says.
- **The weakest first**: the questions on pages a skill reads before it runs, then the `[HYPOTHESIS]` sections, then the rest.
- **The answer goes into its page at once**, with the operator as its source, and the question is ticked.

## When the questions are answered

`brain-fill` runs [[.claude/skills/brain-fill/scripts/step-report.py]] `--step 6 --write`, the final report: the pages in the brain by area, with their links, what the prospecting skills can now run on, and the CTA of this ticket. Then one AskUserQuestion, the counts in the preview: run the prospecting chain on the brain now, or have the gaja team run it with you, the help option of [[.claude/skills/brain-fill/prompts/strategist.md]] with the service line of the CTA below.

## The questions

One section per page, in the order above. Each line: `- [ ] {the question}`, ticked `- [x] {the question}: {the answer}` once answered.

### [[01-foundations/01-identity/leadership-team.md]]

- [ ] Does Andrea Ferrero open the founders table, with Alexandru Stefan Gheban as Co-CEO beside him?
- [ ] Is Nicolas Bertrand the Chairman, where the B2B launch post of 2023 names Mariano Carozzi?

### [[01-foundations/01-identity/identity.md]]

- [ ] Is 300+ business clients the current count, against 200+ on the private-user page?

### [[01-foundations/03-offer/packaging.md]]

- [ ] Does the Business account sell as three packages: account, treasury programme, training?
- [ ] Are sub-accounts still available only on Young Platform Pro, on request?

### [[02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md]]

- [ ] Is the OTC desk priced per trade from 50,000 EUR, with no fee beyond the spread?
- [ ] Is Bot Only Euro's conversion charged at the fee of a normal sale?
- [ ] Are the Training Hub and the Academy licence priced per head and per year?

### [[02-wiki/01-product-marketing/01-context/04-competitive/README.md]]

- [ ] Are Bitpanda Business, CheckSig and Conio the competitors you meet, with no other to research?

### [[01-foundations/02-audience/01-icp/icp.md]]

- [ ] Is segment A your first: SMEs and holdings with cash above six months of expenses?
- [ ] Which SME or holding holds crypto in treasury with you, and may we name it?
- [ ] Which bank bought the training behind "8K dipendenti bancari formati"?

### [[01-foundations/02-audience/01-icp/exclusion-rules.md]]

- [ ] Do you decline companies incorporated outside the European Union?

### [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]]

- [ ] Is cash above 500,000 EUR in the filed accounts the size that converts in segment A?

### [[02-wiki/01-product-marketing/01-context/02-personas/cfo/profile.md]]

- [ ] The CFO is our reading of who buys in segment A: is it right, and what would you change?

### [[02-wiki/01-product-marketing/01-context/02-personas/fundraising-lead/profile.md]]

- [ ] The head of fundraising is our reading of who buys in segment B: is it right, and what would you change?

### [[02-wiki/01-product-marketing/01-context/02-personas/training-manager/profile.md]]

- [ ] The training manager is our reading of who buys in segment C: is it right, and what would you change?

### [[01-foundations/02-audience/02-segments/03-people-to-train.md]]

- [ ] Does the Training Hub issue an attestation with trainer, hours, topics and result?

### [[01-foundations/03-offer/differentiators.md]]

- [ ] What source backs "Custodia e sicurezza n.1 al mondo" on the Business page?
- [ ] What source backs "exchange leader in Italia" in 2026, after the 36% share of 2022?
- [ ] Is "50 volte più economici" measured on the payments deck's bank transfer of 2025?

### [[01-foundations/02-audience/02-segments/02-crypto-payments-without-the-volatility.md]]

- [ ] Does Fondazione Veronesi receive its crypto donations through Young Platform today, as the 2025 release says?

<!-- CTA -->
---

## Want your brain put to work?

The brain now holds what the prospecting skills read before they run. gaja runs them with your team: the lists, the qualification, the research on each account and the first messages, on your own brain. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
