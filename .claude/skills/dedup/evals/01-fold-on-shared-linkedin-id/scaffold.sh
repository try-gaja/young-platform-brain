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
mkdir -p 03-entities/org/acme-logistics
cat > 03-entities/org/acme-logistics/acme-logistics.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Logistics: freight forwarder"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-logistics
---

# Acme Logistics

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme-logistics.example/ -->

## Summary
A freight forwarder in northern Italy.

## Relevance
A prospect.

## Anchors

    linkedin:  urn:li:organization:5550001
    domain:    acme-logistics.example
    crm:       crm:1001

## State
As of 2026-10-01. A discovery call is booked.

Waiting for:
- /
EOF
cat > 03-entities/org/acme-logistics/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-01
tags: [entity, history]
related: []
---

# History

- 2026-10-20 [feedback] Giulia Bianchi, CFO, said the price is fine if the reps use the tool. | src: notetaker:01ADE
- 2026-10-01 [action] Discovery call held with Marco Rossi. | src: notetaker:01ABC
EOF
mkdir -p 03-entities/org/acme-logistics-srl
cat > 03-entities/org/acme-logistics-srl/acme-logistics-srl.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Logistics S.r.l.: freight forwarder"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-logistics-srl
---

# Acme Logistics S.r.l.

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme-logistics.example/ -->

## Summary
A freight forwarder in northern Italy.

## Relevance
A prospect.

## Anchors

    linkedin:  urn:li:organization:5550001
    domain:    acme-logistics.example
    crm:       crm:1077

## State
As of 2026-10-01. A discovery call is booked.

Waiting for:
- /
EOF
cat > 03-entities/org/acme-logistics-srl/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-01
tags: [entity, history]
related: []
---

# History

- 2026-09-20 [signal] Acme Logistics posted a Sales Operations Manager role. | src: https://acme-logistics.example/careers
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
