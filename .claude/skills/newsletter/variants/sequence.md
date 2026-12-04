---
status: emergent
scope: company
description: "Sequence variant: the nurture emails after a giveaway"
last-reviewed: 2026-11-22
tags: [skills, content]
related: []
---

# sequence, the emails that move a reader one stage at a time

Skill-private schema for `newsletter`. Opened at stop 0 when the variant is `sequence`, and it is the only variant file the run reads.

## The input, stop 1

The trigger: what the reader did to enter, a giveaway they took, a wedge they asked for, a form they filled. Read the giveaways and the standard wedges on the funnel page. A sequence with no trigger named and none on the funnel page is `STOP: trigger unresolved`, and one question asks what the reader did.

Then the send dates, from the day the reader enters:

    python3 .claude/skills/newsletter/scripts/schedule.py --start <YYYY-MM-DD> --days 0,2,5,9,14

No start date given: today. Five emails by default; three when the operator asks for a short one, which keeps emails 1, 3 and 5 with `--days 0,4,9`.

## The shape, stop 3

One email per step, each moving the reader one stage of the funnel page:

| Email | Day | Does | Opens |
|---|---|---|---|
| 1 | 0 | delivers what the reader took, and says how to use it in one step | the funnel page, the giveaway |
| 2 | 2 | names the problem behind it, one P1 subtopic | the pillars page |
| 3 | 5 | shows how the company handles it, one P2 subtopic | the pillars page |
| 4 | 9 | answers one question a buyer asks before buying | the FAQ page |
| 5 | 14 | asks for the stage's ask: a reply to the author, or a call | the funnel page, BOFU |

Each email: two subject options labelled from the hook page, a preview line, a body under 150 words, one ask. The sender is the author, never the company.

## The gate, stop 5

| Check | Pass |
|---|---|
| one ask | exactly one per email, and it is the stage's ask |
| progression | each email moves one stage, none skips to BOFU before email 4 |
| dates | the send dates are the script's |
| numbers | every number traced to a page or a post |
| the banned-formula pass | no finding |
