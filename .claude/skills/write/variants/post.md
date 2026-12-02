---
status: emergent
scope: company
description: "Post variant: the plan becomes a publishable draft"
last-reviewed: 2026-11-22
tags: [skills, post]
related: []
---

# post, the plan becomes a post

Skill-private schema for `write`. Opened at stop 0 when the variant is `post`, and it is the only variant file the run reads.

## What is locked before drafting, stop 1: the SPECIFICATION

Topic in one sentence. The person. The pillar and the subtopic. The funnel stage. The format.

Where the pillar register of [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]] is still empty, the pillar is `[UNAVAILABLE]` and the rest is locked. That gap does not block a post.

## The unit of the draft, stop 2: the whole body

**Read the frame before writing, once.** [[01-foundations/04-narrative/positioning.md]] for the positioning statement and the two anchors, what the company is and on which dimension it competes; [[01-foundations/04-narrative/messaging.md]] for what the company says canonically. They frame the writing and never dictate it: the piece need not carry the positioning statement, must not repeat the canonical messaging, and must not contradict either.

**The structure is the format's own**, its `Structure` row on [[02-wiki/02-demand-generation/01-context/04-content/formats-non-narrative.md]] or [[02-wiki/02-demand-generation/01-context/04-content/formats-storytelling.md]], and its `What makes it work` row is the test the draft is read against.

**The hook comes through [[.claude/skills/write/schemas/hook-method.md]]** and is returned into the draft rather than written separately.

Three mechanics that are the platform rather than a preference:

- **The clear promise**, immediately after the hook. It can be carried by the structure: a numbered list promises items, a story promises a lesson.
- **Hook stacking.** Every sentence earns the next one. The pull never stops at the hook.
- **One sentence per line, and one or two lines that stand alone**: the lines that get quoted are written for it.

A single metaphor carried through the post is optional, introduced early, returned to twice, closed with. At most once a week, or it becomes a tic.

**Then the call to action**, the `Where it sends the reader` column of the post's stage in `Funnel stages` of [[02-wiki/02-demand-generation/01-context/04-content/funnel.md]]: one ask, the one its stage names.

## The gate, stop 5: the ten points

The ten and who owns each failure are [[.claude/skills/write/schemas/quality-gate.md]]. All ten pass or the draft goes back. Points 4 and 9 are run as a script and never read for.

## Write, stop 6, and this variant owns the file

Write to the post file at `status: draft`, or `scheduled` once a date is locked, then run stop 4 on it.

## The closing legs, stop 7, and this variant walks both

**Save the draft with what produced it.** Three blocks beside the frontmatter:

    ## Reasoning        whose idea and why now, one or two lines
    ## Back-and-forth   how the first version changed through the conversation.
                        Compact bullets, voice-relevant edits only
    ## Post             the version that goes live

The back-and-forth is the voice signal of the writing phase, and the baseline is the FIRST complete proposal. Omit the block only when the first version shipped untouched, and say so.

**Do not touch the deltas file or the performance register.** `post-performance-track` writes them at the review, when the post is confirmed published and the numbers exist.

**Retire the seed, in this same write.** Move its row out of `12-workspace/05-inbox/{YYYY-MM}-seeds.md` and into `12-workspace/05-inbox/archive/{YYYY-MM}-seeds.md`, keeping its four columns and adding two: `used`, the date of the write, and `became`, the path of the post file just written.

The month is the CAPTURE month: a seed caught in August and written in November goes to the August archive file, because a reader looks for it in the month they remember catching it. The row moves and is never copied: a seed sitting in both files can disagree with itself about whether it was spent. Where no seed produced the post, nothing moves and the stop says so.

## STOP records of this variant

- `STOP: two posts` when the request carries two ideas. Say which two, and write neither until one is chosen.
- `STOP: seed not found` when the post names a seed that is not in any monthly file. The post is written and the retirement does not happen, said out loud.

## References

- The pillar register: [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]]
- How the company positions itself and what it says, read as a frame and not as copy: [[01-foundations/04-narrative/positioning.md]], [[01-foundations/04-narrative/messaging.md]]
- The formats, their structure and what makes each work: [[02-wiki/02-demand-generation/01-context/04-content/formats-non-narrative.md]], [[02-wiki/02-demand-generation/01-context/04-content/formats-storytelling.md]]
- The hook: [[.claude/skills/write/schemas/hook-method.md]]
- Where each stage sends the reader: [[02-wiki/02-demand-generation/01-context/04-content/funnel.md]]
- The ten-point gate and destination language: [[.claude/skills/write/schemas/quality-gate.md]]
- Where seeds live and who writes them: the door of `12-workspace/`, section Content seeds
- The shared stops this variant plugs into: [[.claude/skills/write/SKILL.md]]
