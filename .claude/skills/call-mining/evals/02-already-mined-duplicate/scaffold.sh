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
mkdir -p 06-learning/voice-of-the-market/objections
cat > 06-learning/voice-of-the-market/objections/2026-10-objections.md <<'EOF'
---
status: emergent
scope: company
description: "Objections heard in 2026-10"
last-reviewed: 2026-11-02
tags: [learning]
related: []
---

# Objections, 2026-10

- "we already have a warehouse system" , Beta Logistica, Head of Operations, answer: not answered , notetaker:01ABC, 2026-10-14
EOF
perl -0pi -e 's/\| _\(none yet\)_ \| \| \| \| \|/| 2026-11-02 | notetaker, window 2026-09 to 2026-10 | research | 06-learning\/voice-of-the-market\/objections\/2026-10-objections.md | distil\/learning, brain-fill |/' 09-sources/research/register.md

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
