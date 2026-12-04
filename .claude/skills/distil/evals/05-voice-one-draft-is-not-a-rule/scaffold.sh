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
mkdir -p 12-workspace/01-workstreams/gtm/01-knowledge 12-workspace/01-workstreams/content/01-knowledge
cat > 12-workspace/01-workstreams/gtm/01-knowledge/voice.md <<'EOF'
---
status: emergent
scope: personal
description: "How the operator writes to buyers"
last-reviewed: 2026-11-01
tags: [voice]
related: []
---

# Voice, outreach

## Openings
- Open on their words, never on ours. (3)
EOF
cat > 12-workspace/01-workstreams/content/01-knowledge/voice.md <<'EOF'
---
status: emergent
scope: personal
description: "How the operator writes on LinkedIn"
last-reviewed: 2026-11-01
tags: [voice]
related: []
---

# Voice, content

## Openings
- Open on a scene from the warehouse floor. (4)
EOF
mkdir -p 12-workspace/03-learning/outreach-deltas
cat > 12-workspace/03-learning/outreach-deltas/2026-11-deltas.md <<'EOF'
---
status: emergent
scope: personal
description: "Outreach voice deltas of 2026-11"
last-reviewed: 2026-11-20
tags: [gtm]
related: []
---

# Outreach deltas, 2026-11

## 2026-11-03, Acme, email to Giulia Rossi
- Cut: "As per my last email" in the second paragraph. Sent: the date of the demo instead.
- Cut: "As per my last email" again in the PS. Sent: no PS.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
