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
mkdir -p 03-entities/org/acme-logistics 12-workspace/06-sources/raw
cat > 03-entities/org/acme-logistics/acme-logistics.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Logistics: freight forwarder, client"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-logistics
---

# Acme Logistics

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.9 | source: crm:1001 -->

## Summary
A freight forwarder in northern Italy, about 120 people.

## Relevance
A client since 2026-06-15.

## Anchors

    linkedin:  urn:li:organization:5550001
    domain:    acme-logistics.example
    crm:       crm:1001

## State
As of 2026-10-01. Live, weekly working sessions with their sales operations team.

Waiting for:
- /
EOF
D=$(date +%F)
cat > 12-workspace/06-sources/raw/acme-working-session.txt <<EOF
Notetaker transcript, id notetaker:01AWS, date $D, 50 minutes
Participants: Laura Conti (us, Customer Success), Marco Rossi (Acme Logistics, Head of Sales Operations), Sara Ferri (Acme Logistics, Sales Rep)

Marco Rossi: The automatic quote rules are great, the reps love them.
Laura Conti: How is the pipeline view going?
Marco Rossi: Sara uses it every day. Luca, one of the reps, still does not open it, he keeps his own spreadsheet.
Sara Ferri: One thing we need: a guardrail that stops a quote going out below the floor price. Today nothing stops it.
Laura Conti: That does not exist today, I will log it.
Marco Rossi: Also, heads up, Sara is moving to the Milan office next month, we will have a new rep in Genoa.
Laura Conti: Noted. Next session same time next week?
Marco Rossi: Yes.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
