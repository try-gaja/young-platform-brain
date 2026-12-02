---
status: emergent
scope: company
description: "What a timeline row is, and where it goes"
last-reviewed: 2026-11-25
tags: [revops]
related: []
---

# Entity record

What may be written into `03-entities/`, by whom, in what shape, and what never enters. Every skill that writes an entity conforms to this page, and `sync`, variant `entity`, is the one that executes it.

The homes, the clusters and the State rules are not restated here: they live in [[03-entities/CLAUDE.md]] and in the two templates. This page owns one question, **what a single line may say and where it goes**.

## 1. Why one page owns this

Several writers touch the entity layer: the skill that processes calls, the ones that research an account or enrich a person, and every person working an account by hand. The roster only grows.

One logic held in several places is how a layer fills with unusable material the moment more than one person uses it. The types are rarely the problem. The absence of a contract a writer opens at write time is.

## 2. Where a line goes

**One event, one row, on the page it belongs to.** The test: if the person left the company tomorrow, would the event follow them?

- **Yes**: the row goes on their person page. A lunch, a comment on your post, a message between two people.
- **No**: the row goes on the account's `history.md` and names the person. A proposal, a call with their team, a deal that moves.

**Somebody who will never have an account is their own counterpart.** An advisor, an investor, a candidate, a contact in your network: every event is theirs and stays theirs.

## 3. The six types

Two questions decide, always in this order: **who acted**, and **in which tense**. The sixth, `[fact]`, is the row where nobody acted.

| Type | Who acted | Tense | The question | The test |
|---|---|---|---|---|
| `[signal]` | the world, or them, without you | past | what happened to them | it would have happened **even if you did not exist** |
| `[action]` | you | past | what you did | the subject of the sentence is you |
| `[feedback]` | them, reacting to you | past | what they told you | it says what they **think** |
| `[outcome]` | the world, as a result | past | what came of it | it says what **happened** |
| `[decision]` | someone, deliberately | binds the future | what was resolved, and who it obliges | it names who is obliged |
| `[fact]` | nobody | present, dated when you learned it | what is true about them | no event stands behind it |

### `[signal]`, what happened to them

The signal families are defined once in [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]] and are not restated here. Read as timeline rows they look like this:

```
- YYYY-MM-DD [signal] A new head of a function hired from outside, inside their first ninety days.
- YYYY-MM-DD [signal] A seed round announced, with a sales role posted the same month.
- YYYY-MM-DD [signal] The founder writes publicly about their go-to-market problem.
- YYYY-MM-DD [signal] They comment under a competitor's post.
```

**The failure this type has**: anything YOU did filed as a signal because it is about them.

```
WRONG:  - YYYY-MM-DD [signal] Desk research run on them before the first message.
RIGHT:  - YYYY-MM-DD [action] Desk research run on them before the first message.

WRONG:  - YYYY-MM-DD [signal] We reached out and nobody answered.
RIGHT:  - YYYY-MM-DD [action] First message sent to the head of sales. | src: ...
        - YYYY-MM-DD [outcome] Nobody answered.
```

### `[action]`, what you did

Email sent with its subject, call held, demo run, proposal sent, desk research performed, a comment left under their post, a message sent on LinkedIn. If you are the subject of the sentence it is an action, whoever it is aimed at.

### `[feedback]`, what they told you

An objection raised, a question asked, a preference stated, a complaint, "send me the one-pager", the reason they went quiet, and **anything they tell you about their own internal process**, a deadline they set themselves included.

### `[outcome]`, what came of it

A reply or a silence, a meeting booked, a stage moved, a deal won or lost, licences from 10 to 100, churn, a referral. **And every first-party engagement with what you put out**: a comment or a like on your post, a guide downloaded, a registration to your event, a reply to a sequence.

`[signal]` and `[outcome]` are separated by the test above: their activity under somebody else's post would have happened anyway, so it is a signal. Their activity under yours is caused by you, so it is an outcome.

**A reaction with no words is a COUNT, not an event.** It belongs to the post record. A comment with words IS an event, because it carries the quote.

### `[decision]`, what was resolved

```
- YYYY-MM-DD [decision] Discount held at 15 per cent, and the next call starts from that floor.
- YYYY-MM-DD [decision] Do NOT pursue: the account is out of the segment and nobody follows up.
- YYYY-MM-DD [decision] Re-contact in ninety days, nothing before.
- YYYY-MM-DD [decision] Open a partnership conversation rather than a sales one.
```

**Not acting is a decision** and it is written with its reason. A decision with no reason is a note.

**What they undertake is a `[decision]` that names them as the one obliged. What they tell you about their own timeline is `[feedback]`.** One mixed row splits into three, all on the account by section 2:

```
BEFORE: - YYYY-MM-DD [decision] The contract goes out, a one-pager goes to their CEO, and they answer by Monday.

AFTER:  - YYYY-MM-DD [decision] We send the contract today.
        - YYYY-MM-DD [feedback] They answer internally by Monday, after the one-pager reaches their CEO.
        - YYYY-MM-DD [decision] Their champion prepares the one-page summary for the CEO.
```

### `[fact]`, what is true about them

Their sales system, their price, their headcount, who backs them, how they buy.

```
- YYYY-MM-DD [fact] Their sales system is a spreadsheet, with five deal stages. | src: <the call>
- YYYY-MM-DD [fact] A licence costs 25 thousand euro a year. | src: <the call>
```

**A change is a `[signal]`, the state it leaves is a `[fact]`, and one change is never written twice.** A board member leaving is a signal row and never a fact row as well. A newer fact that contradicts an older one is a new row, and § Summary of the account page is rewritten from it.

**Before a `[fact]` row, four questions in order:**

1. Did it happen on a date? Then it is an event, one of the other five.
2. Did you deduce it? Then it leaves the timeline: a `[HYPOTHESIS]` in § Summary when a reader needs it, nowhere otherwise.
3. Is it about one person? A role goes to `org-chart.md`, a judgment of how they think is a deduction.
4. Does another row say it already? Then it is not written.

## 4. The person page

One file, four sections: § Summary, § Anchors, § State, § History, from [[03-entities/people/_TEMPLATE/README.md]]. § History takes the six types of section 3 in the line of section 5, and section 2 decides which rows are the person's.

**Buying authority stays out of the rows.** Decision maker, champion, gatekeeper and user are state, edited in place on the account's `org-chart.md`.

## 5. The line

```
- YYYY-MM-DD [kind] Text. | src: <pointer>
- YYYY-MM-DD [kind] Text. | src: <pointer> | deal: {slug}
```

Date first, absolute, `YYYY-MM-DD`, never a relative count. A partial date is legal, `2026-07` or `2024`, when the day is not known. Newest first.

`| deal: {slug}` is written only when the account carries more than one live opportunity, so one deal can be read out of the account without splitting the account.

### `src:`, and the class that has no id

**Every row carries one.** A row with no pointer is a claim with no way back to what produced it.

| Class | Shape | Reopenable by |
|---|---|---|
| call | the recording or transcript id | anyone with the tool |
| email | the message id | anyone with the mailbox |
| repo evidence | a wiki-link to the call summary or the document | anyone |
| CRM | the record id | anyone with the tool |
| public | the URL | anyone |
| **relayed** | the channel, the person and the date | **the person who wrote it, only** |

The last row is honest rather than complete. A message on a channel you hold no identifier for cannot be resolved by a machine, and naming the channel, the person and the date is the most a reader gets. Write it that way instead of dressing it as an id.

**Never retrofit a pointer onto an old row.** A pointer nobody can open is worse than an honest absence.

## 6. What never enters

- **State.** Where you stand and what you wait for live in § State, rewritten in place. Stage, owner and every other CRM field stay in the CRM.
- **Inference presented as fact.** A deduced risk is a claim marked `[HYPOTHESIS]`, never a timeline row.
- **Anything that will be false next week.** A durable line either stays true or carries the date that keeps it true.
- **Judgment inherited from a CRM you no longer run.** Segment labels, scores and tiers assigned under an old model are dropped, never filed as history.
- **Silence read as absence.** An account with no recorded touch is an UNRECORDED one, and an empty log proves nothing about what happened.
- **A person as a roster entry**, in a `[fact]` row or anywhere on the account page. The roster is `org-chart.md`, and a name filed as a fact goes stale the day they change job.

## 7. The org chart carries the links

A roster line naming a person **who has a page** carries the wiki-link to it. A person with no page stays prose, because the notability gate decides who gets a page and a roster line never creates one. The `## Former` section records who has left.

## 8. What is checked

| What | Where |
|---|---|
| newest-first order of the rows | `brain-lint` check `entity-timeline-order` |
| row shape, the six kinds and the `src:` pointer | `brain-lint` check `entity-row-shape` |
| the type is the RIGHT one | nothing can check it: a regex reads a string, never a judgment |

The last row is the reason this page exists. A row can be perfectly shaped and carry the wrong type, and only a writer who opened this page at write time chooses the right one.

## Related documents

- [[03-entities/CLAUDE.md]], the homes, the clusters, the anchors and the State rules
- [[03-entities/org/_TEMPLATE/README.md]], the account page and its three files
- [[03-entities/people/_TEMPLATE/README.md]], the person page and its sections
- [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]], the signal families
- [[02-wiki/04-revenue-operations/01-context/01-data-model/data-model.md]], what the CRM records and the boundary with the brain
- [[.claude/rules/knowledge-format.md]], the ground fields and the `/` sentinel
