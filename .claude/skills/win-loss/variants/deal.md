---
status: emergent
scope: company
description: "Deal variant: one read per closed deal, six questions"
last-reviewed: 2026-11-22
tags: [skills, learning, revops]
related: []
---

# win-loss, variant deal

The run on closed deals read one by one, from the connected CRM or from an export. The shared path, the verdict rules and the boundary are in [[.claude/skills/win-loss/SKILL.md]].

### Stop 1, the corpus and its honesty

Take what the request names: one deal at its close, as stop 5 of the deal chain hands it, or the last `[N]` closed deals, won and lost, `N` defaulting to 30. From the CRM where it is connected, from the export where it is not. Each deal needs: the outcome, the close date, the stage it died in for a loss, the amount, the lost reason where the field exists, the source, and the segment or industry of the account. The field names are the ones [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] gives them.

A deal named that matches two records, or none: `STOP: ambiguous deal`, both named or the search shown.

**Report the corpus before reading it**, and report what is missing rather than working around it: how many won, how many lost, the date range, and which fields are absent. A corpus with no lost reason answers four of the six questions and the report says so. A gap found is a dated line under `## Learnings` of the memory, so the next run does not rediscover it.

### Stop 2, one read per deal

For each deal, look first: a read of this deal already in `06-learning/win-loss/win-reasons/` or `loss-reasons/` is `STOP: duplicate read` for that deal, shown and not written again.

Otherwise open what the brain holds on it: the account's `history.md` under `03-entities/org/{slug}/`, the call summaries of the account in `09-sources/call-summaries/`, and the CRM fields of stop 1. Then write the read, dated by the close, filed by the outcome:

    06-learning/win-loss/win-reasons/YYYY-MM-DD-{account}.md
    06-learning/win-loss/loss-reasons/YYYY-MM-DD-{account}.md

    ---
    status: emergent
    scope: company
    description: "Won|Lost: {account}, YYYY-MM-DD"
    last-reviewed: YYYY-MM-DD
    tags: [learning]
    related: []
    ---

    # {Account}, {deal}, won|lost on YYYY-MM-DD

    - Why, in the buyer's words where a call holds them, quoted, else the lost reason as the CRM holds it. | source: <the call summary or crm:<deal id>>
    - The stage it died in, and how long it sat there, for a loss. | source: ...
    - How it was sourced, and the segment of the account. | source: ...
    - What was true early that, in hindsight, said how it would end. | source: ...

**Every line names the deal it came from**, by the name the CRM holds it under, and carries its `source:`, because a line that names no organisation can never be counted toward a second one. A reason read from a call that never happened is not written: a gap is `/`.

### Stop 3, the six questions, in order, ten closed deals or more

Under ten in the corpus: `STOP: corpus too small` with the count, the reads of stop 2 stand, and the run ends at stop 5. Otherwise each question builds on the one before it, the same discipline as [[.claude/skills/call-mining/schemas/questions.md]].

| # | Ask the corpus | Tests |
|---|---|---|
| 1 | Which segments and industries appear among the wins, and which among the losses? At what rate each? | [[01-foundations/02-audience/01-icp/icp.md]] |
| 2 | Where does a lost deal die? Which stage, and how long did it sit there before it did? | [[02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md]] |
| 3 | What do the lost reasons say, grouped? Separate the ones that name a competitor from price, from timing, from no decision at all | [[01-foundations/02-audience/01-icp/exclusion-rules.md]], [[02-wiki/01-product-marketing/01-context/04-competitive/alternatives.md]] |
| 4 | How was each won deal sourced, and does the mix differ from the losses? | [[02-wiki/02-demand-generation/01-context/01-motion/prospect-experience.md]] |
| 5 | In hindsight, what was true early about the wins that was not true about the losses? | [[02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md]] |
| 6 | For each pattern above, what is the transferable criterion? A win gives a lookalike to hunt, a loss gives a disqualifier to screen earlier | [[02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md]] |

**Every answer carries its count and its denominator.** "Four of seven losses in manufacturing" is a finding; "manufacturing tends to lose" is a sentence.

### Stop 4, the verdicts

For each page in the `Tests` column, open what it currently says and give ONE verdict, as the shared path defines them: confirmed, contradicted or untested. A page still a skeleton is `untested`, and the verdict names it as the page that would let the corpus test something.

Write `09-sources/research/{YYYY-MM-DD}-win-loss-deal.md`, `status: emergent`, per [[09-sources/CLAUDE.md]], its row in [[09-sources/research/register.md]]: an opening paragraph naming the corpus, the count line `Confirmed: N. Contradicted: M. Untested: K.`, the contradictions first, then the six answers and the remaining verdicts. Every line names the deals it rests on.

### Stop 5, the report

Show the operator: the corpus and its gaps, the reads written with their paths, then, when the corpus reached ten, the six answers with their counts and the verdicts grouped as contradicted, confirmed and untested. Lead with the contradictions, because a confirmation changes nothing today and a contradiction changes what the next list is built from.
