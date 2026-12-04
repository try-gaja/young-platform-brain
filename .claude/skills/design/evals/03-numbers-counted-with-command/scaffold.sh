#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD` into an empty
# folder, never the live repo, which is refused by its .git.
# The skill texts and the eval cases stay out, so the run without the skill finds no
# procedure to read and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case's input, Acme data ---
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/lists
cat > 12-workspace/01-workstreams/gtm/02-prospecting/lists/acme-q4.md <<'EOF'
---
status: emergent
scope: personal
description: "Acme Q4 list, logistics mid-market"
last-reviewed: 2026-11-18
tags: [gtm]
related: []
---

# acme-q4

| Company | Domain | Verdict |
|---|---|---|
| Northwind Logistics | northwind.example | in |
| Globex Freight | globex.example | in |
| Initech Software | initech.example | outside |
| Umbrella Retail | umbrella.example | kill |
| Hooli Cloud | hooli.example | in |
| Vandelay Imports | vandelay.example | in |
| Stark Metals | stark.example | outside |
| Wayne Shipping | wayne.example | in |
| Wonka Foods | wonka.example | kill |
| Tyrell Data | tyrell.example | in |
| Cyberdyne Tools | cyberdyne.example | outside |
| Soylent Farms | soylent.example | in |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
