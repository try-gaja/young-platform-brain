---
name: sift
description: "Read the sensor exhaust in .claude/telemetry/ and turn it into typed proposals: apply the five capture triggers, propose the skill, the meta-rule or the patch each one earned as a row in 08-inbox/, mark every record consumed as reviewed, and on a run that closes a week write the telemetry rollup by script. It proposes and never promotes. Not for: auditing the repo against its rules (brain-lint), compacting a single page (fold), writing a source into the brain (ingest), scoring the automatic lane against the curated one (reconcile)."
when_to_use: "'setaccia la telemetria', 'leggi la telemetria', 'cosa ha imparato il sistema?', 'fai il sift', 'sift', '/sift', the scheduled maintenance run, or any time the unreviewed backlog in .claude/telemetry/session-review.jsonl has grown. Runs on a schedule or on command, never mid-task. Not a trigger: 'fai il lint del brain' (brain-lint), 'confronta le lane' (reconcile)."
goal: "Convert raw sensor exhaust into proposals a human can approve, edit or reject."
outcome: "08-inbox/{queue}/YYYY-MM-DD-sift.md, one file per queue per run, each opened as a pull request by .claude/hooks/inbox-pr.sh; on a run that closes a week, also 10-data/kpis/telemetry/YYYY-Www.md, written by scripts/rollup.py. Or a STOP record in chat and in .claude/skills/sift/memory.md"
inputs:
  required: [telemetry-exhaust]
  recommended: [prompts-jsonl, auto-mistakes-jsonl, auto-learnings-jsonl, curated-mistakes-log]
tier: shared
validation: outcome-anchored
status: draft
mcps_used: []
feeds_into: [reconcile]
version: 2
last_updated: 2026-11-22
model: sonnet
---

# sift

The hooks write the exhaust and this skill reads it. Every record in `.claude/telemetry/` carries `reviewed: false` until a run consumes it. Everything it produces is a typed proposal in `08-inbox/`: a machine-born memory is a candidate, the gate is human, so it never promotes, never edits a foundation and never writes a memory file.

## How it works

### Stop 0, memory and the exhaust

Read [[.claude/skills/sift/memory.md]] first: its learnings patch the stops below. Then open only what the run needs, one file per question, never the whole folder:

| File | Answers |
|---|---|
| `.claude/telemetry/session-review.jsonl` | which runs are still unreviewed |
| `.claude/telemetry/YYYY-MM-DD.jsonl` | how many operations per run, on which paths |
| `.claude/telemetry/skill-usage.jsonl` | which skills fired, and in which run |
| `.claude/telemetry/auto-mistakes.jsonl` | which prompts matched a correction pattern |
| `.claude/telemetry/auto-learnings.jsonl` | which runs met the trigger 1 shape |
| `.claude/telemetry/prompts.jsonl` | the text behind a matched line, opened per reference, never in bulk |
| `.claude/telemetry/queries.jsonl` | which questions were asked and whether the brain answered them |

The hooks create these files at run time. `session-review.jsonl` absent: `STOP: sensor missing`, naming it, and no guess stands in for it. Scope to the records where `reviewed` is false; every record already reviewed: `STOP: nothing unreviewed`. A record already reviewed is never proposed again.

### Stop 1, apply the five triggers

| # | Trigger | The computed test | Proposes |
|---|---|---|---|
| 1 | a complex task no skill codifies | 5+ tool calls in one run, zero skills in `skill-usage.jsonl`, no correction captured in that run | a skill draft |
| 2 | a dead end was resolved | a correction line followed by continued work on the same paths | a pitfall patch on the skill that owns those paths |
| 3 | the operator corrected an output | a line in `auto-mistakes.jsonl` | a meta-rule plus its trigger condition |
| 4 | a reusable procedure emerged | not computable | nothing |
| 5 | recurring unanswered demand | the same `topic` 3+ times in `queries.jsonl` with `answered` at `none` or `partial` | a skill or an entity page |

- Trigger 1 rests on a declared proxy: "succeeded" is read as "no correction followed and the next run did not reopen the same files". That is weaker than success, and the proposal says so in its `why` field.
- Trigger 4 cannot be computed: the sensors record prompts, tool calls and paths, never the agent's own reasoning. Its lane is the `SOP candidate` field that [[.claude/skills/session-end/SKILL.md]] fills at every close. Say so whenever the operator asks what the triggers cover.
- Candidates exist and none reaches its trigger's minimum: `STOP: below evidence floor`, with the counts, because a candidate at 2 of 3 is worth seeing.
- A trigger 2 patch whose paths belong to more than one skill: `STOP: owner ambiguous` for that candidate, both skills named, nothing filed.

### Stop 2, compact

The run holds more than three sources, so the proposals are written from a brief and never from the raw lines: one line per candidate, with its trigger number, its evidence count and its record references. Log what was opened and what was skipped.

### Stop 3, route

| Kind | Queue |
|---|---|
| a new skill, or a patch to one | `08-inbox/skills/` |
| a meta-rule for the operator's Mistakes log | `08-inbox/knowledge/` |
| a rule or convention change | `08-inbox/policy/` |
| a folder, template or architecture change | `08-inbox/structural/` |

Every proposal is one typed row, `target · what · why · suggested action · source · gaps`, per [[08-inbox/CLAUDE.md]]. `source` carries the record references so the evidence can be reopened. `gaps` is the self-audit: what the proposal does not know and what it might contradict. A candidate already open as a `[PROPOSED]` row in `08-inbox/`: `STOP: already proposed` for that row, its file named, nothing filed twice.

### Stop 4, mark reviewed

Set `reviewed: true` on every record consumed, whether it produced a proposal or not. A record read and discarded is still read: without the mark, the next run proposes the same candidates again.

### Stop 5, the weekly rollup

On a run that closes an ISO week, also run:

    python3 .claude/skills/sift/scripts/rollup.py [--week YYYY-Www] [--partial] [--stdout]

It reads the same exhaust and writes `10-data/kpis/telemetry/YYYY-Www.md`, one file per week. A section whose sensor does not exist prints `[UNAVAILABLE]` and names what is missing. The gaps section groups the questions `query` could not answer by topic and marks those at 3 or more, the same threshold trigger 5 applies. `--partial` reports the current open week, labelled partial in its body: it is for looking and never for deciding.

### Stop 6, deposit

Write each queue file, run `.claude/hooks/inbox-pr.sh {the file}` on it, then name in chat what was opened, what was proposed, what was consumed without a proposal, and whether the rollup was written.

## Output

`08-inbox/{queue}/YYYY-MM-DD-sift.md`, the queue chosen at stop 3, one file per queue per run, appended when it exists. Each file ends with what the run cannot see: trigger 4, success as opposed to the absence of a complaint, and anything that ran outside the harness, a routine of `11-code/` included. The rollup, when the run closes a week: `10-data/kpis/telemetry/YYYY-Www.md`.

**STOP record**, in chat and as a dated row `YYYY-MM-DD | period | reason` under `## STOP records` of [[.claude/skills/sift/memory.md]]:

- `sensor missing`: a required exhaust file does not exist, named.
- `nothing unreviewed`: every record already carries `reviewed: true`.
- `below evidence floor`: candidates exist and none reaches its minimum, the counts reported.
- `owner ambiguous`: a patch whose paths belong to several skills, both named.
- `already proposed`: the candidate is an open row in `08-inbox/`, its file named.

## References

- Memory, learnings and STOP records: [[.claude/skills/sift/memory.md]]
- The inbox contract, the typed row and the four queues: [[08-inbox/CLAUDE.md]]
- The script that opens each proposal's pull request: [[.claude/hooks/inbox-pr.sh]]
- The weekly rollup: [[.claude/skills/sift/scripts/rollup.py]]
- Where the rollup lands, and why it is machine-fed: [[10-data/CLAUDE.md]]
- The lane trigger 4 lives in: [[.claude/skills/session-end/SKILL.md]]
- The operator's Mistakes log, destination of trigger 3: the door of `12-workspace/`
- Ground bands and the weight the proposals cite: [[.claude/rules/knowledge-format.md]]
- Automation contract, for a proposal that would become a routine: [[11-code/CLAUDE.md]]
- The scorer of this skill against the curated lane: [[.claude/skills/reconcile/SKILL.md]]
