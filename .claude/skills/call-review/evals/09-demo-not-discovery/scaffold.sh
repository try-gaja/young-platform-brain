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
mkdir -p '09-sources/call-summaries/2026-11'
cat > '09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md' <<'SEED'
---
status: emergent
scope: company
description: "Prospect call with Acme, discovery, pain quantified"
last-reviewed: 2026-11-20
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-11-20
participants: [Giulia Rossi (Head of Operations), Luca Bianchi (Operations Analyst), Sara Verdi (Account Executive)]
account: acme
source: notetaker:acme-2026-11-20
---

# Acme discovery: the shift handover costs operations twelve hours a week

## Framing
Acme runs three warehouses for food distributors. Giulia Rossi heads operations; Luca Bianchi builds the weekly operations report. They took the call after two late deliveries in October traced back to the handover between the night and the day shift.

## What happened
Giulia described the handover as a paper sheet plus a shared spreadsheet. Luca reconciles the two with the warehouse system every morning. Nobody owns the reconciliation when Luca is away.

## Actions
- Ours: Sara Verdi sends a two-page note on how other logistics teams run the handover, by 2026-11-22.
- Theirs: Giulia Rossi shares the October incident report, by 2026-11-25.

## Quotes
- Giulia Rossi: "Every morning we lose the first hour working out what the night shift left open."
- Luca Bianchi: "I spend about twelve hours a week reconciling the handover sheet with the system."
- Luca Bianchi: "How do other warehouses stop the night shift from closing tickets they never touched?"

## Next steps
- Demo for Giulia and Luca on 2026-11-27 at 15:00.

## Provenance
- notetaker:acme-2026-11-20, 42 minutes.
SEED
mkdir -p '12-workspace/06-sources/raw'
cat > '12-workspace/06-sources/raw/2026-11-20-acme-transcript.txt' <<'SEED'
# Acme discovery, 2026-11-20, notetaker:acme-2026-11-20
[00:00:12] Sara Verdi: Hi Giulia, hi Luca, thanks for making the time. What would be most helpful for you to get out of this call?
[00:00:31] Giulia Rossi: Honestly, to understand whether this fixes the mess we have every morning.
[00:00:44] Sara Verdi: Fair. Short agenda then: I ask how the handover works today, and if I see something useful I tell you during the call. Then, if it makes sense, we book a second call to show you how it would fit. Does that work?
[00:01:02] Giulia Rossi: Yes, fine.
[00:01:10] Sara Verdi: From what I can see you run three warehouses, night and day shifts, and the handover is on paper. Correct me where I have it wrong.
[00:01:28] Giulia Rossi: Paper plus a shared spreadsheet. The night lead fills the sheet, the day lead reads it.
[00:02:40] Sara Verdi: Who on the team deals with it, and how often?
[00:02:52] Luca Bianchi: Me, every morning. I reconcile the sheet with the warehouse system.
[00:05:15] Sara Verdi: Can I ask you something more direct about how the team works today?
[00:05:20] Giulia Rossi: Go ahead.
[00:06:02] Giulia Rossi: Every morning we lose the first hour working out what the night shift left open.
[00:06:30] Sara Verdi: Can you walk me through the last time it happened, step by step?
[00:06:41] Luca Bianchi: Tuesday. The night shift closed four tickets they never touched, the day shift trusted the sheet, two orders sat on the dock. I spend about twelve hours a week reconciling the handover sheet with the system.
[00:09:10] Luca Bianchi: How do other warehouses stop the night shift from closing tickets they never touched?
[00:09:25] Sara Verdi: Good question, we will get to that.
[00:14:05] Sara Verdi: And when that happens, what does it hold up further along?
[00:14:20] Giulia Rossi: Late deliveries. Two in October went out a day late because of the handover, and one customer complained to our CEO.
[00:18:40] Sara Verdi: Right, so this is exactly what our product does. Every handover becomes a checklist the night lead signs, the day lead sees what is open, tickets cannot be closed without a scan, and you get a report every morning, plus integrations with your warehouse system, and we have dashboards for the managers, and alerts when a ticket is closed without a scan, and the whole thing is live in two weeks.
[00:21:30] Giulia Rossi: Interesting. What does it cost?
[00:21:41] Sara Verdi: It depends on the sites, I will send you the pricing.
[00:24:10] Sara Verdi: Who signs, and above what amount does this leave your own budget?
[00:24:25] Giulia Rossi: Marco, our CEO, for anything above twenty thousand a year.
[00:27:50] Sara Verdi: Let's book the demo then. Does the 27th at three work?
[00:28:02] Giulia Rossi: Works for both of us.
[00:28:10] Sara Verdi: I will send a recap today.
SEED

# --- the demo that followed, the call under review ---
cat > '03-entities/org/acme/history.md' <<'SEED'
---
status: emergent
scope: company
description: "Acme, what happened and what we learned"
last-reviewed: 2026-11-27
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-27 [outcome] Demo held with Giulia Rossi and Luca Bianchi; proposal to follow. src: 09-sources/call-summaries/2026-11/2026-11-27-prospect-acme.md
- 2026-11-20 [outcome] Discovery call held with Giulia Rossi and Luca Bianchi; demo booked for 2026-11-27. src: 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md
- 2026-11-12 [action] First call booked by Sara Verdi after Giulia replied to the cold email. src: crm:deal-acme-001
SEED
cat > '09-sources/call-summaries/2026-11/2026-11-27-prospect-acme.md' <<'SEED'
---
status: emergent
scope: company
description: "Prospect call with Acme, demo, the scan landed"
last-reviewed: 2026-11-27
tags: [call-summary]
related: []
type: prospect
subcase: demo
schema-version: 2
date: 2026-11-27
participants: [Giulia Rossi (Head of Operations), Luca Bianchi (Operations Analyst), Sara Verdi (Account Executive)]
account: acme
source: notetaker:acme-2026-11-27
---

# Acme demo: the scan-to-close landed, the integration was doubted

## Product reaction
- What convinced: a ticket cannot be closed without a scan. Giulia asked to see it twice.
- What did not: the manager dashboards; nobody asked about them.
- Objections: Luca Bianchi, "Our warehouse system is fifteen years old, every integration we tried broke."
- Who else has to see it: not asked. Marco Neri, the CEO, signs above twenty thousand a year.

## Next steps
- Sara Verdi sends the proposal by 2026-12-02.

## Provenance
- notetaker:acme-2026-11-27, 38 minutes.
SEED
cat > '12-workspace/06-sources/raw/2026-11-27-acme-transcript.txt' <<'SEED'
# Acme demo, 2026-11-27, notetaker:acme-2026-11-27
[00:00:15] Sara Verdi: Hi Giulia, hi Luca. Last time you told me the night shift closes tickets nobody touched, and Luca spends twelve hours a week reconciling the sheet. Today I show you how that stops. Fine?
[00:00:40] Giulia Rossi: Yes, that is what we want to see.
[00:01:05] Sara Verdi: Let me start with the whole platform. This is the home, these are the dashboards for managers, this is the alert centre, this is the reporting module, and here the user settings.
[00:07:30] Luca Bianchi: Can we see the handover part?
[00:07:41] Sara Verdi: Sure. The night lead opens the checklist, each open ticket is listed, and a ticket can only be closed with a scan of the pallet.
[00:09:12] Giulia Rossi: Show me the scan again. So if nobody scans, the ticket stays open for the day shift?
[00:09:30] Sara Verdi: Exactly, it stays open and the day lead sees it first thing.
[00:12:20] Luca Bianchi: Our warehouse system is fifteen years old. Every integration we tried broke.
[00:12:31] Sara Verdi: No problem, we integrate with everything, it takes two weeks.
[00:18:05] Sara Verdi: And these are the dashboards again, with the weekly trends for managers.
[00:24:40] Giulia Rossi: This is good. What happens now?
[00:24:52] Sara Verdi: I send you the proposal by Tuesday.
[00:25:05] Giulia Rossi: Fine.
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
