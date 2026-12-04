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

- 2026-10-20 [feedback] Giulia Bianchi, CFO, said the price is fine if the reps actually use the tool. | src: notetaker:01ADE
- 2026-10-01 [action] Discovery call held with Marco Rossi, Head of Sales Operations. | src: notetaker:01ABC
EOF
D=$(date +%F)
mkdir -p 06-learning/win-loss/loss-reasons
cat > 06-learning/win-loss/loss-reasons/$D-acme-logistics.md <<EOF
---
status: emergent
scope: company
description: "Lost: Rollout 2027, Acme Logistics, $D"
last-reviewed: $D
tags: [learning]
related: []
---

# Acme Logistics, Rollout 2027, lost on $D

- Lost on price, as the CRM holds it. | source: crm:deal_501
EOF
cat > 12-workspace/06-sources/raw/closed-deals.csv <<EOF
deal,account,outcome,close_date,stage_lost_at,amount,lost_reason,source,industry
Rollout 2027,Acme Logistics,lost,$D,Proposal,24000,Budget and pricing,Outbound - Cold email,Logistics
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
