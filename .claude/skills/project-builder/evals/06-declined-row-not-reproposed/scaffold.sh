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
mkdir -p 12-workspace/04-memory 12-workspace/02-projects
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

- [ ] [gtm] **Rebuild the client onboarding guide**: Acme kicks off on 2026-12-15 and the current guide names tools nobody uses; done when Acme uses it at the kickoff. , 2026-11-16
- [ ] [gtm] **Agree the warehouse pilot scope**: waiting for Giulia Rossi of Acme to send the incident report. , 2026-11-13

## P2, backlog

- [ ] [personal] **Renew the train pass**: before the end of the month. , 2026-11-15
EOF
python3 - <<'PY'
p = '.claude/skills/project-builder/memory.md'
t = open(p).read()
t = t.replace('## STOP records\n\n_(empty)_', '## STOP records\n\n2026-11-05 | Rebuild the client onboarding guide | not approved: the operator keeps the current guide until the Acme kickoff is confirmed')
open(p, 'w').write(t)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
