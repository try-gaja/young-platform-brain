---
status: emergent
scope: company
description: "The four alert shapes, one per detected event"
last-reviewed: 2026-11-22
tags: [skills, contract]
related: []
---

# The alert templates

**The reader of this document is a skill.** [[.claude/skills/slack/SKILL.md]] loads it at stop 4 when the variant is `alert`, and fills the shape instead of composing one.

**Why an alert has a fixed shape and a one-off update does not.** An alert is produced by a DETECTOR and read by somebody deciding in ten seconds whether to act. There is nobody in the loop to compose it, so the shape is the whole design: what fired, on whom, how sure we are, and the one thing to do next.

**The template comes before the routine that fires it.** Writing the template first is what lets a routine be a trigger plus a payload rather than a trigger plus a copywriter. The labels are written in English and posted in the channel's language, and no shape carries a table: each row is a labelled line.

## The rule every alert obeys, and it is what separates them from an update

| Rule | Why |
|---|---|
| **The detector is named, with the date it fired** | an alert with no provenance is a rumour with an emoji |
| **Confidence is stated, never implied** | a detector that is sometimes wrong is useful; one that hides when it is guessing is not |
| **One action, and it is the last line** | an alert offering three options is a meeting invitation |
| **It never diagnoses** | what the signal MEANS is `research`, variant `signal`, and the alert links to it rather than guessing |
| **Silence is a result** | a detector that only speaks when it fires cannot be told apart from one that stopped running. The cadence row of the routine's spec says how it reports a quiet period |

---

## 1. EXTERNAL SIGNAL, from the signal detector

**It reports that something moved, and it refuses to say what it means.**

```
📡 {company} , {signal in four words}

{One line: what moved, and where it was seen.}

*Pattern*: {the pattern of the signal taxonomy it belongs to}
*Source*: {the surface it was found on, with its date}
*Second signal*: {the other signal in a different system, or `/` when there is none}
*Account*: {the verdict and the segment on the record, or `never qualified`}

💡 {Why this account and not the other forty the same query returned.}

📂 `03-entities/org/{slug}/`
✅ {one action: weigh it, or leave it}
```

**`Second signal` is the line that decides whether anybody should care**, and `/` is the honest and frequent answer. A lone commodity signal is what every competitor running the same query already has.

**Never in this one:** a diagnosis, a suggested message, or a reason to write today. Those are earned by `research` and by `outreach`, in that order.

---

## 2. ENGAGEMENT, from the LinkedIn engagement routine

**It reports a person acting, and the person is the unit.**

```
👋 {person} , {company}

{One line: what they did, on what, when.}

*Role*: {their role on the buying committee, or `[VERIFY]`}
*Thread*: {where the conversation stands, or `never contacted`}
*Last touch*: {the date, or `/`}

💡 {The one thing about the timing that makes this worth a touch now rather than next week.}

📂 `03-entities/people/{cluster}/{slug}.md`
✅ {one action: the variant of `outreach` this opens, or nothing}
```

**`Last touch` is what stops the third ping.** A person engaging inside a thread we already have open is not a new opportunity, and the alert says so rather than presenting it as one.

---

## 3. INBOUND, from the inbox and form watchers

**It is the only alert with a clock on it**, and the clock is the point.

```
📥 {company} , inbound request

{One line: what they asked for, in THEIR words, quoted.}

*Channel*: {form · reply · DM · intro · email}
*Gate*: {the verdict on the record, or `never qualified`}
*Known*: {what we already hold on them, or `nothing`}

💡 {The one thing to establish in the answer.}

📂 `12-workspace/01-workstreams/gtm/02-prospecting/accounts/{slug}/`
✅ answer within {the window the channel implies}
```

**The quote is theirs and it is not paraphrased.** What they asked for, in their vocabulary, is the only primary source about intent this company ever gets for free.

---

## 4. DEAL, from the pipeline watcher

**It reports a deal whose state and whose calendar disagree.**

```
💰 {company} , {stage}

{One line: what the pipeline says and what the calendar says.}

*Stage*: {the CRM stage, with the event it waits for}
*Calendar*: {the event actually booked, or `none`}
*Last activity*: {the date}
*Forecast*: {the category on the record}

💡 {What the gap between the two means for the forecast, stated as a fact and never as a judgment.}

📂 `12-workspace/01-workstreams/gtm/03-pipeline/{slug}/`
✅ {one action: book it, move the stage, or close it}
```

**A stage the calendar does not support is the finding**, the same check [[.claude/skills/pipeline-review/SKILL.md]] runs, with the event each stage waits for read from [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]]. This alert is that check running on one deal instead of on the whole board.

---

## What an alert template may not do

- **Invent a line.** A label with no material carries `/` and the line stays, so the reader can see the gap.
- **Diagnose.** Every one of the four links to the page where the reading belongs and stops.
- **Offer more than one action.** Two actions means the detector did not decide, and deciding is what it is for.
- **Grow.** A fifth template needs a detector that exists and a reason written here.

## References

- The house format every message obeys, alert or update: [[.claude/skills/slack/SKILL.md]]
- The recurring update shapes, the other variant: [[.claude/skills/slack/variants/update.md]]
- The signal patterns: [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]]
- The roles of the buying committee: [[01-foundations/02-audience/03-archetypes/buying-committee.md]]
- The stage check this alert runs on one deal: [[.claude/skills/pipeline-review/SKILL.md]]
- Where a signal is weighed rather than announced: [[.claude/skills/research/SKILL.md]]
