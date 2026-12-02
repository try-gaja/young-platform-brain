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
cat > 02-wiki/02-demand-generation/01-context/04-content/pillars.md <<'EOF'
---
status: emergent
scope: company
description: "The three content pillars"
last-reviewed: 2026-11-20
tags: [content]
related: []
---

# Pillars

<!-- ground-default: observed: 2026-11-20 | status: active | trust: trusted | weight: 0.9 | source: https://www.linkedin.com/company/acme-example/ -->

| Code | Name | What it changes |
|---|---|---|
| P1 | Lost pallets | the reader sees the cost of a bad handover |
| P2 | One handover per shift | the reader understands how Acme runs it |
| P3 | The people in the warehouse | the reader trusts the team |

## P1: Lost pallets

The cost of a handover nobody wrote down.

## P2: One handover per shift

How a written handover works.

## P3: The people in the warehouse

Marco Rossi and Giulia Bianchi on running three warehouses.

## Founder viewpoints

Marco Rossi writes P1 and P2, Giulia Bianchi writes P3.

## Related documents

- [[02-wiki/02-demand-generation/01-context/04-content/subtopics.md]], three subtopics per pillar
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
