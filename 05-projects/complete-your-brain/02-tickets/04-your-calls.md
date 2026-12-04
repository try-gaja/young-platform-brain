---
status: emergent
scope: company
description: "Ticket 4: the recorded calls, mined for what buyers said"
last-reviewed: 2026-11-25
tags: [project, onboarding]
related: []
---

# Ticket 4, your-calls

This ticket reads the calls the team recorded and writes what buyers said in their own words: the objections and how they were answered, the events that made them move, the words they use for the problem, what they compared the company to. A call carries what a website never does, and a page written from the calls states what buyers said rather than what the company believes about them.

**For Claude.** Run it after tickets 2 and 3, in the language chosen in [[QUICKSTART.md]]: the calls are read against the documents and the stages of the CRM, so an objection is recorded at the stage it was heard in. It is stops 9 and 10 of [[.claude/sops/onboarding-chain.md]].

### K1. The notetaker

**Ask**, with AskUserQuestion: "Do you record your calls with a notetaker? Which one?"

- **Connected**: call the tool that lists recent meetings, show the latest title and how far back the recordings go.
- **Used, not connected**: connect it as the tools part of [[QUICKSTART.md]] says, then come back here.
- **None, but the transcripts can be exported**: the operator exports them as files, one per call, into `09-sources/raw/`, and K2 reads them there.
- **None**: the pages of this ticket become questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]], asked to the sellers who were in the calls, and the ticket closes as skipped with its reason.

Ask how far back to read, proposing the range the notetaker holds.

### K2. The mining

**Write.** [[.claude/skills/call-mining/SKILL.md]], on the back catalogue, selects the calls, says what it kept and what it dropped before pulling anything, asks each call the questions its type answers and lands the answers in `06-learning/`, one dated file per kind, plus the evidence file for the pages of K3. Every line names the organisation and the role that said it. What each page needs from the answers, and what travels with each finding, is [[.claude/skills/call-mining/prompts/what-to-hand-over.md]]. Then `distil/learning` counts what recurred across the whole corpus and writes the wiki pages of the kinds, from what two organisations or more said: voice of customer, buying triggers, the objection library, the alternatives. From here on `call-mining` runs once a week on the new calls, the row the desk `RHYTHM.md` carries.

### K3. The pages

**Write.** `brain-fill`, with [[.claude/skills/brain-fill/prompts/strategist.md]] open, writes from the evidence file of K2, `05-projects/complete-your-brain/01-research/{YYYY-MM-DD}-{company-slug}-calls.md`, and never from one call: selling propositions, the answers to the objections, the questions of the discovery call. With [[.claude/skills/brain-fill/prompts/outreach-specialist.md]], it adds to the email and DM frameworks the patterns the calls show in two companies or more. A trigger from the calls is added to the signal taxonomy written in ticket 1.

**Ask.** One AskUserQuestion per group, the pages in the preview: "Is this what you hear in your calls, or is there something you hear often that is not here?" Something the operator hears often and the calls do not carry is written as their claim, sourced to them.

**Report.** `brain-fill` runs [[.claude/skills/brain-fill/scripts/step-report.py]] `--step 4 --write`: the pages in the brain by area, with their links, what the prospecting skills can run on, what is still missing, and the CTA of this ticket. Then one AskUserQuestion, the counts in the preview: go on with the next ticket, or have the gaja team build it with you, the help option of [[.claude/skills/brain-fill/prompts/strategist.md]] with the service line of this ticket's CTA.

**Prove.** The report exists, each kind under `06-learning/` holds its dated file, every line names an organisation and a role, the pages above carry no `What this page is for`, and the operator said yes.

<!-- CTA -->
---

## Want your calls mined for you?

Your calls hold the objections your buyers raise, the words they use and the moments they move. Reading them well means reading every call against the same questions and counting what recurs across companies.

gaja mines your calls and writes what they say into your brain, with the go-to-market engineering method we run on our own brain and on the brains we build for our customers. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
