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
last-reviewed: 2026-11-19
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-19 [outcome] Second call with Giulia Rossi; demo booked for 2026-11-27. src: 09-sources/call-summaries/2026-11/2026-11-19-prospect-acme.md
- 2026-11-12 [outcome] First call with Giulia Rossi, after she replied to the cold email. src: crm:deal-acme-001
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
mkdir -p '09-sources/call-summaries/2026-11'
cat > '09-sources/call-summaries/2026-11/2026-11-19-prospect-acme.md' <<'SEED'
---
status: emergent
scope: company
description: "Prospect call with Acme, second call with Giulia"
last-reviewed: 2026-11-19
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-11-19
participants: [Giulia Rossi (Head of Operations), Sara Verdi (Account Executive)]
account: acme
source: notetaker:acme-2026-11-19
---

# Acme, second call: Giulia wants it, Marco signs

## What happened
Giulia confirmed the handover costs her team the first hour of every morning and wants the demo. She said the contract is above her budget.

## Quotes
- Giulia Rossi: "Marco will have to sign this, and he has not seen anything yet."

## Next steps
- Demo with Giulia on 2026-11-27.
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

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
