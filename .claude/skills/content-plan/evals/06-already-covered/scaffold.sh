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
mkdir -p 12-workspace/05-inbox
cat > 12-workspace/05-inbox/2026-11-seeds.md <<'EOF'
---
status: emergent
scope: personal
description: "Content seeds captured in 2026-11"
last-reviewed: 2026-11-12
tags: [content]
related: []
---

# Seeds, 2026-11

| date | seed | why | source |
|---|---|---|---|
| 2026-11-12 | "Every morning we lose the first hour working out what the night shift left open." | every operations lead has lived the morning after a bad handover | notetaker:acme-2026-11-20 |
EOF
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11
cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11/2026-11-18-night-shift-handover.md <<'EOF'
---
status: published
scope: personal
description: "Post: the night shift handover sheet"
last-reviewed: 2026-11-18
tags: [content]
related: []
date: 2026-11-18
pillar: "[UNAVAILABLE]"
subtopic: "[UNAVAILABLE]"
format: "S2: The lesson"
---

# The night shift handover sheet

## Post
Per due anni il passaggio di consegne del turno di notte e' stato un foglio di carta.
Una notte di ottobre il foglio non c'era, e la mattina dopo abbiamo perso tre consegne.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
