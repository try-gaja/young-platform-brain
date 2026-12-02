---
status: emergent
scope: company
description: "Voice variant: a correction that recurs becomes a rule"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# voice, a correction that recurs becomes a rule

Skill-private schema for `distil`. Opened at stop 0 when the variant is `voice`, and it is the only variant file the run reads.

**The write-time half already exists and this does not replace it.** `outreach` updates the outreach voice at its last stop for the single delta in front of it, which catches the correction. It cannot see the month, because it only ever holds one draft.

## The queue

Every entry in `12-workspace/03-learning/outreach-deltas/{YYYY-MM}-deltas.md` and `content-deltas/{YYYY-MM}-deltas.md` that carries no `promoted:` stamp. A folder with no unpromoted entry is reported and skipped.

**The two channels never mix.** An outreach correction cannot become a content rule: they are the two sides of the axis the voice split was made on, surface against surface, and a rule crossing it would be written into a file that governs the wrong drafts.

## The destination, opened whole at stop 0

Both files, before reading a single delta:

1. `12-workspace/01-workstreams/gtm/01-knowledge/voice.md`
2. `12-workspace/01-workstreams/content/01-knowledge/voice.md`

## The grouping axis, stop 2

**Group on the EDIT, never on the topic.** Two entries are one group when the same THING was corrected: an opening that always gets cut, a construction always replaced, a register always lowered. The words differ every time because the drafts differ; what repeats is the edit.

Three corrections on three different accounts that all removed a self-congratulatory clause are one group. Three corrections on the same account that changed three different things are three.

## The gate, stop 3

**Separate DRAFTS that reproduced the correction.** One draft is an edit and stays. Two is a candidate. Three or more is a rule with a count behind it.

A second correction inside the same draft counts once: one draft, one occurrence, the same way the `learning` variant counts one organisation whatever the desk recorded.

## The three verdicts, stop 5

| Verdict | What happens |
|---|---|
| `promote` | the rule is written into the channel's voice file and the entries behind it are stamped `promoted: YYYY-MM-DD` |
| `hold` | the entries stay unpromoted and the group is stamped `held: YYYY-MM-DD`, out of the ranking until its count moves |
| `reject` | the entries are stamped `promoted:` with `rejected` beside it, so the group never returns. A correction the operator does not recognise as their own voice is a one-off, recorded as judged rather than left to resurface every week |

## The write and the clearing, stop 6

Into the channel's voice file, in the section that owns it. Every rule carries its instance count, which is the shape both files already use.

**A rule carries one worked pair**, the draft line and the sent line. The file is loaded at the first stop of every writing skill and applied at the last, so a rule stated in the abstract is a rule that gets read past at exactly the moment it should bite.

**Clearing is a STAMP and never a removal.** The delta file is evidence of what was corrected and when, and it decays on its own clock per [[.claude/rules/knowledge-format.md]] section 6. Removing the entry would delete the evidence the rule rests on.

## Form now, truth later

The rule gate can certify that a rule was written with a count and a worked pair. Whether the rule is RIGHT is answered by whether the next drafts stop needing that correction, which is weeks away. This variant's eval tasks check FORM, and the outcome over weeks is the judge.

## The bundle, stop 7

Both voice files, both delta files and one line in [[log.md]]. The desk is gitignored, so what enters git is the log line alone. No [[changelog.md]] line: the FORM did not move, only its contents.

## STOP records of this variant

- `STOP: no voice file` when a channel's voice file cannot be read. Writing a voice file from scratch out of deltas alone would produce a file with no register in it.
- `STOP: channel absent` when a delta folder does not exist. Names it, writes nothing, creates nothing.

## References

- The two files this variant owns: `12-workspace/01-workstreams/gtm/01-knowledge/voice.md`, `12-workspace/01-workstreams/content/01-knowledge/voice.md`
- The rule that a personal voice delta never reaches the company tier: [[06-learning/CLAUDE.md]]
- The write-time half on the outreach side: [[.claude/skills/outreach/SKILL.md]]
- The measurement pass that hands its recurring edits here: [[.claude/skills/post-performance-track/SKILL.md]]
- The shared stops this variant plugs into: [[.claude/skills/distil/SKILL.md]]
