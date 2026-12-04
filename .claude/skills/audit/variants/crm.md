---
status: emergent
scope: company
description: "CRM variant: the CRM read once, numbers and report"
last-reviewed: 2026-12-02
tags: [skills, revops, data]
related: []
---

# audit, variant crm

The CRM read once, read only, into a snapshot that stays outside the repository: the deals of the pipelines in scope, their companies and contacts, and the activity logged on them. Every number this variant hands on is computed by a script from that snapshot. The shared path, the key and the HubSpot adapter are in [[.claude/skills/audit/SKILL.md]].

Each script takes `<scope.json> [<day_dir>]`, the day folder defaulting to the `data_dir` the scope names, `~/Desktop/{client_slug}-data/{crm}/{snapshot_date}/`. `scope.json` lives one level up, in `~/Desktop/{client_slug}-data/{crm}/`, so a later run reuses it. Nothing of the snapshot, `schema/`, `raw/` or `derived/`, enters the repository.

### Stop 0, the scope, proposed from the schema

1. Read [[.claude/skills/audit/schemas/crm-patterns.md]]. The patterns name what a CRM's numbers show that its fields do not say, and stops 1, 4, 5 and 7 apply them.
2. **The connection keys.** Write `crm`, `token_env`, `keychain_service`, `snapshot_date` (the day of the read) and `client_slug` or `data_dir` into `scope.json`, and run `python3 .claude/skills/audit/scripts/schema.py <scope.json>`. It loads these keys alone through `scope.load_connection` and reads no record: the objects the key opens, their properties, the pipelines and stages, owners, association labels, the value counts of the fields that may separate the segments, the deal count per pipeline. It writes `schema/schema.json` and `schema/summary.md`. When it ends on `no key:`, the record is `STOP: no key` with the variable it named.
3. **The proposal.** From `schema/summary.md`, propose every other key [[.claude/skills/audit/scripts/scope.py]] declares, one line each with the schema line behind it: `pipelines` in scope, `sales_pipeline` among them, `contact_filter`, `exclude_company_types`, `out_of_scope_contact_values`, `own_domains`, `territories`, `role_field` with `role_prefixes` and `role_to_function`. The default where the schema shows nothing to separate is one pipeline and empty lists, and an empty `contact_filter` keeps every contact. `own_domains` and `territories` are asked, since no schema line holds them.
4. **The confirmation.** Write the scope the operator confirms into `scope.json`, whole. Without an explicit confirmation the record is `STOP: scope not confirmed` and nothing is extracted. On a later review, propose the earlier `scope.json` with only `snapshot_date` moved, and name what the schema shows changed: a new pipeline, a stage added or renamed.

### Stop 1, the schema, no records

Present from `schema/summary.md`, before any record is read:

- **The field map**: the objects the key opens and the ones it cannot, meetings first, since a key's scopes often leave them out; and the fields the later stops read, amount, close date, the won and lost reason fields, the source field, the job title, the `role_field`, and whether the stage-entry dates `hs_v2_date_entered_*` exist, which is the stage history.
- **The deal count per pipeline in scope**, by stage, with each stage's id beside its label. A default stage id carrying another label is named here for the operator to explain, per the patterns.

A count that failed is read again alone with `python3 .claude/skills/audit/scripts/schema.py <scope.json> --pipeline-counts`. The operator's go opens stop 2. A correction to the scope goes back to stop 0, step 4.

### Stop 2, the extraction

Run `python3 .claude/skills/audit/scripts/extract.py <scope.json>`. It loads the full scope through `scope.load`, which refuses a missing key, an unknown key, a `sales_pipeline` outside `pipelines` and a `contact_filter` operator other than EQ, IN, NEQ and NOT_IN, the values of a NEQ or NOT_IN filter counting as out of scope, and reads into `raw/` the deals of the pipelines in scope with every property, their contacts and companies, the contacts the `contact_filter` keeps, their companies minus the excluded types, the meetings, notes, calls, emails and tasks on the deals, the meetings of the contacts and companies in scope, the owners and the pipelines. One JSON per object and per association set, never edited afterwards. A search past the API's cap of ten thousand results pages by id windows.

Every step is cached, so a run that stops resumes where it stopped with the same command. Report from `raw/manifest.json`: the counts per object, the companies excluded by type, the out-of-scope contacts found on the deals, where the meetings came from, the problems, and `failed_steps`, the engagement objects the key could not read. A scope pipeline the CRM does not hold raises and names it: back to stop 0.

### Stop 3, the profile

Run `python3 .claude/skills/audit/scripts/crmprofile.py <scope.json>`. It writes `derived/profile.json` and `derived/profile-summary.md`: the fill rate per property, the duplicates by email, name and domain, the contacts with no company, and the sales pipeline's deals open and silent for ninety days, open past their close date, and closed with no reason. Present the gaps to the operator.

This stop runs before stop 6 on every run, because [[.claude/skills/audit/scripts/report.py]] reads `deals.sales_pipeline` from `profile.json`: a profile left by an older run makes it raise, and running this stop again is the fix.

### Stop 4, the starting numbers

Run `python3 .claude/skills/audit/scripts/baseline.py <scope.json>` for `derived/baseline.json`: meetings a month over the twelve complete months before the snapshot's month, the open pipeline, the days between a deal's creation and its close, and the win rate by close year, for all deals and per territory. Then `python3 .claude/skills/audit/scripts/winloss.py <scope.json>` for `derived/winloss.json`: won against lost by offer, size, industry, country and source, the last stage before a loss, the activity on a deal, the companies that closed more than once.

Present each number with what limits it, reading the patterns first: calendar sync, batch clean-ups and deals entered at signature each move a number in a known direction.

### Stop 5, the people and the tables

Run `python3 .claude/skills/audit/scripts/people.py <scope.json>` for `derived/people.json`, `people-summary.md` and `people-titles.tsv`: the contacts on the closed deals by buying role, seniority and function, the last two read from the job title where the role fields are empty. No name, email or phone enters these files. A title the rules leave unclassified is fixed in the script with its test, never counted by hand.

Run `python3 .claude/skills/audit/scripts/tables.py <scope.json>` for `derived/tables.json`: the tables a cohort win-loss reads, and the stages with their set probability against their measured win rate. Under ten closed deals `small_corpus` is true. The audit goes on and writes the source, and the cohort win-loss stops on it.

### Stop 6, the three writes

A CRM analysis of the same `snapshot_date` already in `09-sources/research/`: show it and `STOP: analysis exists`, unless the operator asks for the run again. Run `python3 .claude/skills/audit/scripts/report.py <scope.json>`. It renders `derived/audit-report.md` and `derived/{date}-{crm}-crm-analysis.md`, every sentence a template filled from the five derived files. `{date}` is the `snapshot_date`. Then, in the brain:

1. **The source**: `derived/{date}-{crm}-crm-analysis.md` copied to `09-sources/research/{date}-{crm}-crm-analysis.md`, with its row in [[09-sources/research/register.md]].
2. **The KPI file**: `python3 .claude/skills/audit/scripts/kpis.py <day_dir> 10-data/kpis/{date}-crm-baseline.md`, since [[10-data/CLAUDE.md]] takes numbers a script wrote and no other.
3. **The audit report**: `derived/audit-report.md` copied to `05-projects/complete-your-brain/03-artifacts/{date}-crm-audit-report.md` under the frontmatter the script leaves to this stop, because the body is also the canvas the client reads: `status: emergent`, `scope: company`, `description: "CRM audit report, snapshot of {date}"`, `last-reviewed: {date}`, `tags: []`, `related: []`.

No number in the three files is typed or edited by hand. Then run [[.claude/skills/brain-lint/scripts/reindex.py]] and `python3 .claude/skills/brain-lint/scripts/lint.py --path <file>` on each of the three, and fix every finding.

### Stop 7, the number check

Dispatch one fresh subagent on the most capable model, briefed with [[.claude/skills/audit/prompts/number-check.md]] and the four paths it asks for filled in: the audit report, the day folder, `scope.json`, and the source page `09-sources/research/{date}-{crm}-crm-analysis.md`, where the definitions the report points to are stated. It recomputes every number of the audit report from `raw/` and `schema/` with code of its own, never with these scripts, and returns the numbers that differ, each with its section. A number that differs comes from a script that read the data wrong or from a sentence that left its definition open, and the two cases below resolve each one.

Each difference is resolved before the report leaves:

- **The script read the data wrong.** Fix it with a failing test first, run again the stop that wrote the affected derived file and every stop after it, and stop 6 renders the three files again.
- **The subagent read the definition differently.** Answer with the definition the report's sentence states, and sharpen that sentence in [[.claude/skills/audit/scripts/report.py]] when it did not say enough.

Show the operator each difference and its resolution, and append a new lesson to the memory. Append the run's row to the run ledger of [[.claude/skills/audit/memory.md]]: the snapshot date, the CRM, the pipelines in scope, the deals read from `raw/manifest.json`, and the number check as numbers checked, differing and undefined. Then write one [[log.md]] line tagged `[brain/sources]` pointing at the source, and commit the three files, the register, the index and the log through [[.claude/hooks/git-bundle.sh]].
