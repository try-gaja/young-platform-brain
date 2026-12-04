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
mkdir -p "12-workspace/04-memory/sessions/$M" 12-workspace/04-memory/archive/mistakes 12-workspace/01-workstreams/gtm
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

## Role
Account executive at a software company selling to logistics operators.

## How to talk to the operator
- Language: Italian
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
- The Acme proposal, pricing waiting on Giulia Rossi

## Mistakes log
| Meta-rule | Trigger |
| --- | --- |
| Write prices without VAT, then say so | a proposal or a recap carries a price |

## Recent learnings
EOF
T=$(LC_ALL=C date +%a | tr '[:upper:]' '[:lower:]'); N=$(LC_ALL=C date -v+1d +%a | tr '[:upper:]' '[:lower:]')
cat > 12-workspace/RHYTHM.md <<EOF
---
status: emergent
scope: personal
description: "The week of marco-rossi"
last-reviewed: 2026-11-20
tags: [workspaces]
related: []
---

# Rhythm

| Day | What | Call |
|---|---|---|
| daily | Prepare today's calls | research |
| $T | Check the brain | brain-lint |
| $N | Review the pipeline | pipeline-review |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
