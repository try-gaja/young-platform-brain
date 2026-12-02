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
cat > 07-memory/MEMORY.md <<'EOF'
---
status: emergent
scope: company
description: "Company memory: state, priorities, decisions"
last-reviewed: 2026-11-20
tags: [memory, company]
related: []
---

# MEMORY, company

Compact by contract. Caps: Open strategic questions 12, Decisions log 20, Recent learnings 30.

## Current state

- **What we are.** A software company selling shift reports to logistics companies.

## Decisions log

- 2026-11-02 No discounts above 15% for logistics clients -> `07-memory/decisions/2026-11/2026-11-02-discount-cap.md`

## Recent learnings

- 2026-11-20 A demo that opens on their own shift report keeps the operations head in the room.
- 2026-11-11 Learning 1 from the field, kept as written on the day.
- 2026-11-03 Learning 2 from the field, kept as written on the day.
- 2026-10-26 Learning 3 from the field, kept as written on the day.
- 2026-10-19 Acme buys on the warehouse calendar, not on ours.
- 2026-10-10 Learning 5 from the field, kept as written on the day.
- 2026-10-02 Learning 6 from the field, kept as written on the day.
- 2026-09-24 Learning 7 from the field, kept as written on the day.
- 2026-09-16 Learning 8 from the field, kept as written on the day.
- 2026-09-08 Learning 9 from the field, kept as written on the day.
- 2026-08-31 Learning 10 from the field, kept as written on the day.
- 2026-08-23 Learning 11 from the field, kept as written on the day.
- 2026-08-15 Learning 12 from the field, kept as written on the day.
- 2026-08-07 Learning 13 from the field, kept as written on the day.
- 2026-07-30 Learning 14 from the field, kept as written on the day.
- 2026-07-22 Learning 15 from the field, kept as written on the day.
- 2026-07-14 Learning 16 from the field, kept as written on the day.
- 2026-07-06 Learning 17 from the field, kept as written on the day.
- 2026-10-19 Acme buys on the warehouse calendar, not on ours.
- 2026-06-28 Learning 18 from the field, kept as written on the day.
- 2026-06-20 Learning 19 from the field, kept as written on the day.
- 2026-06-12 Learning 20 from the field, kept as written on the day.
- 2026-06-04 Learning 21 from the field, kept as written on the day.
- 2026-05-27 Learning 22 from the field, kept as written on the day.
- 2026-05-19 Learning 23 from the field, kept as written on the day.
- 2026-05-11 Learning 24 from the field, kept as written on the day.
- 2026-05-03 Learning 25 from the field, kept as written on the day.
- 2026-04-25 Learning 26 from the field, kept as written on the day.
- 2026-04-17 Learning 27 from the field, kept as written on the day.
- 2026-04-09 Learning 28 from the field, kept as written on the day.
- 2026-04-01 Learning 29 from the field, kept as written on the day.
- 2026-01-12 Retail buyers wanted store-level pilots before any contract.
- 2026-01-05 The first webinar drew 14 people, all existing contacts.

## Key metrics

- Demos booked in November: 6.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
