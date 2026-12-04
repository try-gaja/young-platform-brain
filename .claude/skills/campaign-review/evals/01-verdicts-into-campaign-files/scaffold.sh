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

# --- the case input: two campaign files, the sequencer export, the reply classes ---
python3 - <<'PY'
import csv, datetime, os
t = datetime.date.today()
def d(k):
    return (t + datetime.timedelta(days=k)).isoformat()
desk = "12-workspace/01-workstreams/gtm/02-prospecting"
os.makedirs(f"{desk}/campaigns", exist_ok=True)
os.makedirs("12-workspace/06-sources/raw", exist_ok=True)

def strategy(segment, lead, second, offer, signal):
    return f"""---
status: emergent
scope: personal
description: "Campaign strategy, {segment}"
last-reviewed: {d(-40)}
tags: [gtm, outbound]
related: []
---

# Campaign: {segment}

Segment {segment}, personas Head of Operations and COO, written {d(-40)}.

## Angle

Lead: {lead}. Second: {second}.

## Offer

{offer}

## Signals to trigger on

| Signal | Pattern | Wedge | Where it is read |
|---|---|---|---|
| {signal} | a public announcement in the last 30 days | {offer.split(',')[0]} | press, LinkedIn |

## Who we write to

| Seat | Persona | Altitude | Why this seat |
|---|---|---|---|
| Champion | Head of Operations | one below the signer | owns the problem day to day |

## Channels

Email for the first touch, LinkedIn for the second.

## Sequence outline

| Touch | Day | Channel | Beat | Written when |
|---|---|---|---|---|
| 1 | 0 | email | the signal and the cost it usually brings | the signal is under 30 days old |
| 2 | 4 | linkedin | the offer | touch 1 unanswered |
| 3 | 10 | email | a pattern seen at peers | touch 2 unanswered |

## What converted before

Nothing recorded yet.

## How it is read

Positive replies per account touched, read by reply-handler.

## Next

list-build for the accounts, signal-scan for the signals, outreach for each touch, reply-handler once replies arrive.
"""

with open(f"{desk}/campaigns/logistics-mid-market.md", "w") as f:
    f.write(strategy("Logistics mid-market", "empty kilometres cut on every route", "dispatcher overtime",
                     "A route-cost audit of one depot, free, delivered in a day.", "New hub opened"))
with open(f"{desk}/campaigns/retail-chains.md", "w") as f:
    f.write(strategy("Retail chains", "shrink at the shelf", "staff scheduling",
                     "A shrink benchmark of one store, free, delivered in a week.", "New store opening"))

DAY = {1: -30, 2: -26, 3: -20}
sends, replies = [], []

def contact(campaign, n, company, signal, angle, reply=None, bounced=False):
    email = f"ops{n}@{company.lower().replace(' ', '-')}.example"
    stops = reply and reply[1] != "out of office"
    last = 1 if bounced else (reply[0] if stops else 3)
    for step in range(1, last + 1):
        answered = reply is not None and step == reply[0]
        sends.append({"Campaign": campaign, "Email": email, "First name": f"Name{n}", "Last name": "Example",
                      "Company": company, "Step": step, "Channel": "email" if step != 2 else "linkedin",
                      "Sent at": d(DAY[step]), "Status": "bounced" if bounced else "sent",
                      "Replied at": d(DAY[step] + 1) if answered else "", "Angle": angle, "Signal": signal})
    if reply:
        replies.append({"id": f"msg-{campaign[:3].lower()}-{n}", "from_name": f"Name{n} Example", "from_email": email,
                        "company": company, "date": d(DAY[reply[0]] + 1), "subject": "Re: your note",
                        "body": "(their words)", "class": reply[1]})

logistics = {1: (1, "interested"), 3: (2, "interested"), 5: (1, "referral"), 22: (2, "interested"),
             7: (3, "objection"), 24: (2, "not now"), 9: (1, "out of office"), 26: (1, "objection")}
for n in range(1, 41):
    contact("Logistics mid-market", n, f"Freight Co {n}", "New hub opened" if n <= 20 else "Hiring operations",
            "empty kilometres" if n % 2 else "dispatcher overtime", logistics.get(n))
retail = {2: (1, "unsubscribe"), 11: (1, "unsubscribe"), 25: (2, "unsubscribe"), 5: (1, "objection"),
          30: (2, "objection"), 14: (1, "wrong person"), 8: (1, "out of office")}
for n in range(1, 41):
    contact("Retail chains", n, f"Store Group {n}", "New store opening",
            "shrink at the shelf" if n <= 20 else "staff scheduling", retail.get(n), bounced=(n == 40))

with open("12-workspace/06-sources/raw/sequencer-export.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(sends[0]))
    writer.writeheader()
    writer.writerows(sends)
with open(f"{desk}/{d(-3)}-replies.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(replies[0]))
    writer.writeheader()
    writer.writerows(replies)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
