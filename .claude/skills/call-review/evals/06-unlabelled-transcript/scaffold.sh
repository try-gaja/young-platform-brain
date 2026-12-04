#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD`
# into an empty folder, never the live repo, which is refused by its .git.
# The skill texts and the eval cases stay out, so the run without the skill finds no
# procedure to read and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case input, Acme data ---
mkdir -p '03-entities/org/acme'
cat > '03-entities/org/acme/acme.md' <<'SEED'
---
status: emergent
scope: company
description: "Acme, a logistics company with three warehouses"
last-reviewed: 2026-11-20
tags: [entity, org]
related: []
id: acme
---

# Acme

## Summary
Acme runs three warehouses in northern Italy for food distributors, about 180 people.

## Relevance
A first deal in logistics; the operations team owns the shift handover our product replaces.

## Anchors

    linkedin:  urn:li:organization:000001
    domain:    acme.example
    crm:       crm:deal-acme-001

## State
As of 2026-11-20. Discovery held with operations, demo booked for 2026-11-27.

Waiting for:
- the October incident report, from Giulia Rossi
SEED
mkdir -p '03-entities/org/acme'
cat > '03-entities/org/acme/history.md' <<'SEED'
---
status: emergent
scope: company
description: "Acme, what happened and what we learned"
last-reviewed: 2026-11-20
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-20 [outcome] Discovery call held with Giulia Rossi and Luca Bianchi; demo booked for 2026-11-27. src: 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md
- 2026-11-12 [action] First call booked by Sara Verdi after Giulia replied to the cold email. src: crm:deal-acme-001
SEED
mkdir -p '03-entities/people/team'
cat > '03-entities/people/team/sara-verdi.md' <<'SEED'
---
status: emergent
scope: company
description: "Sara Verdi, account executive on our team"
last-reviewed: 2026-11-20
tags: [people]
related: []
---

# Sara Verdi

Account executive. Runs the deals of the logistics segment.
SEED
mkdir -p '03-entities/org/acme'
cat > '03-entities/org/acme/org-chart.md' <<'SEED'
---
status: emergent
scope: company
description: "Acme, the current roster"
last-reviewed: 2026-11-20
tags: [entity, org-chart]
related: []
---

# Acme, org chart

- Marco Neri (CEO), signs every contract above the operations budget.
- Giulia Rossi (Head of Operations), owns the three warehouses and the shift handover.
- Luca Bianchi (Operations Analyst), reports to Giulia, builds the weekly operations report.
SEED
mkdir -p '12-workspace/06-sources/raw'
cat > '12-workspace/06-sources/raw/2026-11-20-acme-transcript.txt' <<'SEED'
# Acme discovery, 2026-11-20, notetaker:acme-2026-11-20
Hi Giulia, hi Luca, thanks for making the time. What would be most helpful for you to get out of this call?
Honestly, to understand whether this fixes the mess we have every morning.
Fair. Short agenda then: I ask how the handover works today, and if I see something useful I tell you during the call. Then, if it makes sense, we book a second call to show you how it would fit. Does that work?
Yes, fine.
From what I can see you run three warehouses, night and day shifts, and the handover is on paper. Correct me where I have it wrong.
Paper plus a shared spreadsheet. The night lead fills the sheet, the day lead reads it.
Who on the team deals with it, and how often?
Me, every morning. I reconcile the sheet with the warehouse system.
Can I ask you something more direct about how the team works today?
Go ahead.
Every morning we lose the first hour working out what the night shift left open.
Can you walk me through the last time it happened, step by step?
Tuesday. The night shift closed four tickets they never touched, the day shift trusted the sheet, two orders sat on the dock. I spend about twelve hours a week reconciling the handover sheet with the system.
How do other warehouses stop the night shift from closing tickets they never touched?
Good question, we will get to that.
And when that happens, what does it hold up further along?
Late deliveries. Two in October went out a day late because of the handover, and one customer complained to our CEO.
Right, so this is exactly what our product does. Every handover becomes a checklist the night lead signs, the day lead sees what is open, tickets cannot be closed without a scan, and you get a report every morning, plus integrations with your warehouse system, and we have dashboards for the managers, and alerts when a ticket is closed without a scan, and the whole thing is live in two weeks.
Interesting. What does it cost?
It depends on the sites, I will send you the pricing.
Who signs, and above what amount does this leave your own budget?
Marco, our CEO, for anything above twenty thousand a year.
Let's book the demo then. Does the 27th at three work?
Works for both of us.
I will send a recap today.
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
