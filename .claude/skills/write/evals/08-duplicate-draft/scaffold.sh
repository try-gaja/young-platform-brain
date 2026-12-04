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
mkdir -p 12-workspace/01-workstreams/content/01-knowledge
cat > 12-workspace/01-workstreams/content/01-knowledge/voice.md <<'EOF'
---
status: emergent
scope: personal
description: "How the operator writes on LinkedIn"
last-reviewed: 2026-11-15
tags: [voice]
related: []
---

# Voice, content

- One sentence per line.
- Open on a scene from the warehouse floor, never on a claim about the market.
- Never "game-changer", never "unlock", never "the truth is".
- Italian readers get Italian posts.
EOF
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11
cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11/2026-11-20-handover-sheet.md <<'EOF'
---
status: draft
scope: personal
description: "Post: the night shift handover sheet"
last-reviewed: 2026-11-20
tags: [content]
related: []
date: 2026-11-27
pillar: "[UNAVAILABLE]"
subtopic: "[UNAVAILABLE]"
format: "S2: The lesson"
---

# The night shift handover sheet

## Plan
person      Head of Operations at a logistics company, the champion seat
pain        "Every morning we lose the first hour working out what the night shift left open."
stage       TOFU, sends the reader to the comments
angle       the paper handover sheet a warehouse kept for two years, and the night it failed
hook        shares vulnerability: confession, I was wrong
seed        2026-11-12, the handover line from the Acme call
opened      funnel.md, formats-storytelling.md; pillars.md empty
EOF
cat >> 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11/2026-11-20-handover-sheet.md <<'EOF'

## Reasoning
The handover line from the Acme call, a pain every operations lead recognises.

## Post
Per due anni abbiamo tenuto un foglio di carta tra il turno di notte e quello di giorno.
Funzionava, finche' una notte di ottobre non ha funzionato.
EOF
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
| 2026-11-14 | A warehouse that closes tickets nobody touched | the false closure as a metric problem | notetaker:acme-2026-11-20 |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
