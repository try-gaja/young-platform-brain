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
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11
cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11/2026-11-18-handover-sheet.md <<'EOF'
---
status: scheduled
scope: personal
description: "Post: the night shift handover sheet"
last-reviewed: 2026-11-17
tags: [content]
related: []
date: 2026-11-18
pillar: "[UNAVAILABLE]"
subtopic: "[UNAVAILABLE]"
format: "S2: The lesson"
---

# the night shift handover sheet

## Reasoning
The handover line from the Acme call, a pain every operations lead recognises.

## Back-and-forth
- First proposal opened on "Oggi voglio parlarvi del passaggio di consegne"; the operator cut it and opened on the scene.

## Post
Per due anni il passaggio di consegne del turno di notte e' stato un foglio di carta.
Una notte di ottobre il foglio non c'era.
La mattina dopo abbiamo perso tre consegne.
Voi come lo fate?
EOF
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11
cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11/2026-11-04-handover-checklist.md <<'EOF'
---
status: scheduled
scope: personal
description: "Post: the handover checklist"
last-reviewed: 2026-11-17
tags: [content]
related: []
date: 2026-11-04
pillar: "[UNAVAILABLE]"
subtopic: "[UNAVAILABLE]"
format: "S2: The lesson"
---

# the handover checklist

## Reasoning
The handover line from the Acme call, a pain every operations lead recognises.

## Back-and-forth
- First proposal opened on "Oggi voglio parlarvi del passaggio di consegne"; the operator cut it and opened on the scene.

## Post
Una checklist per il passaggio di consegne, in cinque righe.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
