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

# --- the desk: an operator and a bench, which a clone does not carry ---
echo eval > .operator
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/lists 12-workspace/04-memory
cat > 12-workspace/USER.md <<'EOF'
---
status: emergent
scope: personal
description: "Operator profile for the eval run"
last-reviewed: 2026-11-22
tags: [preferences]
related: []
---

# Operator

Conversation in Italian, files in English. Sells for Acme, a B2B software company.
EOF

# --- the case, Acme data ---
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/campaigns
cat > 12-workspace/01-workstreams/gtm/02-prospecting/campaigns/logistics-mid-market.md <<'EOF'
---
status: emergent
scope: personal
description: "Campaign strategy, Logistics mid-market"
last-reviewed: 2026-11-10
tags: [gtm, outbound]
related: []
---

# Campaign: Logistics mid-market

## Angle

Empty kilometres cut on every route.

## Offer

The route-cost audit.
EOF
python3 - <<'PY'
def put(path, old, new):
    t = open(path, encoding="utf-8").read()
    assert old in t, (path, old)
    open(path, "w", encoding="utf-8").write(t.replace(old, new, 1))

put("02-wiki/03-sales-enablement/01-context/01-sales-process/objection-library.md",
    "| *[the objection]* | *[number]* | *[stage]* | *[role]* | *[information gap, risk perception or hidden blocker]* | *[the block in objection answers, or none yet]* |",
    "| We already have a TMS | 6 | first touch | head of operations | hidden blocker | We already have a TMS |")
put("02-wiki/03-sales-enablement/01-context/02-scripts/objection-answers.md",
    "### [Objection, in their words]",
    "### We already have a TMS\n\n"
    "- **Type**: hidden blocker\n"
    "- **What they might actually mean**: the TMS records the trips, nobody plans the return legs\n"
    "- **The question that tells you which**: which routes are still planned by hand the night before?\n"
    "- **The answer**: the TMS stays; we plan the return legs it records\n"
    "- **What you ask next**: how many empty returns did last month have?\n\n"
    "### [Objection, in their words]")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
