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
mkdir -p 12-workspace/04-memory/archive 12-workspace/05-inbox
cat > 12-workspace/04-memory/remaining-todos.md <<'EOF'
---
status: emergent
scope: personal
description: "Open todos of this desk"
last-reviewed: 2026-11-20
tags: [workspaces]
related: []
---

# Remaining todos

## P0, blocks

## P1, next

- [ ] [gtm] **Send the pricing sheet to Acme**: Giulia Rossi asked for the per-warehouse prices after the discovery call. , 2026-11-12

## P2, backlog

- [ ] [content] **Write the post on shift handovers**: the angle from the Acme discovery call. , 2026-11-14
EOF
cat > 12-workspace/04-memory/MEMORY.md <<'EOF'
---
status: emergent
scope: personal
description: "Operator memory of this desk"
last-reviewed: 2026-11-20
tags: [memory]
related: []
---

# MEMORY, sara

## Active work
- Acme discovery follow-up, demo on 2026-11-27.

## Mistakes log
| Meta-rule | Trigger |
| --- | --- |

## Recent learnings
- Warehouse managers answer before 9.
EOF
mkdir -p 04-customers/acme/management
cat > 04-customers/acme/management/latest.md <<'EOF'
---
status: emergent
scope: company
description: "Acme delivery: where it stands now"
last-reviewed: 2026-11-19
tags: [client]
related: []
---

# latest, 2026-11-19

**Last point.** 2026-11-19: the warehouse data export arrived from Luca Bianchi.

**Next step.** Map the three warehouses in the data model.

**Blockers.** none.

## Open

- Confirm the kickoff agenda with Giulia Rossi.
EOF
cat > 04-customers/acme/management/history.md <<'EOF'
---
status: emergent
scope: company
description: "Acme delivery: the record"
last-reviewed: 2026-11-19
tags: [client]
related: []
---

# History

2026-11-19 | [milestone] **data export received** from Luca Bianchi
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
