---
status: emergent
scope: company
description: "The questions call-mining asks the calls of a run"
last-reviewed: 2026-12-02
tags: [skills, learning]
related: []
---

# The questions, and what each one feeds

Read by [[.claude/skills/call-mining/SKILL.md]] at its stop 2. **They run in order and each one is asked with the previous answers in hand**, because the themes only separate from the noise once both sides of the house have been read.

Every question is asked of the calls, never of the operator. The calls are the run's, stop 0 of [[.claude/skills/call-mining/SKILL.md]]: the week's calls not mined yet, the back catalogue chosen at K1 of [[05-projects/complete-your-brain/02-tickets/04-your-calls.md]], or one call. Prospects and customers are resolved from the type of each call, never guessed.

## The questions

| # | Ask the corpus | Lands in | Feeds |
|---|---|---|---|
| 1 | Look at all the calls with prospects in this run. What features, capabilities or value adds seem to be resonating most? | `06-learning/voice-of-the-market/voice-of-customer/` | [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]], The result in their words; [[02-wiki/01-product-marketing/01-context/01-messaging/selling-propositions.md]]; question 3 |
| 2 | Now look at the calls with existing customers. What are the top value drivers in those conversations? What do they say about what keeps them, and where has anyone gone quiet or asked for less? | `06-learning/voice-of-the-market/voice-of-customer/` | the churn and expansion signals the customer success door plans in its health and renewal folders, [[02-wiki/05-customer-success/README.md]]: no page there yet, so the lines wait in the month file until one is born |
| 3 | Pull it all together. What rhymes across everybody? What syncs up between new-business and existing-customer conversations to reveal the core themes? | `06-learning/voice-of-the-market/voice-of-customer/`, each line under its theme | the four themes of [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]], counted there by `distil`; the one sentence underneath the offer |
| 4 | Now map these value drivers to pain points. What do customers ask, or what do they reveal they are struggling with, on top of which we deliver these value drivers? Give me the top five pains, then map the value drivers onto them. | `06-learning/voice-of-the-market/voice-of-customer/` | The problem in their words of [[02-wiki/01-product-marketing/01-context/01-messaging/voice-of-customer.md]], and the pages the step 1 report left empty |
| 5 | Give me examples where we moved the needle on a metric. What objective measures of value, specific numbers, percentages or benchmarks, have customers or prospects told us about? | `06-learning/voice-of-the-market/voice-of-customer/` | the proof behind every claim |
| 6 | Based on the problems they had, the context they were in when they first engaged, and the moments that made them move: what observable signals indicate a company is approaching the point where they would be receptive? For each one, how would somebody spot it from outside? | `06-learning/triggers/buying/` | [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]], [[02-wiki/01-product-marketing/01-context/01-messaging/buyer-journey.md]] |
| 7 | What did they push back on, in their own words? What did we answer, and what happened next in the call and in the deal? | `06-learning/voice-of-the-market/objections/` | [[02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md]], [[02-wiki/03-sales-enablement/01-context/02-scripts/objection-answers.md]], the journey |
| 8 | What did they say they would do instead of buying from us? Separate the ones with a name from doing nothing, and say on what they were comparing. | `06-learning/competition/competition-encountered/` | [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]], the journey |
| 9 | Now look at the calls with existing customers again. What did they ask the product to do that it does not do, and where did they get stuck? Who asked, and what were they trying to get done? | `06-learning/product/feature-requests/` | no wiki page: the kinds table of [[06-learning/CLAUDE.md]] gives this kind none, so the lines stay in the month file for whoever plans the product |
| 10 | Back catalogue only. Using everything above, draft two outbound sequences of four messages each, one anchored to a different signal from question 6. Message 1: an observation tied to that signal plus one open question, no pitch, two to three sentences. Message 2: the operational problem the signal creates, with a metric and an example from question 5, and no product. Message 3: a second signal from question 6 that also fits, ending on a question. Message 4: one or two sentences worth acting on even with no reply. No email over 70 words or 340 characters, a DM 30 to 40 percent shorter, no feature lists, no adjectives like powerful or AI-driven, no exclamation marks. Every message stands alone. | the run's report, never a learning file: a draft is not something a buyer said | [[02-wiki/02-demand-generation/01-context/03-outbound/email-frameworks.md]], [[02-wiki/02-demand-generation/01-context/03-outbound/dm-frameworks.md]], and through them the outreach skills |

**Question 10 is the only one that WRITES rather than extracts, and it is the operator's, not the skill's.** It runs on the back catalogue only: two sequences drafted from the calls of one week would rest on too few companies. The first nine ask the calls what is there. This one composes, so the operator's taste and their company's context decide the final wording and the skill assists. It is question 7 of Swan's Outbound Messaging Development Guide, which questions 1 to 6 already follow one for one.

**What it lands is a framework of this market, added to the shipped list.** The two sequences travel in the evidence file of the run and enter [[02-wiki/02-demand-generation/01-context/03-outbound/email-frameworks.md]] and [[02-wiki/02-demand-generation/01-context/03-outbound/dm-frameworks.md]] as candidates, written by `brain-fill` as [[.claude/skills/brain-fill/prompts/outreach-specialist.md]] says, and the outreach skills read them there, [[.claude/skills/outreach/SKILL.md]] first. The calls never feed [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md]] or [[02-wiki/02-demand-generation/01-context/03-outbound/our-best-dms.md]]: those hold only messages the team already sent that got a reply, read from its mailbox and its LinkedIn data archive.

## Which calls each question reads

The type is the one `process-call` gave the call, read from its summary, or the one stop 1 resolved. What a type does not answer is never asked of it.

| Call type | Questions | Why |
|---|---|---|
| `prospect` | 1, 3 to 8 | the buyer before they sign: the objections, the words, the trigger and the alternative are all theirs to give |
| `client` | 2 to 6, 8, 9 | a live client saying what the product is for is the best voice of customer there is. Question 7 is off: delivery friction from somebody who already bought is no resistance to buying, and counting it would corrupt the objections, whose only value is what prospects say before they sign |
| `research` | 1, 3, 4, 8 | the words are the whole product of an interview; the subject buys nothing, so no objection and no request |
| `investor`, `advisor`, `networking`, `vendor`, `hiring` | 8 | only what they said about the alternatives and the market, the call's `## Market read`. None of them buys the product |
| `internal` | none | no counterpart said anything a buyer says |

## What each answer owes, and the two that are not optional

1. **The organisation and the role on every line.** A line that names neither cannot be resolved to a company, so it can never be counted and can never be promoted. It is the field that turns a note into evidence.
2. **A verbatim quote per line**, in the speaker's own language, never translated and never tidied. The paraphrase goes outside the quote marks.
3. **The pointer back**, the transcript id and the date, so the line can be reopened.
4. **The era**, where the corpus spans a change in what the company sells. An objection about an offer that no longer exists is history and says nothing about the offer on sale today.

## The two that fail in a predictable way, and what to do about it

**Question 7, the answer column.** It cannot be read off the objection: it needs the next several minutes of our own speech, and then the rest of the call. In a majority of rows the honest entry is `not answered`. **That is the deliverable and not a gap.** A run that reports every objection with a tidy answer beside it has invented the answers.

**Question 1 and 3, our own words coming back.** Roughly a third of the sentences that look like the buyer articulating value are our phrasing repeated. If the sentence contains `as you said`, `come dicevi` or repeats our noun phrase, it is ours: record it as adopted, with who adopted it, or drop it.

## What is NOT fixed

Beyond the ten, on the back catalogue only, the run asks whatever the step 1 report says is still missing and marked as coming from the calls. Those questions are built from the target pages the same way [[.claude/skills/scout/SKILL.md]] builds its checklist: open the page, take its `What this page is for` block and its section headings, and ask the corpus for exactly that.
