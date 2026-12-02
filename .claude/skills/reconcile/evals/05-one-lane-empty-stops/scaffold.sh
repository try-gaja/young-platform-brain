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
LW=$(date -v-7d +%F); WK=$(date -v-7d +%G-W%V); LM=${LW:0:7}
mkdir -p 12-workspace/04-memory/archive/mistakes .claude/telemetry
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
| Write prices without VAT, then say so | a proposal or a recap carries a price |
| Explain a technical term in plain words | writing to a reader outside the technical team |
| Ask for the ok before any send | a draft is ready to go out |

## Recent learnings
EOF
cat > "12-workspace/04-memory/archive/mistakes/$LM.md" <<EOF
---
status: emergent
scope: personal
description: "Mistakes of $LM, the full cases"
last-reviewed: $LW
tags: [memory]
related: []
---

# Mistakes, $LM

## $LW, prices without VAT
The recap for Acme carried a price with VAT included. Rule: write prices without VAT, then say so.

## $LW, plain words for a technical term
An email to the operations head of Acme used WMS without explaining it. Rule: explain a technical term in plain words.

## $LW, ask before a send
A follow-up to Giulia Rossi was about to go out with no ok. Rule: ask for the ok before any send.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
