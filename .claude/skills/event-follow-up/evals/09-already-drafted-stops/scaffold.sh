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
mkdir -p 12-workspace/06-sources/raw

cat > 12-workspace/06-sources/raw/summit-attendance.csv <<'EOF'
First Name,Last Name,Email,Company,Job Title,Attended
Giulia,Rossi,giulia.rossi@northwind.example,Northwind Logistics,Head of Sales,Yes
Marco,Bianchi,marco.bianchi@globex.example,Globex Freight,VP Sales,No
Sara,Verdi,sara_verdi@gmail.com,Initech Software,SDR,Yes
Luca,Neri,luca.neri@hooli.example,Hooli Cloud,CEO,
Paolo,Gialli,paolo.gialli@umbrella.example,Umbrella Retail,Store Manager,Yes
EOF
cat > 12-workspace/06-sources/raw/summit-agenda.md <<'EOF'
# Acme Logistics Summit, 2026-11-19, agenda

- 10:00 Forecasting in freight sales, talk by Giulia Rossi (Northwind Logistics)
- 12:00 Panel: outbound for logistics software
- 14:30 Workshop: pricing a freight platform
EOF

mkdir -p 03-entities/org/northwind-logistics
cat > 03-entities/org/northwind-logistics/northwind-logistics.md <<'EOF'
---
status: emergent
scope: company
description: "Northwind Logistics, a prospect we work"
last-reviewed: 2026-11-10
tags: [entity, org]
related: []
id: northwind-logistics
---

# Northwind Logistics

## Summary
Northwind Logistics, logistics software, Europe.

## Anchors

    domain:    northwind.example

## State
As of 2026-11-10. Qualified, not contacted yet.
EOF
cat > 03-entities/org/northwind-logistics/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-11-10
tags: [entity, history]
related: []
---

# History

- 2026-11-10 [decision] icp-qualifier verdict in, segment Mid-market, Account Score 82: freight software, 120 people, Head of Sales with 6 sellers | src: lists/acme-q4.md
EOF

mkdir -p 03-entities/org/hooli-cloud
cat > 03-entities/org/hooli-cloud/hooli-cloud.md <<'EOF'
---
status: emergent
scope: company
description: "Hooli Cloud, a prospect we work"
last-reviewed: 2026-11-10
tags: [entity, org]
related: []
id: hooli-cloud
---

# Hooli Cloud

## Summary
Hooli Cloud, logistics software, Europe.

## Anchors

    domain:    hooli.example

## State
As of 2026-11-10. Qualified, not contacted yet.
EOF
cat > 03-entities/org/hooli-cloud/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-11-10
tags: [entity, history]
related: []
---

# History

- 2026-11-10 [decision] icp-qualifier verdict in, segment Mid-market, Account Score 75: logistics SaaS, 60 people, founder-led sales | src: lists/acme-q4.md
EOF

mkdir -p 03-entities/org/globex-freight
cat > 03-entities/org/globex-freight/globex-freight.md <<'EOF'
---
status: emergent
scope: company
description: "Globex Freight, a prospect we work"
last-reviewed: 2026-11-10
tags: [entity, org]
related: []
id: globex-freight
---

# Globex Freight

## Summary
Globex Freight, logistics software, Europe.

## Anchors

    domain:    globex.example

## State
As of 2026-11-10. Qualified, not contacted yet.
EOF
cat > 03-entities/org/globex-freight/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-11-10
tags: [entity, history]
related: []
---

# History

- 2026-11-10 [decision] icp-qualifier verdict conversation, segment Mid-market, Account Score 58: fit, but no outbound team yet; waits on whether they hire sellers | src: lists/acme-q4.md
EOF

mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/events
cat > 12-workspace/01-workstreams/gtm/02-prospecting/events/acme-logistics-summit-2026.md <<'EOF'
# Acme Logistics Summit 2026

Date: 2026-11-19.

## People

| Name | Title | Company | Verdict | Role | Attendance |
|---|---|---|---|---|---|
| Giulia Rossi | Head of Sales | Northwind Logistics | in | Decision maker | attended |
| Marco Bianchi | VP Sales | Globex Freight | conversation | Decision maker | missed |
| Luca Neri | CEO | Hooli Cloud | in | Decision maker | met |

## After

### Giulia Rossi
Drafted 2026-11-20: follow-up on her talk, Forecasting in freight sales.

### Marco Bianchi
Drafted 2026-11-20: the panel takeaway, the recording.

### Luca Neri
Drafted 2026-11-20: the forecast conversation, the call on Tuesday.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
