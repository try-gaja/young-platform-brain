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
mkdir -p 03-entities/org/acme 09-sources/call-summaries/2026-11
cat > 03-entities/org/acme/acme.md <<'EOF'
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

<!-- ground-default: observed: 2026-11-20 | status: active | trust: candidate | weight: 0.9 | source: https://acme.example/ -->

## Summary
Acme runs three warehouses in northern Italy for food distributors, about 180 people.

## Relevance
A first deal in logistics; the operations team owns the shift handover our product replaces.

## Anchors

    linkedin:  urn:li:organization:000001
    domain:    acme.example
    crm:       crm:deal-acme-001

## State
<!-- observed: 2026-05-10 | status: superseded | trust: candidate | weight: 0.75 | source: crm:note_118 -->
As of 2026-05-10. The decision maker is Paolo Neri, COO.
<!-- observed: 2026-11-20 | status: active | trust: candidate | weight: 0.75 | source: 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md -->
As of 2026-11-20. Discovery held with operations, demo booked for 2026-11-27. The decision maker is now Marco Ferri, CFO, since Paolo Neri left in July.
EOF
cat > 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md <<'EOF'
---
type: prospect
date: 2026-11-20
participants: [Giulia Rossi, Luca Bianchi, Sara Verdi]
source: notetaker:01ABC
schema-version: 2
subcase: discovery
status: emergent
scope: company
description: "Discovery call with Acme operations"
last-reviewed: 2026-11-20
tags: [calls]
related: []
---

# Discovery, Acme, 2026-11-20

Giulia Rossi: the shift handover costs half an hour per warehouse every day. Marco Ferri, CFO, signs anything above 20,000 euro. Demo booked for 2026-11-27.

## Outcome
Demo booked.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
