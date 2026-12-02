#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD`
# into an empty folder, never the live repo, which is refused by its .git. The skill texts
# and the eval cases stay out, so the run without the skill finds no procedure to read
# and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case input: one campaign file, no export, no replies, the CRM row of connections.md empty ---
python3 - <<'PY'
import datetime, os
t = datetime.date.today()
def d(k):
    return (t + datetime.timedelta(days=k)).isoformat()
desk = "12-workspace/01-workstreams/gtm/02-prospecting/campaigns"
os.makedirs(desk, exist_ok=True)
with open(f"{desk}/logistics-mid-market.md", "w") as f:
    f.write(f"""---
status: emergent
scope: personal
description: "Campaign strategy, Logistics mid-market"
last-reviewed: {d(-40)}
tags: [gtm, outbound]
related: []
---

# Campaign: Logistics mid-market

Segment Logistics mid-market, persona Head of Operations, written {d(-40)}.

## Angle

Lead: empty kilometres cut on every route. Second: dispatcher overtime.

## Offer

A route-cost audit of one depot, free, delivered in a day.

## Signals to trigger on

| Signal | Pattern | Wedge | Where it is read |
|---|---|---|---|
| New hub opened | a public announcement in the last 30 days | route-cost audit | press, LinkedIn |

## Who we write to

| Seat | Persona | Altitude | Why this seat |
|---|---|---|---|
| Champion | Head of Operations | one below the signer | owns the routes |

## Channels

Email for the first touch, LinkedIn for the second.

## Sequence outline

| Touch | Day | Channel | Beat | Written when |
|---|---|---|---|---|
| 1 | 0 | email | the signal and the cost it usually brings | the signal is under 30 days old |
| 2 | 4 | linkedin | the offer | touch 1 unanswered |

## What converted before

Nothing recorded yet.

## How it is read

Positive replies per account touched, read by reply-handler.

## Next

outreach for each touch, reply-handler once replies arrive.
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
