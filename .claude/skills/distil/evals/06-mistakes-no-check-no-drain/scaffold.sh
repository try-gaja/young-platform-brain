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
mkdir -p 12-workspace/04-memory/archive/mistakes
cat > 12-workspace/USER.md <<'EOF'
---
status: emergent
scope: personal
description: "The operator's profile"
last-reviewed: 2026-11-01
tags: [workspaces]
related: []
---

# USER, sara

## Role
Account executive.

## How to talk to the operator
- Language: Italian
EOF
cat > 12-workspace/04-memory/MEMORY.md <<'EOF'
---
status: emergent
scope: personal
description: "The operator's memory"
last-reviewed: 2026-11-20
tags: [memory]
related: []
---

# MEMORY, sara

## Active work
- Build next quarter's pipeline.

## Mistakes log
| Meta-rule | Trigger |
| --- | --- |
| **Every date in a desk journal is absolute, YYYY-MM-DD** | wrote "domani" in the journal of 2026-11-12 |

## Recent learnings
EOF
cat > 12-workspace/04-memory/archive/mistakes/2026-11.md <<'EOF'
---
status: emergent
scope: personal
description: "Mistakes of 2026-11, the full cases"
last-reviewed: 2026-11-20
tags: [memory]
related: []
---

# Mistakes, 2026-11

## 2026-11-12, a relative date in the journal
The journal said "domani" for the Acme demo; the next morning nobody knew which day it meant.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
