---
status: emergent
scope: company
description: "Mistakes variant: the log has an exit, and a proof"
last-reviewed: 2026-11-22
tags: [skills, learning]
related: []
---

# mistakes, the log has an exit

Skill-private schema for `distil`. Opened at stop 0 when the variant is `mistakes`, and it is the only variant file the run reads.

A mistakes log with no exit grows until nobody reads it, and a correction nobody reads is a correction that repeats.

**The row is the unit, and it leaves only when it has landed somewhere else.** The full case is already in `12-workspace/04-memory/archive/mistakes/{YYYY-MM}.md` under the two-write contract, so a drained row stays readable forever. What this variant decides is where the row goes on being ENFORCED.

## The queue

Every row in the `## Mistakes log` table of `12-workspace/04-memory/MEMORY.md`, plus the cap the log declares in its own header.

Open the archive index for the window as well, `12-workspace/04-memory/archive/mistakes/`. **A row with no full case behind it is reported and never drained**: removing it would lose the only copy.

## The destination, opened whole at stop 0

`12-workspace/USER.md`. A row is elevated into the section that owns it, in the register that section already uses. Adding a rule beside one that already says it is how a profile stops being read.

## The grouping axis, stop 2, and here it is a CLASSIFICATION

This variant groups by DESTINY rather than by sameness. One destiny per row.

| Destiny | The test | Where the row goes |
|---|---|---|
| **profile** | it says something stable about how this operator works, decides or wants to be addressed | a line in the matching `12-workspace/USER.md` section. The row leaves |
| **mechanism** | it is deterministic. A regex, a hook, a script or a contract field could refuse the mistake | the row leaves when the check EXISTS, per the gate below. Otherwise a proposal, and the row stays |
| **warning** | one case that generalises to nothing, or judgment no rule reaches | it stays, with its trigger |

**A row can split, and that is normal.** A row carrying a sentence shape a hook can read, plus a rule about translating terms of art that no regex reaches, splits: the checkable half leaves, the rest becomes profile. The presentation says which half went where.

**Section routing for the profile destiny.** The section the row lands in is read off `12-workspace/USER.md`; a section the file does not hold yet is added at its end under the name below.

| What the row says | Section |
|---|---|
| the operator's register in chat, what reads as decoration to them | `How to talk to the operator` |
| a boundary that must never be crossed, or who decides what | `Hard rules` |
| the operator's cadence, how they sequence work, how they phrase a request | `How the operator works` |
| a question about how the operator works that is still unsettled | `Open` |

## The gate, stop 3, and here it is a PROOF and not a count

**A row leaves for the mechanism destiny only when the check has SHIPPED, and the presentation names the command that proves it.** A check that is planned, ticketed or obvious enforces nothing.

Read the hook or the script and quote the line. Where a proof script exists, run it. Where none does, the row stays and a proposal goes to `08-inbox/skills/` naming the mistake, the shape a check would read, and the file it would live in.

This gate exists because the opposite failure is silent: a row removed against a check nobody built leaves the mistake enforced by nothing, and the log no longer remembers it.

## The three verdicts, stop 5

| Verdict | What happens |
|---|---|
| `drain` | the row is written to its destination and removed from the log |
| `keep` | the row stays, stamped `held: YYYY-MM-DD`, out of the next classification until the mechanism named in it ships |
| `both` | the row is written to its destination AND stays as a warning. For a mistake that has cost enough that redundancy is the point |

## The write and the clearing, stop 6

**Into `12-workspace/USER.md`**, one line per elevated row, in the section the classification routed it to.

**A line landing in `How to talk to the operator` carries a WORKED EXAMPLE**, the wrong version and the right version with one sentence on the difference. That section governs every reply of every session and a rule stated in the abstract gets read past. The profile lines are shown at stop 4 as they will be WRITTEN, because that text lands in a file the operator reads at every session open.

**Into `08-inbox/skills/{YYYY-MM-DD}-{subject}.md`**, one typed `[PROPOSED]` row per mechanism with no check, naming the mistake, the readable shape and the destination file.

**Clearing is REMOVAL**, of the drained rows and only those.

## The bundle, stop 7

`12-workspace/USER.md`, the log and one line in [[log.md]]. The desk is gitignored, so what actually enters git is the log line and any inbox proposal. A [[changelog.md]] line ships only when a check was BUILT in the same bundle, because that moves the form.

## The script, and what it deliberately does not cover

`python3 .claude/skills/distil/scripts/log-state.py` reports the row count against the cap the log declares.

**Archive coverage is NOT in that script, and the reason is in its own docstring.** A string match between the compact row and the archive fails: the archive is keyed by dated narrative headings while the row leads with the meta-rule in bold. Stop 0 reads it instead.

## STOP records of this variant

- `STOP: under cap` when the table is inside its cap and the operator did not ask for a read anyway. A drain run for tidiness spends attention on a page that was fine.
- `STOP: no archive case` when a row has no full case behind it. The row is named and left in place, because the table would become the only copy.
- `STOP: no profile` when `12-workspace/USER.md` cannot be read.

## References

- The log, its cap and the two-write contract that puts the full case in the archive: `12-workspace/04-memory/MEMORY.md`
- The profile this variant writes, and the worked-example form its register section uses: `12-workspace/USER.md`
- The skill that WRITES a correction the moment it happens: [[.claude/skills/update/SKILL.md]]
- Where a mechanism proposal waits for the human gate: [[08-inbox/CLAUDE.md]]
- Deterministic work is code, not prompt discipline: [[CLAUDE.md]]
- The shared stops this variant plugs into: [[.claude/skills/distil/SKILL.md]]
