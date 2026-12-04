---
status: emergent
scope: company
description: "Sends variant: the messages that got a reply, as sent"
last-reviewed: 2026-12-02
tags: [skills, outbound]
related: []
---

# audit, variant sends

The messages the team already sent that got a reply, read from the export of its mailbox and from its LinkedIn data archive, written as they were sent into [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md]] and [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-dms.md]], each with why it worked. Those two pages hold only what the team sent and got a reply to, as ruled on 2026-11-22: a call never feeds them, and a sequence drafted from the calls belongs to the frameworks pages. The shared path is in [[.claude/skills/audit/SKILL.md]].

### Stop 1, the exports

Look at the root of `09-sources/raw/`, where the operator drops them:

- **The mailbox**, an `.mbox` file. From Gmail, Google Takeout with Mail selected, the whole mailbox and not the Sent label alone, because the replies live in the inbox. From Outlook, the mailbox exported to mbox. Several team members: one file each.
- **The LinkedIn data archive**, the zip LinkedIn emails on request, which holds `messages.csv`.

Either one is enough. Neither: `STOP: no export`.

**Before reading, each file must be out of git.** Run `git check-ignore -q <file>`: an export carries the address of everyone the team ever wrote to, and a commit would keep them in the history, [[.claude/rules/security-baseline.md]] section 3. Not ignored: `STOP: export not ignored`, naming the file and the line `.gitignore` needs.

**The team's addresses.** Ask which addresses or `@domain` are the team's. A Gmail export names them itself, in the Sent label of each message, and the script reads it when nothing is passed. The LinkedIn archive's owner is the one member present in every conversation; when that is not readable, the script says so and the operator gives the profile URL.

### Stop 2, the read, by script

    python3 .claude/skills/audit/scripts/sends.py --out ~/Desktop/{client_slug}-data/sends/{YYYY-MM-DD}/ \
        --own <address or @domain> --mbox 09-sources/raw/<file>.mbox --linkedin 09-sources/raw/<archive>.zip

[[.claude/skills/audit/scripts/sends.py]] reads the files and nothing else. A thread counts when the team wrote first. A message the team sent got a reply when a later message of the same thread comes from one of its recipients and is not an automatic answer: an out-of-office, a bounce and a list message are set aside. The message credited is the team's last one to that person before the first reply, and its touch says how many the team had sent in the thread by then. The thread is read from the message ids and references, and from Gmail's thread id, never from a subject; on LinkedIn from the conversation id.

It writes `sends.json` and `sends-summary.md` into `--out`, and it refuses a folder inside the repository, because the replies quoted there are the recipients' words. Every text in them is redacted already: email addresses, phone numbers, the recipients' names and the company read from their address are placeholders.

Report the counts of the summary. The summary says the export holds no message the team received: `STOP: sent mail only`, and the operator exports the whole mailbox. No thread has a reply: `STOP: no reply`, and the two pages keep their guidance.

### Stop 3, the messages kept

Read [[02-wiki/02-demand-generation/01-context/03-outbound/email-craft.md]] and [[02-wiki/02-demand-generation/01-context/03-outbound/dm-craft.md]] first: they are what a message is judged against. Then, from `sends-summary.md`, keep each message whose reply is worth having, a reply that moves: a meeting, a question back, an introduction, a yes. A reply that only refuses or asks to be removed is a reply and not one worth having: it is set aside and counted. Above ten on one channel, propose the ten whose reply went furthest, a meeting before a question, a question before a yes, and name the rest by count.

For each message kept, one sentence on why it worked: the line the reply answered, the signal the message used. It is our reading, in our words and marked `[HYPOTHESIS]`, and it never quotes the reply: the page holds only what the team sent, and the buyer's words stay in the export.

Show the operator the messages, each with its Why it worked and the date of its reply, and ask through AskUserQuestion: "These got the answers. Do they still sound like you?" Only what the operator keeps is written.

### Stop 4, the pages

An email goes to our best emails, a DM to our best DMs, each on one page only. The template section, `## [One section per ...]`, gives the shape and becomes the sections: one `##` per message, a name the team will still recognise in six months; the `**Why it worked:**` line; the message in a fenced block exactly as `sends.json` holds it, an email under its subject line as sent, line breaks kept. The page's rule on verbatim stands: a name, a company or a figure that is the recipient's and the script did not catch becomes a placeholder, and nothing else is edited.

Above each section, its own ground: `<!-- observed: YYYY-MM-DD | status: active | trust: candidate | weight: 1.0 | valid_at: YYYY-MM-DD | source: <the source of the message in sends.json> -->`, `observed` the day of the run and `valid_at` the day the message was sent. The message as sent, read in the export, is the primary source.

The rest of each page follows the page rules of [[.claude/skills/brain-fill/SKILL.md]] stop 2: the guidance leaves, the routing stays, the `<!-- CTA -->` block is untouched. A page with sections already written takes the new ones beside them; a message already on the page is not written twice.

**Never on a page**: the text of a reply, an email address, a phone number, a message the team did not send, a line from a call.

### Stop 5, prove and hand over

Run `python3 .claude/skills/brain-lint/scripts/lint.py --path <page>` on each page and fix every finding, and check that no email address and no phone number reached a section this run wrote. Add the row of each export read to [[09-sources/raw/processing-log.md]], what it produced being the counts and the two pages, and move the file into `raw/processed/` as [[09-sources/CLAUDE.md]] says. Then [[.claude/skills/brain-lint/scripts/reindex.py]], one [[log.md]] line tagged `[gtm]` naming the pages and the counts, and the pages, the processing log, the index and the log committed through [[.claude/hooks/git-bundle.sh]].
