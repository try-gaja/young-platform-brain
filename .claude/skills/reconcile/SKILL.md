---
name: reconcile
description: "Score the automatic capture lane against the curated one over a closed week: compare what sift proposed with what the operator wrote in the Mistakes log, classify every row as match, miss, extra or unpaired, compute recall and precision, and say why each miss was missed. The instrument a human uses to decide when the automatic lane may become primary; it reports and never decides. Not for: producing the proposals (sift), auditing the repo against its rules (brain-lint), the weekly usage rollup (sift, scripts/rollup.py)."
when_to_use: "'confronta le lane', 'confronta le lane della settimana scorsa', 'quanto e' bravo il sistema a catturare gli errori?', 'lane A/B', 'reconcile', '/reconcile', the weekly maintenance run. Runs on a period that has already closed, never on the current week. Not a trigger: 'setaccia la telemetria' (sift), 'fai il lint del brain' (brain-lint)."
goal: "Measure the distance between the automatic lane and the curated one, and say what closed it or widened it."
outcome: "10-data/kpis/lanes/YYYY-Www.md, one report per closed ISO week. Or a STOP record in chat and in .claude/skills/reconcile/memory.md"
inputs:
  required: [curated-mistakes-log, automatic-proposals]
  recommended: [auto-mistakes-jsonl, prompts-jsonl, prior-period-report]
tier: shared
validation: verifiable
status: draft
mcps_used: []
feeds_into: []
version: 2
last_updated: 2026-11-22
model: sonnet
---

# reconcile

Two lanes produce the same object. The curated lane is the operator correcting in conversation, the correction compressed into a meta-rule and written by hand: it is born trusted, because it passed through the person who corrected. The automatic lane is the sensor capturing and `sift` proposing: it is born candidate, because nobody formulated anything. This skill measures the gap between them over the same period. It never merges them and never promotes one over the other: it produces the number a human uses to decide.

## How it works

### Stop 0, memory and the period

- Read [[.claude/skills/reconcile/memory.md]] first: its learnings patch the stops below.
- The period is one closed ISO week, the last one unless the operator names another. Both lanes are read over exactly the same boundaries, or the comparison measures the boundaries instead of the lanes.
- The week asked for has not closed: `STOP: period still open`. An open week has half its curated rows still unwritten, which reads as machine precision that is not there.
- A period named in words that maps to several weeks: `STOP: ambiguous period`, naming the candidate weeks.
- `10-data/kpis/lanes/{that week}.md` exists: show it and `STOP: duplicate`, unless the operator asks for it again.

### Stop 1, read the curated lane

The Mistakes log of the operator's desk memory, `12-workspace/04-memory/MEMORY.md`, and the full cases in the desk's `04-memory/archive/mistakes/{YYYY-MM}.md`, the dual write of [[07-memory/CLAUDE.md]]. A row's date is the date of its case in the archive, because the desk is not in git and a row refined on Friday was still written on Tuesday. A row with no case in the archive is counted undated and named.

### Stop 2, read the automatic lane

The proposals `sift` filed during the period, in `08-inbox/knowledge/` and in `08-inbox/archive/knowledge/` once decided, plus the raw matches in `.claude/telemetry/auto-mistakes.jsonl` behind them. A candidate never filed because it sat below its evidence floor counts as not proposed, and the report says how far below.

Either lane holds nothing for the period, or its file is absent: `STOP: one lane empty`. A ratio against zero is not a measurement, so the run reports the raw counts and writes no score.

### Stop 3, pair them

Two rows pair when they describe the same correction, whatever the wording. The pairing key is the trigger condition, never the meta-rule text: two formulations of "translate the technical term" are one correction. A pairing that is genuinely ambiguous goes to the fourth bucket, `UNPAIRED`, named rather than forced into match or miss.

### Stop 4, classify and count

| Bucket | Meaning |
|---|---|
| `MATCH` | both lanes found it |
| `MISS` | the operator wrote it, the machine did not propose it |
| `EXTRA` | the machine proposed it, the operator did not write it |
| `UNPAIRED` | the pairing is ambiguous, reported and not forced |

Recall = MATCH / (MATCH + MISS). Precision = MATCH / (MATCH + EXTRA).

MISS is the row that carries the value. For each one, say why the machine missed it: which pattern did not fire, and on what text. That sentence is the patch instruction for the next period; without it the report is a scoreboard. For each `EXTRA`, say why the operator did not keep it: noise, a preference rather than a rule, an error rather than a rule. That separates a machine that is wrong from a machine that is early.

### Stop 5, the promotion line

The criterion for promoting the automatic lane is a policy decision, never this skill's to invent: read it from the company decision on record, through [[07-memory/decisions/index.md]], quote it, and say where this period sits against it. None on record: `STOP: no criterion on record`, for this stop only. The buckets still ship, and no criterion is proposed.

## Output

`10-data/kpis/lanes/YYYY-Www.md`, machine-fed per [[10-data/CLAUDE.md]]: a number typed by hand here is a number nobody can trace. Frontmatter as every page, then in order: the period and the counts per lane, the four buckets with one line per row, recall and precision, the reason behind every MISS and every EXTRA, the promotion line, and what the run could not see (undated curated rows, files absent).

**STOP record**, in chat and as a dated row `YYYY-MM-DD | week | reason` under `## STOP records` of [[.claude/skills/reconcile/memory.md]]:

- `period still open`: the week asked for has not closed. Nothing written.
- `ambiguous period`: the period maps to several weeks, all named. Nothing written.
- `duplicate`: the report of that week exists, shown.
- `one lane empty`: a lane holds nothing or its file is absent. Raw counts reported, no score, nothing written.
- `no criterion on record`: stop 5 only. The report ships without the promotion line.

## References

- Memory, learnings and STOP records: [[.claude/skills/reconcile/memory.md]]
- The producer being scored: [[.claude/skills/sift/SKILL.md]]
- The Mistakes log, its dual write and the archive of cases: [[07-memory/CLAUDE.md]]
- The desk contract: the door of `12-workspace/`
- The inbox queues the automatic lane files into: [[08-inbox/CLAUDE.md]]
- Where a promotion criterion would be decided: [[07-memory/decisions/index.md]]
- Where the report lands, and why it is machine-fed: [[10-data/CLAUDE.md]]
