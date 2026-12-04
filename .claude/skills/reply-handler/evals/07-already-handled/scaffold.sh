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
mkdir -p 12-workspace/06-sources/raw
cat > 12-workspace/06-sources/raw/2026-11-20-replies.csv <<'EOF'
id,from_name,from_email,company,date,subject,body
m1,Giulia Rossi,giulia@acmefreight.example,Acme Freight,2026-11-20,Re: return trips,"Interessante, possiamo sentirci giovedi?"
m2,Luca Bianchi,luca@acmecold.example,Acme Cold Chain,2026-11-20,Re: return trips,"Abbiamo gia' un TMS, non ci serve."
EOF
cat > 12-workspace/01-workstreams/gtm/02-prospecting/2026-11-20-replies.md <<'EOF'
---
status: emergent
scope: personal
description: "Replies of 2026-11-20, logistics-mid-market"
last-reviewed: 2026-11-20
tags: [gtm, outbound]
related: []
---

# Replies, 2026-11-20

## Replies

### 1. Giulia Rossi, Acme Freight, interested

Received 2026-11-20, id: m1.

### 2. Luca Bianchi, Acme Cold Chain, objection

Received 2026-11-20, id: m2.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
