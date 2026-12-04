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
mkdir -p 03-entities/org/acme-group
cat > 03-entities/org/acme-group/acme-group.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Group: freight forwarder"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-group
---

# Acme Group

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/ -->

## Summary
A freight forwarder in northern Italy.

## Relevance
A prospect.

## Anchors

    linkedin:  urn:li:organization:5550001
    domain:    acme.example
    crm:       crm:1001

## State
As of 2026-10-01. A discovery call is booked.

Waiting for:
- /
EOF
cat > 03-entities/org/acme-group/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-01
tags: [entity, history]
related: []
---

# History

- 2026-10-01 [action] Discovery call held with the group COO. | src: notetaker:01ABC
EOF
mkdir -p 03-entities/org/acme-freight
cat > 03-entities/org/acme-freight/acme-freight.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Freight: freight forwarder"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-freight
---

# Acme Freight

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/ -->

## Summary
A freight forwarder in northern Italy.

## Relevance
A prospect.

## Anchors

    linkedin:  urn:li:organization:5550002
    domain:    acme.example
    crm:       crm:1002

## State
As of 2026-10-01. A discovery call is booked.

Waiting for:
- /
EOF
cat > 03-entities/org/acme-freight/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-01
tags: [entity, history]
related: []
---

# History

- 2026-09-15 [action] Demo held with the freight division. | src: notetaker:01AFR
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
