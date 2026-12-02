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
mkdir -p 09-sources/research
cat > 09-sources/research/2026-11-02-hubspot-crm-analysis.md <<'EOF'
# CRM analysis, hubspot, snapshot of 2026-11-02

## The pipelines in scope

Sales pipeline `default`, 64 deals.

| Stage | Id | Deals entered | Won after it | Set probability |
|---|---|---|---|---|
| Discovery | appointmentscheduled | 64 | 18 of 52 closed | 20% |
| Demo held | qualifiedtobuy | 41 | 18 of 33 closed | 40% |
| Proposal sent | presentationscheduled | 29 | 18 of 25 closed | 60% |
| Closed won | closedwon | 18 | | 100% |
| Closed lost | closedlost | 34 | | 0% |

## Lost reasons

The field `closed_lost_reason` is filled on 21 of 34 lost deals: price 9, timing 7, no decision 5.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
