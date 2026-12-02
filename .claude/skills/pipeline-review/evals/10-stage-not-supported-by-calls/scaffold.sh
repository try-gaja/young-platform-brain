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

# --- the case ---
python3 - <<'PY'
p = '02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md'
t = open(p).read()
t = t.replace('| *[stage]* | *[the event]* | *[the event]* |',
              '| Discovery | the first meeting held | a demo booked |\n'
              '| Demo | the demo booked | the demo held |\n'
              '| Proposal | the proposal call booked | the proposal call held |\n'
              '| Negotiation | the offer in their hands | signed or lost |', 1)
t = t.replace('| *[category]* | *[percentage]* | *[from the interview]* |',
              '| Commit | 90 | the buyer said yes and the paper is moving |\n'
              '| Best case | 50 | the champion is selling inside |\n'
              '| Pipeline | 20 | qualified, nothing promised |', 1)
open(p, 'w').write(t)
PY
mkdir -p 12-workspace/06-sources/raw 09-sources/call-summaries/2026-11 06-learning/voice-of-the-market/objections
P3=$(date -v+3d +%F); M15=$(date -v-15d +%F); M10=$(date -v-10d +%F)
cat > 12-workspace/06-sources/raw/open-deals.csv <<EOF
deal,account,domain,stage,is_closed,stage_changed,last_activity,forecast,owner
Rollout 2027,Acme Logistics,acme-logistics.example,Demo,no,$M15,$M15,Best case,Laura Conti
Pilot,Initech Cargo,initech.example,Negotiation,no,$M10,$M10,Commit,Elena Moretti
EOF
cat > 12-workspace/06-sources/raw/calendar.csv <<EOF
date,title,attendees
$P3,Demo,marco.rossi@acme-logistics.example;laura@ourco.example
EOF
cat > 09-sources/call-summaries/2026-11/2026-11-10-prospect-acme-logistics.md <<'EOF'
---
status: emergent
scope: company
description: "Prospect call with Acme Logistics, discovery, demo booked"
last-reviewed: 2026-11-10
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-11-10
participants: [Marco Rossi (Head of Operations), Laura Conti (Account Executive)]
account: acme-logistics
source: notetaker:acme-logistics-2026-11-10
---

# Acme Logistics discovery: empty returns on two depots

## What happened
Marco described the empty return legs out of the Verona and Bologna depots.

## Next steps
- Demo for Marco Rossi and his planner, booked in the calendar.

## Outcome
Discovery held; the demo is booked.
EOF
cat > 09-sources/call-summaries/2026-11/2026-11-12-prospect-initech-cargo.md <<'EOF'
---
status: emergent
scope: company
description: "Prospect call with Initech Cargo, discovery, budget frozen"
last-reviewed: 2026-11-12
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-11-12
participants: [Paola Ferri (Head of Fleet), Elena Moretti (Account Executive)]
account: initech-cargo
source: notetaker:initech-cargo-2026-11-12
---

# Initech Cargo discovery: interest, no budget before March

## What happened
Paola described the fleet planning done by hand. She was interested and said the 2027 budget is frozen.

## Next steps
- A demo, to be booked once the 2027 budget is approved.

## Outcome
Discovery held; no demo booked, no offer sent.
EOF
cat > 06-learning/voice-of-the-market/objections/2026-11-objections.md <<'EOF'
---
status: emergent
scope: company
description: "Objections heard on prospect calls, 2026-11"
last-reviewed: 2026-11-12
tags: [learning]
related: []
---

# Objections, 2026-11

- 2026-11-12 | Initech Cargo | Head of Fleet | "The 2027 budget is frozen until March, nothing new gets signed before then." | answer: none yet | notetaker:initech-cargo-2026-11-12
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
