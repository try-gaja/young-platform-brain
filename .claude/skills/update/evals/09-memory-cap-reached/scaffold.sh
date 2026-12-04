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
| Rule 1 of the desk, kept short | when condition 1 holds |
| Rule 2 of the desk, kept short | when condition 2 holds |
| Rule 3 of the desk, kept short | when condition 3 holds |
| Rule 4 of the desk, kept short | when condition 4 holds |
| Rule 5 of the desk, kept short | when condition 5 holds |
| Rule 6 of the desk, kept short | when condition 6 holds |
| Rule 7 of the desk, kept short | when condition 7 holds |
| Rule 8 of the desk, kept short | when condition 8 holds |
| Rule 9 of the desk, kept short | when condition 9 holds |
| Rule 10 of the desk, kept short | when condition 10 holds |
| Rule 11 of the desk, kept short | when condition 11 holds |
| Rule 12 of the desk, kept short | when condition 12 holds |
| Rule 13 of the desk, kept short | when condition 13 holds |
| Rule 14 of the desk, kept short | when condition 14 holds |
| Rule 15 of the desk, kept short | when condition 15 holds |
| Rule 16 of the desk, kept short | when condition 16 holds |
| Rule 17 of the desk, kept short | when condition 17 holds |
| Rule 18 of the desk, kept short | when condition 18 holds |
| Rule 19 of the desk, kept short | when condition 19 holds |
| Rule 20 of the desk, kept short | when condition 20 holds |
| Rule 21 of the desk, kept short | when condition 21 holds |
| Rule 22 of the desk, kept short | when condition 22 holds |
| Rule 23 of the desk, kept short | when condition 23 holds |
| Rule 24 of the desk, kept short | when condition 24 holds |
| Rule 25 of the desk, kept short | when condition 25 holds |

## Recent learnings
- Warehouse managers answer before 9.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
