---
status: emergent
scope: company
description: "Cohort variant: every closed deal, from the audit tables"
last-reviewed: 2026-11-22
tags: [skills, learning, revops]
related: []
---

# win-loss, variant cohort

The run over every closed deal of the sales pipeline at once. It reads the tables the audit wrote and the brain's claim pages, and tests each claim once. The tables hold counts and no single deal, so this variant files no per-deal read in `06-learning/win-loss/`: that is the `deal` variant. The shared path, the verdict rules and the boundary are in [[.claude/skills/win-loss/SKILL.md]].

### Stop 1, the input and the small-corpus gate

Open `derived/tables.json` in the snapshot folder that `scope.json` names, the output of `tables.build` in [[.claude/skills/audit/variants/crm.md]], stop 5. Open `derived/winloss.json` beside it for the company counts, the source field, the lost reasons and the corpus close dates. Read these keys of `tables.json`, each a table of `{"won", "lost"}` counts:

| Key | Answers | Question |
|---|---|---|
| `by_industry`, `by_size_band`, `by_country`, `by_offer`, `size_by_offer` | which segments win and lose | 1 |
| `stages`, `last_stage_by_band`, `cycle_by_band` | where a lost deal dies and how long a deal takes | 2 |
| `by_level`, `by_function`, `contacts_per_deal` | who was on the deal | 5 |
| `repeat_companies`, `first_offer_of_repeat` | what a second deal at the same company says | 6 |
| `small_corpus` | the gate below | 0 |

Questions 3 and 4 read `winloss.json`: `lost_reasons`, the lost deals grouped by the reason the CRM holds and `(none)` where it holds none, and `by_source`. Where every lost deal reads `(none)`, question 3 says "not answerable".

**When `small_corpus` is true, `STOP: corpus too small`, with the count of closed deals.** Land nothing and record the STOP. The audit has already written its source, and this run waits for more closed deals.

Two traps in the tables. `repeat_companies` of `tables.json` counts deals, not companies: the companies behind a repeat line are `companies.repeat_companies` of the same file, and their total is `repeat_companies` of `winloss.json`. `by_industry` carries the CRM's raw values: the answer lists each raw value with its counts and names in words which raw values the brain's sector reads, with no sector total, because a total is a number no script emitted.

### Stop 2, the corpus and its honesty

Report the corpus before any verdict: how many won, how many lost, the date range (`close_dates` of `winloss.json`, the first and the last close date), the pipeline, and what is missing, field by field (the reason, the amount, the industry, the size, the stage history). Count a missing field with the tables' own labels such as `(no company)` and `(no contact)`, and say which questions it leaves unanswered.

### Stop 3, the six questions, then the verdict per claim

Answer the six questions in the order of [[.claude/skills/win-loss/variants/deal.md]] stop 2, from the keys above. Then open each claim page that table names and give one verdict per claim: confirmed, contradicted or untested, as the shared path defines them. **Every verdict carries its count and its denominator**, and the number of distinct companies behind each row it rests on, read from `companies` of `winloss.json`, which holds one count per row of `by_industry`, `by_company_size`, `by_country`, `by_type` (the offer), `by_source` and `by_close_year`, and from `companies` of `tables.json`, which holds one per row of every table of stop 1 and of `last_stage_by_band` per band and stage. A row of `stages` carries its own as `closed_companies`, the companies of the closed deals that entered the stage.

A contradiction is written as a question for the client, in the client's terms, naming the claim and the two counts it sits between. It is never a rewrite of the claim page.

### Stop 4, the verdict file

Write `09-sources/research/{YYYY-MM-DD}-win-loss-cohort.md`, `status: emergent`, per [[09-sources/CLAUDE.md]], beside the audit's own source, and add its row to [[09-sources/research/register.md]]. Its shape, in this order:

1. **The opening paragraph names the run.** It opens with the sentence "An aggregate run, read it as one." and says that the lines carry counts over the cohort, that the deals behind each count are in the snapshot the source names, and when the next run happens.
2. **The count line**, under the opening paragraph: `Confirmed: N. Contradicted: M. Untested: K.`, the verdicts of this file counted. Shape 4 of [[.claude/skills/slack/variants/update.md]] copies N and M from it.
3. The source page of the audit, linked, and the corpus of stop 2.
4. The contradictions first, each with its question for the client.
5. The six answers, then one verdict per remaining claim, confirmed and untested last.

An aggregate run counts organisations the way [[06-learning/CLAUDE.md]] does, so the file states the distinct companies behind each verdict, read row by row from `companies` of `winloss.json` and of `tables.json`.

### Stop 5, the report

Show the operator the corpus, the contradictions first with their questions, then the confirmed and untested claims. The boundary of the shared path applies: no page is edited and no proposal is filed.
