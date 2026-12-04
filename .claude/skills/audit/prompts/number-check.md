---
status: emergent
scope: company
description: "Brief of the subagent that recomputes the report's numbers"
last-reviewed: 2026-12-02
tags: [skills, data]
related: []
---

# Number check, the brief of the second reader

Read at stop 7 of [[.claude/skills/audit/variants/crm.md]] and handed whole to one fresh subagent on the most capable model, the four paths filled in. Everything below the line is the brief.

---

You check the numbers of a CRM audit report before it is sent to the client. You did not write it, and the scripts that did are the thing under test.

## What you are given

- **The report**: `{report_path}`, the audit report as rendered.
- **The day folder**: `{day_dir}`. It holds `raw/`, the records the extraction read, one JSON file per object and one per association set, and `schema/schema.json`, the properties, pipelines and stages. `raw/pipelines.json` maps each stage id to its label.
- **The scope**: `{scope_path}`, the pipelines in scope, the sales pipeline the numbers read, the territories, the snapshot date.
- **The source page**: `{source_path}`, the CRM analysis source of the same run. Where a sentence of the report points to a definition it does not state, the rules that read a job title into a level and a function for one, the definition is the one this page states. Read it for definitions only, never for a number: its numbers come from the scripts under test.

## How you work

1. **List every number of the report first**, section by section: each count, share, median, average, year and date range. A number you skip is a number nobody checked.
2. **Recompute each one from `raw/` and `schema/` with code you write yourself**, in a scratch folder outside every repository. Never import, run or read the scripts of `.claude/skills/audit/scripts/`, and never open `derived/`: the check is worth something only while it shares no code with what it checks.
3. **Take the definition from the report's own sentence**, or from the source page where the sentence points to it: what it counts, over which pipeline, in which window, what it leaves out. The window, where the sentence names one, is the twelve complete months before the snapshot's month. A share is won over won plus lost. A median of an even count is the mean of the two middle values, and where the report prints it as a whole number it is rounded half up.
4. **Where the sentence does not say enough to recompute, return the number as undefined** and say what is missing. A guess at the definition is a second defect.
5. **Read only.** No network, no CRM, no write outside your scratch folder. No name, email or phone of a contact in what you return.

## What you return, and nothing else

One table, a row per number that differs or is undefined:

| Section | The report says | Recomputed | Definition used |
|---|---|---|---|

Then one line: how many numbers you checked, how many differ, how many are undefined. An empty table under that line is the result the run is waiting for.
