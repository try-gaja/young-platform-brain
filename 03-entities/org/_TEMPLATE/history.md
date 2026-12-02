---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: YYYY-MM-DD
tags: [entity, history]
related: []
---

# History

Append-only, newest first. One line per event or per fact learned. Every entry here also writes a line in the root [[log.md]].

Format: `- YYYY-MM-DD [type] what happened. | src: <pointer>`, optionally ` | deal: {slug}` to filter one deal out of the account. The shape is section 5 of [[02-wiki/04-revenue-operations/01-context/01-data-model/entity-record.md]], and `brain-lint` reads it to check that the rows are in order.

The date is absolute, always `YYYY-MM-DD`, never a relative count ("day N", "3 weeks in"): [[.claude/rules/knowledge-format.md]] section 7. Delivery-mechanics detail (tooling choices, data-model versions, internal specs) belongs in `04-customers/{slug}/management/history.md`, never here: this timeline is the account relationship, not what we built for it.

## The six types

Two questions decide the type: **who acted**, and **in which tense**. A `[fact]` is the one row where nobody acted: it is true of them, dated the day we learned it.

| Type | Who acted | Tense | The question | Examples |
|---|---|---|---|---|
| `[signal]` | the world, or them, without us | past | what happened to them | funding round, a hire, an open role posted, a tech change, a reorg, a post, a launch, a competitor appearing |
| `[action]` | us | past | what we did | email sent, call held, proposal sent, demo run, content aimed at them, follow-up |
| `[feedback]` | them, reacting to us | past | what they told us | an objection raised, a question asked, a preference stated, a complaint, "send me the one-pager", the reason they went quiet |
| `[outcome]` | the world, as a result | past | what came of it | reply or silence, meeting booked, stage moved, deal won or lost, licences from 10 to 100, churn, referral |
| `[decision]` | someone, deliberately | **binds the future** | what was resolved, and who it obliges | hold this vertical, multithread to the CFO early because he blocked deals before, discount at 15%, choose NOT to pursue, they commit to a QBR on 15 Sep |
| `[fact]` | nobody, it is true of them | present, dated when we learned it | what is true about them | their sales system is a spreadsheet, a licence costs 25k a year, founded in 2018, 40 people |

## The six rules that keep it clean

1. **Feedback tells you what they THINK, outcome tells you what HAPPENED.** "Too expensive" is feedback. "They went quiet" is an outcome. "Too expensive, we are going with X" is one line of each.
2. **Decision is the only type that can look forward.** The other five are about the past or the present. A decision carries an obligation, which is why a commitment is a decision with a date. "We decided NOT to act" is a decision and it is logged with its reason.
3. **Changed what we KNOW, or changed what we DO?** What we know is signal, feedback or fact. What we do from now on is a decision. "They put us second in the shortlist" changed what we know. "So we escalate to the CFO" changed what we do.
4. **Engagement is an outcome, never a signal.** The test: `[signal]` is what would have happened **even if we did not exist**. A reaction, a comment or a reply to our post, our email or our sequence is caused by an action of ours, so it is an `[outcome]`. Their activity under somebody else's post is a `[signal]`, because it would have happened anyway. Inbound out of the blue is still an `[outcome]`. When the engagement carries words that say what they think, those words are a second line and rule 1 splits them, `[outcome]` for the act and `[feedback]` for the content.
5. **A reaction with no words is a COUNT, not an event.** It is state, and the section below refuses state: it belongs to the post record. A comment with words IS an event and earns its line, because it carries the quote. A single post can carry thirty comments, and thirty counters in a timeline bury the one comment that said something: **stack the quotes, never the counters.**
6. **A fact has no event behind it; a signal does.** "They raised a seed round" happened on a date, so it is a `[signal]`. "They have 40 people" is a state of them, so it is a `[fact]`, dated the day we read it and pointing at where. A change on their board is a `[signal]` and is never written a second time as a fact. When a newer fact contradicts an older one, the newer row is added, the old one stays, and Summary on `{slug}.md` is rewritten from the newer. What they tell us about themselves, their stack, team, process, numbers or plans, is a `[fact]` whose `src:` is the call; what they tell us about us or our offer is `[feedback]`.

**Before a `[fact]` row, four questions in order:**

1. Did it happen on a date? Then it is an event, one of the other five.
2. Did we deduce it? Then it leaves history: a `[HYPOTHESIS]` in § Summary when a reader needs it, nowhere otherwise.
3. Is it about one person? A role goes to `org-chart.md`, a judgment of how they think is a deduction.
4. Does another row say it already? Then it is not written.

## What does NOT belong here

- **State**: stage, owner, next step, what we wait for. The CRM is the system of record for state; `{slug}.md` § State mirrors it for reading.
- **Inference**: a risk we deduced is neither an event nor a fact. It lives as a claim in § Summary or § State of `{slug}.md`, marked `[HYPOTHESIS]`, whose ground carries the weight of the evidence it rests on and never a band of its own: the four bands are 1.0, 0.9, 0.75 and 0.55, [[.claude/rules/knowledge-format.md]] section 4. It rises or dies when an outcome lands.
- **Anything that will be false next week.** A durable line either stays true or carries the date that keeps it true.

A deal is not a seventh type: it decomposes into typed lines, filtered by the optional `deal:` tag, so the account stays the centre.
