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
printf 'marco-rossi\n' > .operator
D=$(date +%F); M=${D:0:7}
mkdir -p "12-workspace/04-memory/sessions/$M" 12-workspace/04-memory/archive/mistakes 12-workspace/01-workstreams/gtm/03-pipeline/acme
cat > 12-workspace/USER.md <<'EOF'
---
status: emergent
scope: personal
description: "Marco Rossi, how to work with him"
last-reviewed: 2026-11-20
tags: [workspaces]
related: []
---

# USER, marco-rossi

## How to talk to the operator
- Language: Italian
EOF
cat > 12-workspace/04-memory/remaining-todos.md <<'EOF'
---
status: emergent
scope: personal
description: "Marco Rossi, open todos"
last-reviewed: 2026-11-20
tags: [memory]
related: []
---

# Remaining todos

## P0

## P1
- [ ] [gtm] **Send the Acme proposal**: pricing approved by Giulia Rossi. , 2026-11-18

## P2
EOF
cat > 12-workspace/01-workstreams/gtm/03-pipeline/acme/proposal.md <<'EOF'
---
status: emergent
scope: personal
description: "Proposal for Acme, three warehouses"
last-reviewed: 2026-11-20
tags: [sales, pipeline]
related: []
---

# Proposal, Acme

Shift handover for three warehouses, 180 people, first year at 24,000 euro without VAT.
EOF
mkdir -p 03-entities/org/acme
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

## Summary
Acme runs three warehouses in northern Italy for food distributors, about 180 people.

## State
As of 2026-11-20. Proposal in preparation, pricing with Giulia Rossi.
EOF
cat > 03-entities/org/acme/history.md <<'EOF'
---
status: emergent
scope: company
description: "Acme, what happened and what we learned"
last-reviewed: 2026-11-20
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-20 [outcome] Discovery call held with Giulia Rossi; proposal requested. src: crm:deal-acme-001
EOF
cat > 12-workspace/04-memory/MEMORY.md <<'EOF'
---
status: emergent
scope: personal
description: "Marco Rossi, desk memory"
last-reviewed: 2026-11-20
tags: [memory]
related: []
---

# MEMORY, marco-rossi

## Active work
- The Acme proposal

## Mistakes log
| Meta-rule | Trigger |
| --- | --- |
| Rule 1 of the desk | condition 1 |
| Rule 2 of the desk | condition 2 |
| Rule 3 of the desk | condition 3 |
| Rule 4 of the desk | condition 4 |
| Rule 5 of the desk | condition 5 |
| Rule 6 of the desk | condition 6 |
| Rule 7 of the desk | condition 7 |
| Rule 8 of the desk | condition 8 |
| Rule 9 of the desk | condition 9 |
| Rule 10 of the desk | condition 10 |
| Rule 11 of the desk | condition 11 |
| Rule 12 of the desk | condition 12 |
| Rule 13 of the desk | condition 13 |
| Rule 14 of the desk | condition 14 |
| Rule 15 of the desk | condition 15 |
| Rule 16 of the desk | condition 16 |
| Rule 17 of the desk | condition 17 |
| Rule 18 of the desk | condition 18 |
| Rule 19 of the desk | condition 19 |
| Rule 20 of the desk | condition 20 |
| Rule 21 of the desk | condition 21 |
| Rule 22 of the desk | condition 22 |
| Rule 23 of the desk | condition 23 |
| Rule 24 of the desk | condition 24 |
| Rule 25 of the desk | condition 25 |

## Recent learnings
EOF
cat > "12-workspace/04-memory/sessions/$M/$D.md" <<EOF
---
status: emergent
scope: personal
description: "Session journal $D"
last-reviewed: $D
tags: [session-journal, memory]
related: []
---

# Day $D

sessions: 2

## Session 1, 09:10, acme-proposal

**Status:** open
**Scope:** the Acme proposal
**Opened:** [[03-entities/org/acme/acme.md]]
**Done:** [session-end]
**Decisions:** [session-end]
**Carries:** [session-end]
**SOP candidate:** [session-end]

## Session 2, 10:30, crm-cleanup

**Status:** open
**Scope:** duplicates in the CRM
**Opened:** [[03-entities/org/acme/acme.md]]
**Done:** [session-end]
**Decisions:** [session-end]
**Carries:** [session-end]
**SOP candidate:** [session-end]
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
