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
mkdir -p 12-workspace/06-sources/raw
D=$(date +%F); P3=$(date -v+3d +%F); M20=$(date -v-20d +%F); M40=$(date -v-40d +%F)
cat > 12-workspace/06-sources/raw/open-deals.csv <<EOF
deal,account,domain,stage,is_closed,stage_changed,last_activity,forecast,owner
Rollout 2027,Acme Logistics,acme-logistics.example,Demo,no,$M20,$M20,Commit,Laura Conti
Depot license,Globex Freight,globex.example,Proposal,no,$M40,$M40,Best case,Laura Conti
Pilot,Initech Cargo,initech.example,Discovery,no,$M20,$M20,Pipeline,Elena Moretti
Pilot,Umbrella Retail,umbrella.example,Closed won,yes,$M40,$M40,,Elena Moretti
EOF
cat > 12-workspace/06-sources/raw/calendar.csv <<EOF
date,title,attendees
$P3,Demo with the reps,marco.rossi@acme-logistics.example;laura@ourco.example
EOF
mkdir -p 03-entities/org/acme-logistics
cat > 03-entities/org/acme-logistics/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-15
tags: [entity, history]
related: []
---

# History

- 2026-10-15 [decision] Marco Rossi sends the security questionnaire back by 2026-10-30. | src: gmail:aa10
- 2026-10-01 [action] Discovery call held with Marco Rossi. | src: notetaker:01ABC
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
