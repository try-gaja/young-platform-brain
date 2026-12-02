---
name: call-mining
description: "Mine a back catalogue of recorded calls for the your-calls ticket of the complete-your-brain project, and land what the buyers said into the learning folder: list the corpus through the connected Notetaker, select the calls and say why before pulling anything, pull each transcript and strip our own speakers, ask the corpus the nine questions in order, and write one dated month file per learning kind, every line naming the organisation and the role that said it, with the quote and the pointer back. Hands brain-fill five things per finding and two candidate sequences for the email and DM frameworks. Not for: one call into its summary (process-call), writing the pages from what was mined (brain-fill), counting what recurred (distil, variant learning), the company's public web (scout), an account we prospect (research)."
when_to_use: "'analizza le nostre call', 'estrai le obiezioni dalle call', 'cosa dicono i clienti nelle call', 'leggi gli ultimi sei mesi di call', 'mine my calls', '/call-mining'. Fires at K2 of the your-calls ticket of the complete-your-brain project, and alone when a running brain's objection, trigger or alternative pages no longer match what is heard. Not a trigger: 'processa questa call' (process-call), 'scrivi le pagine dalle call' (brain-fill)."
goal: "One call corpus in, one dated file per learning kind out, every line traceable to a company and a role."
outcome: "06-learning/{group}/{kind}/{YYYY-MM}-{kind}.md, one per kind the corpus produced, named as 06-learning/CLAUDE.md declares, plus its row in 09-sources/research/register.md; or a STOP record in .claude/skills/call-mining/memory.md"
inputs:
  required: [notetaker-connection]
  recommended: [window, step-1-report, account-list]
tier: shared
validation: verifiable
status: draft
mcps_used: [notetaker]
feeds_into: [distil/learning, brain-fill]
version: 2
last_updated: 2026-11-22
model: sonnet
---

# call-mining, what the buyers said across the calls

One corpus of recorded calls in, the field lessons out, in the learning folder where a second organisation saying the same thing makes a lesson a candidate. This skill writes the episodes and never a page, never a call summary and never the CRM.

## How it works

### Stop 0, the memory and what is already held

Read [[.claude/skills/call-mining/memory.md]] first: its tool ledger says which Notetaker tool answered and what a transcript costs, its named garbles which names come back mangled.

Take the window the operator chose at K1 of [[05-projects/complete-your-brain/02-tickets/04-your-calls.md]], and the step 1 report, `05-projects/complete-your-brain/03-artifacts/{YYYY-MM-DD}-step-1-report.md`, for the pages it still lists as coming from the calls. A corpus run of this window already in [[09-sources/research/register.md]], its month files on disk: show them and `STOP: already mined`, unless the operator asks for a new run.

No tool answering for the Notetaker role of [[.claude/tools/connections.md]]: `STOP: no notetaker`. The pages of the ticket then become questions in [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]], asked to the sellers who were in the calls, and nothing is written from memory in place of the calls.

### Stop 1, the corpus, and selection is cheap

List the meetings in the window from the Notetaker's own index, never by opening transcripts: title, date, participants and duration decide, by the rules of `Reading a call corpus with the notetaker` in [[.claude/tools/connections.md]]. Keep the conversations with prospects and customers, and record one line per call kept and per call dropped with its reason: an internal meeting, a demo with no buyer in the room, a recording that does not resolve. The window holds no external call: `STOP: empty corpus`, with the window searched and the total the Notetaker reported. A title that cannot be told internal or external from its participants is asked, never guessed.

**Group the kept calls by ORGANISATION, not by call.** Several conversations with one company are read together, because what changed between two calls with the same buyer is what no single call carries.

Show the operator the counts before spending anything: calls found, calls kept, companies covered, the ones dropped with their reason, and wait for the go.

### Stop 2, pull, strip, then ask

Pull each transcript and persist it to a file: at 50 to 85 KB each, a transcript never enters the conversation whole. Strip our own speakers and merge consecutive turns before reading. Recordings that resolve and return no text at all: `STOP: transcripts unreadable`, with the ids that failed.

Ask the nine questions of [[.claude/skills/call-mining/schemas/questions.md]], in order, each with the previous answers in hand, plus the questions built from what the step 1 report still lists as coming from the calls. What each page needs from the answers, and the five things every finding carries: [[.claude/skills/call-mining/prompts/what-to-hand-over.md]].

**Read every quote in its context before writing it.** Speech to text mangles company and product names and drops negations, so a line trusted literally ships a quote the buyer never said. Named garbles go in the memory.

### Stop 3, write the kinds

One month file per kind the corpus produced, `06-learning/{group}/{kind}/{YYYY-MM}-{kind}.md` as [[06-learning/CLAUDE.md]] names it, in the shape the group's README declares, the month being the month of the CALL. Every line carries the organisation, the role, the verbatim quote and the pointer back to its transcript, `notetaker:{id}` and the date. A voice of customer line also names the theme of [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]] it answers, so the page can count it under that theme. Claims read from one source at one moment share one ground marker, section 4 of [[.claude/rules/knowledge-format.md]]: a pipe inside a table cell ends the cell, so a marker per row breaks the table.

The recurrence is not computed here. `distil`, variant `learning`, counts the episodes by distinct organisation and writes what the operator confirms onto each kind's wiki page.

### Stop 4, register and hand off

Add one row to [[09-sources/research/register.md]]: the date, the Notetaker and the window, kind `research`, the paths written, and `distil/learning, brain-fill` as what it feeds. Report to the operator: companies covered, calls read, lines per kind, the two candidate sequences of question 9, the questions that came back empty, and the calls dropped. A question that comes back empty is a finding and becomes a question in ticket 6, never a STOP.

## Output

`06-learning/{group}/{kind}/{YYYY-MM}-{kind}.md`, dated because episodes accumulate, plus the row in [[09-sources/research/register.md]].

**STOP record**, in chat and as a dated row `YYYY-MM-DD | window | reason` under `## STOP records` of [[.claude/skills/call-mining/memory.md]]:

- `STOP: no notetaker`: none is connected.
- `STOP: empty corpus`: the window holds no external call, with the window and the total the Notetaker reported.
- `STOP: transcripts unreadable`: the recordings resolve and return no text, with the ids.
- `STOP: already mined`: month files of a corpus run already cover the window, and no new run was asked.

## References

- Memory, the tool ledger, the named garbles and the STOP records: [[.claude/skills/call-mining/memory.md]]
- The nine questions and what each one feeds: [[.claude/skills/call-mining/schemas/questions.md]]
- What to look for per page and what to hand to `brain-fill`: [[.claude/skills/call-mining/prompts/what-to-hand-over.md]]
- The ticket that calls this skill, and the one that takes its gaps: [[05-projects/complete-your-brain/02-tickets/04-your-calls.md]], [[05-projects/complete-your-brain/02-tickets/06-your-answers.md]]
- The learning contract, the kinds and their wiki pages: [[06-learning/CLAUDE.md]]
- The voice of customer themes: [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]]
- The register: [[09-sources/research/register.md]]
- Provenance and the grouped marker: [[.claude/rules/knowledge-format.md]]
- The Notetaker role and how a corpus is read: [[.claude/tools/connections.md]]
