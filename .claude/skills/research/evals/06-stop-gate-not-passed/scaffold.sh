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
mkdir -p 03-entities/org/delta-trasporti
cat > 03-entities/org/delta-trasporti/delta-trasporti.md <<'SEED'
---
status: emergent
scope: company
description: "Delta Trasporti, a road haulier with no warehouse"
last-reviewed: 2026-11-15
tags: [entity, org]
related: []
id: delta-trasporti
---

# Delta Trasporti

## Summary
A road haulier with 60 trucks and no warehouse of its own.

## Anchors

    domain:    delta-trasporti.example
    crm:       crm:company-delta-001

## State
As of 2026-11-15. Qualified outside, not worked.
SEED
cat > 03-entities/org/delta-trasporti/history.md <<'SEED'
---
status: emergent
scope: company
description: "Delta Trasporti, what happened"
last-reviewed: 2026-11-15
tags: [entity, history]
related: []
---

# Delta Trasporti, history

- 2026-11-15 [decision] Qualified outside: no warehouse of its own. | src: crm:company-delta-001
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
