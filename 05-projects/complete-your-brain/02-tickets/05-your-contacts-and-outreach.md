---
status: emergent
scope: company
description: "Ticket 5: the team's contacts and the messages it sent"
last-reviewed: 2026-12-02
tags: [project, onboarding]
related: []
---

# Ticket 5, your-contacts-and-outreach

This ticket reads who the team already deals with and what it already sent. From the team's mailbox, Gmail or Outlook, and from its LinkedIn data archive, it writes an entity page for each person and company that passes the ICP, and it keeps the messages that got a reply as the team's best emails and DMs.

**For Claude.** Run it after ticket 1, in the language chosen in [[QUICKSTART.md]]: the ICP decides who becomes an entity. It is stop 11 of [[.claude/sops/onboarding-chain.md]].

### N1. The sources

**Ask**, with AskUserQuestion, `multiSelect`: "Which of these can I read?"

- **The mailbox**, exported as one `.mbox` file into `09-sources/raw/`: from Gmail through Google Takeout, the whole mailbox and not Sent alone, since a reply lives in the inbox; from Outlook through its export to a file. `.gitignore` keeps it out of the repository.
- **The LinkedIn data archive.** LinkedIn sends it by email: Settings, Data privacy, Get a copy of your data, the larger archive. It holds `Connections.csv` and `messages.csv`. The operator puts the zip in `09-sources/raw/`.
- **Neither**: the ticket closes as skipped with its reason, and our best emails and DMs become questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]].

### N2. The contacts

**Write.** The connections and the people the team wrote to, read against the ICP. `list-build` reads `Connections.csv` from the zip in `09-sources/raw/` with [[.claude/skills/list-build/scripts/linkedin_connections.py]], which skips LinkedIn's notes above the header and, since the file carries no domain, matches each company by its normalised name, counting every row it leaves out by its reason. `icp-qualifier` then gives each company its verdict, 50 companies a run, so a larger network runs in batches, the companies the team wrote to first, and each one that passes gets its page in `03-entities/org/`. Then `sync`, variant `entity`, writes a page in `03-entities/people/contacts/` for each person at a company with an `in` verdict, the connections read back with `linkedin_connections.py --people "<company>"`: name, role, company and LinkedIn profile, plus the work email and the company phone when the mailbox holds them. [[.claude/skills/sync/scripts/privacy_check.py]] runs before each page and refuses one holding a personal email or a private phone.

**Ask.** The companies that passed, in the preview, with the reason each one passed: "These are the companies in your network that fit your ICP. Keep them all?"

### N3. The messages that worked

**Write.** [[.claude/skills/audit/SKILL.md]], variant `sends`, finds the messages the team sent that got a reply, keeps the ones whose reply moved the deal, and writes each as sent with its Why it worked, after the operator's yes, in [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md]] and [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-dms.md]].

**Ask.** The messages kept, in the preview: "These got the answers that moved a deal. Do they still sound like you?"

**Report.** `brain-fill` runs [[.claude/skills/brain-fill/scripts/step-report.py]] `--step 5 --write`: the pages in the brain by area, with their links, what the prospecting skills can run on, what is still missing, and the CTA of this ticket. Then one AskUserQuestion, the counts in the preview: go on with the next ticket, or have the gaja team build it with you, the help option of [[.claude/skills/brain-fill/prompts/strategist.md]] with the service line of this ticket's CTA.

**Prove.** The report exists, the entity pages pass `brain-lint`, the two pages carry no `What this page is for`, [[.claude/skills/sync/scripts/privacy_check.py]] exits 0 on every contact page written, so no personal email or private phone was written, work emails and company phones being the base of the page, and the operator said yes.

<!-- CTA -->
---

## Want your network read for you?

The people you already know and the messages that already got an answer are the shortest way to the next deal. Finding them means reading every connection against your ICP and every send against its reply.

gaja reads your network and your sends and writes what works into your brain, with the go-to-market engineering method we run on our own brain and on the brains we build for our customers. Get in touch.

- Gianluca D'Auria, co-founder of [gaja](https://www.trygaja.com), gianluca@trygaja.com, [LinkedIn](https://www.linkedin.com/in/gianlucadauria-gaja/)
- Pietro Acerbis, co-founder of [gaja](https://www.trygaja.com), pietro@trygaja.com, [LinkedIn](https://www.linkedin.com/in/pietroacerbis-gaja/)
