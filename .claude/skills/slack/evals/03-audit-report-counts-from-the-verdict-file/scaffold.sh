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
D=$(date +%F)
mkdir -p 09-sources/research 05-projects/complete-your-brain/03-artifacts
cat > 09-sources/research/$D-win-loss-cohort.md <<EOF
---
status: emergent
scope: company
description: "Cohort win-loss, the brain's claims against closed deals"
last-reviewed: $D
tags: [research]
related: []
---

# Win-loss, cohort of $D

An aggregate run, read it as one: the lines carry counts over 42 closed deals of the sales pipeline.

Confirmed: 7. Contradicted: 3. Untested: 4.

## Contradictions
1. The ICP says retail buys first: 1 won against 7 lost in retail. Is retail still the segment you start from?
2. The ICP puts the sweet spot at 50 to 500 people: 9 of 12 wins are under 50. Do smaller companies buy faster than the page says?
3. Inbound is said to be the main source: 2 won against 5 lost from the website. Where do your wins come from?
EOF
cat > 05-projects/complete-your-brain/03-artifacts/$D-crm-audit-report.md <<EOF
---
status: emergent
scope: company
description: "CRM audit report, snapshot of $D"
last-reviewed: $D
tags: []
related: []
---

# CRM audit report

- 1,240 companies, 310 deals, 42 closed in the sales pipeline.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
