---
status: emergent
scope: company
description: "The recurring update shapes, one per producer"
last-reviewed: 2026-11-22
tags: [skills, contract]
related: []
---

# The recurring update templates

**The reader of this document is a skill.** [[.claude/skills/slack/SKILL.md]] loads it at stop 4 when the update comes from a recurring producer, and fills the shape instead of composing one. A one-off update composes freely against the house format and ignores this file.

**Why fixed shapes for these four and not for everything.** A recurring update is read by somebody scanning for a change, not reading for the first time. A shape that moves every week makes them read the whole message to find out whether anything moved. The house format decides how a message LOOKS; this file decides what a recurring one CONTAINS, so the reader knows where to look before they start.

**Four producers.** Three of them post to the workspace's machine feed, resolved live by name at write time. The fourth, `audit`, posts to the client's Slack Connect channel, so the double approval of [[.claude/skills/slack/SKILL.md]] stop 1 and stop 6 applies to it in full. A pull request is not one of them: where the GitHub app is installed it posts each pull request by itself. Other channels come later, when the shapes have been used enough to have earned an opinion.

**The criterion a fifth producer has to pass**, stated so the list does not grow by intuition: it produces something somebody OTHER than the operator must know or approve, and today that thing dies in the chat. `distil/voice` fails it, because a voice rule belongs to one person. `session-end` fails it, because a session is not an event for anybody else. `outreach` and `write/post` fail it, because a draft is not an outcome.

**The labels below are written in English and posted in the channel's language**, the `Language` row of the house format. No shape carries a table: each row is a labelled line.

---

## 1. THE PLAN, from `project-builder`

**It asks for something.** The whole message exists to get a yes or a no, so the ask is the last line and nothing sits under it.

```
🗂️ {project name}

{One line: which todo this came from, and since when it has been open.}

*Why now*: {the forcing thing. No forcing thing, no project}
*What it produces*: {the artifact, named}
*Done when*: {the definition of done, checkable}
*First task*: {the one that unblocks the rest}

📌 {The rule or the decision this project rests on, one sentence.}

📁 `12-workspace/02-projects/{slug}/`
✅ Do you approve the plan? If yes, I write it. If not, tell me what changes.
```

**The two lines that carry the weight.** `Why now` refuses a project with no forcing event, which is what stops a todo list becoming a project list. `Done when` is checkable or the project has no end, and a project with no end is a workstream and belongs on the desk instead.

**Never in this one:** a task breakdown. The plan is approved first and decomposed after, or the reader is approving an estimate rather than a direction.

---

## 2. THE CALL, from `process-call`

**It reports, it never asks.** Somebody else in the room already knows what was said; this message says what the brain now holds because of it.

```
📞 {counterpart} , {call type}

{One line: what this call was for.}

*Outcome*: {what moved, in their words where possible}
*Next step*: {who owes what, by when. `/` when nothing was agreed}
*Account*: {what changed on the account: stage, a buy role, a new fact}

> {The one sentence from the call worth keeping. Verbatim, theirs.}

📄 `09-sources/call-summaries/{YYYY-MM}/{file}`
⚠️ {only when something is unresolved and somebody has to pick it up}
```

**The quote is the operative line and not the dramatic one.** The sentence that ANSWERS a proposal beats the one that narrates a history.

**`/` when nothing was agreed**, which is the gap sentinel: it says somebody looked and there was nothing, and it reads differently from a line left blank.

**Never in this one:** the whole summary. The file is one click away and a paste of it trains the reader to skip the message.

---

## 3. THE HEALTH, from `brain-lint`

**It reports a trend, not a number.** A finding count alone says nothing: twelve findings is good news after twenty and bad news after four.

```
🩺 Brain check , {YYYY-MM-DD}

{N} findings over {M} checks. {"Last week: X." when a previous run exists.}

{check}: {count}, since {the date it first appeared}
{check}: {count}, since {the date it first appeared}

📌 {What to fix first, and why that one.}

🔧 `python3 .claude/skills/brain-lint/scripts/lint.py`
⚠️ {only when a finding is a rule collision rather than debt, which is not fixed by fixing the file}
```

**`since` is the part that makes this worth posting.** A finding that appeared this week is a regression from work just done. A finding that has been there for a month is a decision nobody has taken, and the two need different answers.

**Clean is still posted**, one line. A health check that only speaks when something is wrong is a check nobody can tell apart from a check that stopped running.

---

## 4. THE AUDIT REPORT, from `audit`

Shape name `crm-audit-report`. **It hands over a result and asks for answers.** The client reads the report once and then answers the numbered questions, so the questions are the last thing before the offer of a call. Target: the client's Slack Connect channel, room register, double approval. Its two parts are posted in this order.

**Part 1, the canvas.** The body is the audit report that `audit`, variant `crm`, stop 6 wrote at `05-projects/complete-your-brain/03-artifacts/{date}-crm-audit-report.md`, unchanged. It is a long report of six sections of bulleted findings, which is why it is a canvas and not message text. The canvas keeps `mirrors:` with the surface, the URL, the sync date and the hash of the body only.

**Part 2, the message.** Built from the verdict file `09-sources/research/{YYYY-MM-DD}-win-loss-cohort.md` written by `win-loss/cohort`. Every count is copied from that file and none is retyped from memory: N and M are the `Confirmed` and `Contradicted` figures of its count line.

```
{Greeting naming the moment, one line.}

:page_facing_up: {One line: the audit of the CRM is in the canvas, with the snapshot date and the number of records read.} {Canvas link}

:white_check_mark: {N, from the count line} of the claims we started from hold up in your data.
- {The claim, in the client's terms.} {Count and denominator.}
  {Context for a reader who has never seen the brain: the segments it names and where their bounds sit.}

:question: {M, from the count line} points we prefer to ask rather than assume:
1. {The claim, and the two counts it sits between, as a question.}
2. {...}

:telephone_receiver: A short call to align on these would settle them faster than writing. {Two or three slots.}

{Close.}
```

**The confirmations come first and the questions second**, because the reader needs to know what the brain now rests on before being asked what it must not hold. Each confirmation carries its own context: a count with no segment bounds is a number the client cannot check.

**The contradictions are numbered questions.** The client answers by number, and nothing imprecise enters the brain while a question is open. The wording comes from the verdict file, which lists each contradiction as a question for the client.

**Never in this one:** a table in the message body, a verdict on the client's CRM practice, or a claim the verdict file marked untested presented as confirmed. An untested claim is not listed.

**A connector that cannot post to a Connect conversation** leaves the text as a draft for the operator to send. Stop 7 then waits for the permalink before it writes the artifact.

---

## What a template may not do

- **Invent a line.** A label with no material carries `/` and the line stays, so the reader can see the gap.
- **Grow.** A template that gains a line every month becomes the thing it replaced. A new line needs a producer asking for it and a reason written here.
- **Carry a series counter.** Banned by the house format, and the reason is in the skill: a counter promises a cadence and the gap shows the day it slips.

## References

- The house format and the gates: [[.claude/skills/slack/SKILL.md]]
- The verdict file shape 4 copies its counts from: [[.claude/skills/win-loss/variants/cohort.md]]
- The audit report shape 4 posts as a canvas: [[.claude/skills/audit/SKILL.md]]
