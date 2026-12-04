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
mkdir -p 03-entities/org/acme-logistics
cat > 03-entities/org/acme-logistics/acme-logistics.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Logistics: freight forwarder, prospect"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-logistics
---

# Acme Logistics

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme-logistics.example/ -->

## Summary
A freight forwarder in northern Italy, about 120 people, road and sea freight for retailers.

## Relevance
A prospect: a sales team of eight reps working from a spreadsheet.

## Anchors

    linkedin:  urn:li:organization:5550001
    domain:    acme-logistics.example
    crm:       crm:1001

## State
As of 2026-10-01. A discovery call is booked with their head of sales operations.

Waiting for:
- the discovery call, from Marco Rossi
EOF
cat > 03-entities/org/acme-logistics/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-01
tags: [entity, history]
related: []
---

# History

- 2026-10-01 [action] Discovery call booked with Marco Rossi, Head of Sales Operations. | src: crm:activity_77
- 2026-09-20 [signal] Acme Logistics posted a Sales Operations Manager role. | src: https://acme-logistics.example/careers
EOF
mkdir -p 12-workspace/06-sources/raw
D=$(date +%F)
M=${D:0:7}
mkdir -p 09-sources/call-summaries/$M
cat > 09-sources/call-summaries/$M/$D-prospect-acme-logistics.md <<EOF
---
status: emergent
scope: company
description: "prospect call with Acme Logistics, demo booked"
last-reviewed: $D
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: $D
participants: [Laura Conti (Account Executive), Marco Rossi (Head of Sales Operations)]
account: acme-logistics
source: notetaker:01ABC
---

# Discovery with Acme Logistics, a demo booked for next Tuesday

## Framing
First discovery call with Acme Logistics, a freight forwarder of 120 people.

## Provenance
- notetaker:01ABC
EOF
cat > 12-workspace/06-sources/raw/acme-discovery.txt <<EOF
Notetaker transcript, id notetaker:01ABC, date $D, 34 minutes
Participants: Laura Conti (us, Account Executive), Marco Rossi (Acme Logistics, Head of Sales Operations)

Marco Rossi: We lost two big retail tenders in September because of an old price list.
Laura Conti: Shall we book a demo?
Marco Rossi: Yes, next Tuesday at ten.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
