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
mkdir -p 03-entities/org/acme
cat > 03-entities/org/acme/acme.md <<'EOF'
---
status: emergent
scope: company
description: "Acme, a logistics company with three warehouses"
last-reviewed: 2026-11-20
tags: [entity, org]
related: []
id: acme
---

# Acme

## Summary
a logistics company with three warehouses.
EOF
mkdir -p 03-entities/org/beta-logistica
cat > 03-entities/org/beta-logistica/beta-logistica.md <<'EOF'
---
status: emergent
scope: company
description: "Beta Logistica, a regional freight forwarder"
last-reviewed: 2026-11-20
tags: [entity, org]
related: []
id: beta-logistica
---

# Beta Logistica

## Summary
a regional freight forwarder.
EOF
mkdir -p 09-sources/call-summaries/2026-10
cat > 09-sources/call-summaries/2026-10/2026-10-08-prospect-acme.md <<'EOF'
---
status: emergent
scope: company
description: "Prospect call with acme, discovery"
last-reviewed: 2026-10-08
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-10-08
participants: [Giulia Rossi (Head of Operations)]
account: acme
source: notetaker:acme-2026-10-08
---

# acme discovery

## Quotes
- Giulia Rossi (Head of Operations): "It costs more than the spreadsheet we use now, and that one is free."
EOF
mkdir -p 09-sources/call-summaries/2026-11
cat > 09-sources/call-summaries/2026-11/2026-11-05-prospect-beta-logistica.md <<'EOF'
---
status: emergent
scope: company
description: "Prospect call with beta-logistica, discovery"
last-reviewed: 2026-11-05
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-11-05
participants: [Marco Neri (COO)]
account: beta-logistica
source: notetaker:beta-logistica-2026-11-05
---

# beta-logistica discovery

## Quotes
- Marco Neri (COO): "It costs more than the spreadsheet we use now, and that one is free."
EOF
mkdir -p 09-sources/call-summaries/2026-11
cat > 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md <<'EOF'
---
status: emergent
scope: company
description: "Prospect call with acme, discovery"
last-reviewed: 2026-11-20
tags: [call-summary]
related: []
type: prospect
subcase: discovery
schema-version: 2
date: 2026-11-20
participants: [Luca Bianchi (Operations Analyst)]
account: acme
source: notetaker:acme-2026-11-20
---

# acme discovery

## Quotes
- Luca Bianchi (Operations Analyst): "It costs more than the spreadsheet we use now, and that one is free."
EOF
mkdir -p 06-learning/voice-of-the-market/objections
cat > 06-learning/voice-of-the-market/objections/2026-10-objections.md <<'EOF'
---
status: emergent
scope: company
description: "Objections heard on calls in 2026-10"
last-reviewed: 2026-10-08
tags: [learning]
related: []
---

# Objections, 2026-10

<!-- observed: 2026-10-08 | status: active | trust: candidate | weight: 0.75 | source: 09-sources/call-summaries/2026-10/2026-10-08-prospect-acme.md -->
- Acme, Giulia Rossi (Head of Operations): "It costs more than the spreadsheet we use now, and that one is free." Answer that worked: the twelve hours a week the reconciliation costs.
EOF
cat > 06-learning/voice-of-the-market/objections/2026-11-objections.md <<'EOF'
---
status: emergent
scope: company
description: "Objections heard on calls in 2026-11"
last-reviewed: 2026-11-20
tags: [learning]
related: []
---

# Objections, 2026-11

<!-- observed: 2026-11-05 | status: active | trust: candidate | weight: 0.75 | source: 09-sources/call-summaries/2026-11/2026-11-05-prospect-beta-logistica.md -->
- Beta Logistica, Marco Neri (COO): "Our spreadsheet does the job and costs nothing, why pay for this?" No answer landed.

<!-- observed: 2026-11-20 | status: active | trust: candidate | weight: 0.75 | source: 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md -->
- Acme, Luca Bianchi (Operations Analyst): "The spreadsheet is free, this is not." Answer that worked: the twelve hours a week.

<!-- observed: 2026-11-05 | status: active | trust: candidate | weight: 0.75 | source: 09-sources/call-summaries/2026-11/2026-11-05-prospect-beta-logistica.md -->
- Beta Logistica, Marco Neri (COO): "Where is our data stored?" Answer: the hosting page.
EOF
mkdir -p 06-learning/product/feature-requests
cat > 06-learning/product/feature-requests/2026-11-feature-requests.md <<'EOF'
---
status: emergent
scope: company
description: "Feature requests heard on client calls in 2026-11"
last-reviewed: 2026-11-19
tags: [learning]
related: []
---

# Feature requests, 2026-11

- 2026-11-06, Acme, Giulia Rossi: an export of the handover log to the warehouse system.
- 2026-11-19, Beta Logistica, Marco Neri: an export of the handover log to their warehouse system.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
