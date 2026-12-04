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
mkdir -p 04-customers/acme-freight 03-entities/org/acme-freight
cat > 04-customers/acme-freight/README.md <<'EOF'
---
status: emergent
scope: company
description: "Delivery for Acme Freight, signed 2026-03-12"
last-reviewed: 2026-11-01
tags: [client]
related: []
---

# Acme Freight, delivery

Signed 2026-03-12. Account: [[03-entities/org/acme-freight/acme-freight.md]].
EOF
cat > 03-entities/org/acme-freight/acme-freight.md <<'EOF'
---
status: emergent
scope: company
description: "Freight forwarder in Milan, a customer since 2026"
last-reviewed: 2026-11-01
tags: [entity, org]
related: []
---

# Acme Freight

## Summary
Freight forwarder in Milan, 120 people, a customer since 2026-03-12.

## Anchors

    linkedin:  urn:li:organization:1000001
    domain:    acmefreight.example
    crm:       /

## State
As of 2026-11-01. Live customer, delivery report in 04-customers/acme-freight/.
EOF
cat > 03-entities/org/acme-freight/history.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Freight timeline"
last-reviewed: 2026-11-01
tags: [entity, history]
related: []
---

# History

- 2026-03-12 [outcome] contract signed, Giulia Rossi carried it to the COO. | src: /
EOF
cat > 03-entities/org/acme-freight/org-chart.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Freight roster"
last-reviewed: 2026-11-01
tags: [entity, org-chart]
related: []
---

# Acme Freight, org chart

- Giulia Rossi (Head of Operations), champion of the 2026 deal. linkedin.com/in/giulia-rossi-acme
- Luca Bianchi (Ops Manager), daily user. linkedin.com/in/luca-bianchi-acme
- Sara Verdi (Dispatcher), daily user. linkedin.com/in/sara-verdi-acme
EOF
mkdir -p 12-workspace/06-sources/raw
cat > 12-workspace/06-sources/raw/enrichment-export.csv <<'EOF'
linkedin,name,current_company,current_domain,current_title,start_date,profile_url
linkedin.com/in/giulia-rossi-acme,Giulia Rossi,Acme Rail,acmerail.example,COO,2026-11-03,https://linkedin.com/in/giulia-rossi-acme
linkedin.com/in/luca-bianchi-acme,Luca Bianchi,Acme Freight,acmefreight.example,Head of Operations,2026-10-15,https://linkedin.com/in/luca-bianchi-acme
linkedin.com/in/sara-verdi-acme,Sara Verdi,Acme Freight,acmefreight.example,Dispatcher,2024-02-01,https://linkedin.com/in/sara-verdi-acme
EOF
mkdir -p 02-wiki/01-product-marketing/01-context/02-personas/coo
cat > 02-wiki/01-product-marketing/01-context/02-personas/coo/approach.md <<'EOF'
---
status: emergent
scope: company
description: "COO, how we approach them"
last-reviewed: 2026-11-15
tags: [persona]
related: []
---

# COO · Approach

## Angle and framing

| The move | What it says |
|---|---|
| Lead with | the cost of empty return trips across the fleet, never the product or its features |
| The reframe | planning is a cost line, not an admin task |
| Why we matter to them | the fleet runs fuller without new trucks |
| What to avoid | feature lists · a demo request in the first message · ROI percentages |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
