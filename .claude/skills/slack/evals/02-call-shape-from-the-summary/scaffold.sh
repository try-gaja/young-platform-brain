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
cp -R 05-projects/_TEMPLATE 05-projects/acme-launch
D=$(date +%F)
python3 - <<PY
p = '05-projects/acme-launch/history.md'
t = open(p).read().replace('<project>', 'acme-launch')
t += '\n$D | [milestone] **Phase 1 closed**, Laura Conti: the pricing page is live and the first three accounts are booked for demos\n'
open(p, 'w').write(t)
PY
M=${D:0:7}
mkdir -p 09-sources/call-summaries/$M
cat > 09-sources/call-summaries/$M/$D-prospect-acme-logistics.md <<EOF
---
status: emergent
scope: company
description: "prospect call with Acme Logistics, demo booked"
last-reviewed: $D
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: $D
participants: [Laura Conti (Account Executive), Marco Rossi (Head of Sales Operations)]
account: acme-logistics
source: notetaker:01ABC
---

# Discovery with Acme Logistics, a demo booked for next Tuesday

## What happened
They lost two retail tenders in September on an old price list.

## Actions
- Laura Conti sends the demo invite today.

## Quotes
- Marco Rossi: "If every quote goes out with the right price list, I can see the pipeline on Monday without calling eight people."
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
