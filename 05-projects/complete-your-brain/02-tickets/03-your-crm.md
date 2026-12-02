---
status: emergent
scope: company
description: "Ticket 3: the CRM, read through a read-only key"
last-reviewed: 2026-11-25
tags: [project, onboarding]
related: []
---

# Ticket 3, your-crm

This ticket reads the company's CRM: how it is built, what its stages mean, which deals closed and why. It writes the data model and the three records on the CRM the company actually runs, tests what ticket 1 wrote about the audience against the deals that closed, and writes one entity page per company with a deal in scope.

**For Claude.** Run it after ticket 1, in the language chosen in [[QUICKSTART.md]]. It is stop 8 of [[.claude/sops/onboarding-chain.md]]. Each step starts on the operator's yes.

### C1. The key

**Ask.** Whether the company can create a read-only API key for its CRM. The API route reads HubSpot; any other CRM takes the export route below. The key goes into the variable `scope.json` names, set in `.env`, never into a file of the repository or into the chat.

- **No key, but an export**: the last 30 closed deals, won and lost, with stage, close date, amount, the lost reason and the segment. `audit` never reads an export: C2 and C3 are skipped, `win-loss`, variant `deal`, reads the deals one by one, and C4 runs on those reads in place of variant `cohort`, which needs the tables `audit` computes. The data model and the three records become questions in ticket 6.
- **Neither**: the pages of this ticket become questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]], and the ticket closes as skipped with its reason.

### C2. The scope

**Write.** [[.claude/skills/audit/SKILL.md]], variant `crm`, reads the schema alone and proposes the scope: the pipelines with their deal counts, which one is the sales pipeline, and what inside them is out, a company type or a kind of contact.

**Ask**, with AskUserQuestion, the pipelines in the preview: "These are the pipelines I would read, and this one is your sales pipeline. Right?" The answer goes into `scope.json`, outside the repository. No record is read before the yes.

### C3. The read

**Write.** `audit`, variant `crm`, reads the records in scope and writes the CRM analysis source, the starting numbers in `10-data/kpis/` and the audit report in `03-artifacts/`. Then `audit`, variant `data-model`, writes the names and the structure into [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]] and the company, contact and deal records, and the starting model of each record shows the fields the CRM lacks, each with the data the company loses without it. The same variant writes [[02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md]] from the lifecycle or deal stages the CRM holds; a CRM that holds none sends the page to ticket 6 as a question.

**What the CRM cannot say goes to ticket 6**: what each stage means, the event that moves a deal into it, the closed states, the forecast bands. Each becomes a question with the strategist's reading of the stage names already written in it.

### C4. The test

**Write.** `win-loss`, variant `cohort`, tests over the closed deals of the sales pipeline every claim the brain holds on the ICP, the segments, the buying committee and the account scoring, and gives one verdict per claim, confirmed, contradicted or untested, with the counts behind it. It edits nothing. Under ten closed deals it stops and says so.

**Ask.** The contradictions first, in the preview: "Your closed deals say this, your ICP says that. Which one is right?" A contradiction changes the page from the operator's answer, never from the CRM alone.

### C5. The entities

**Write.** `sync`, variant `entity`, writes one page per main company of a deal in scope, in `03-entities/org/`, with its contacts by role, never an email or a phone number.

**Ask.** Whether to send the audit report and the open questions to the team through `slack`, variant `update`.

**Report.** `brain-fill` runs [[.claude/skills/brain-fill/scripts/step-report.py]] `--step 3 --write`: the pages in the brain by area, with their links, what the prospecting skills can run on, what is still missing, and the CTA of this ticket. Then one AskUserQuestion, the counts in the preview: go on with the next ticket, or have the gaja team build it with you, the help option of [[.claude/skills/brain-fill/prompts/strategist.md]] with the service line of this ticket's CTA.

**Prove.** The report exists, the data model and the three records carry no `What this page is for`, the verdicts are written, the entity pages pass `brain-lint`, and the open meanings are questions in ticket 6.

<!-- CTA -->
---

## Want your CRM read for you?

A CRM holds the stages your deals really move through and the reasons they close. Reading it well takes a scope, a clean extraction and a second reader on every number.

gaja runs that read on your CRM and writes what it finds into your brain, with the go-to-market engineering method we run on our own brain and on the brains we build for our customers. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
