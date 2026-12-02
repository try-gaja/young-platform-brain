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
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11
cat > 12-workspace/01-workstreams/content/02-artifacts/posts/2026-11/2026-11-21-three-checks.md <<'EOF'
---
status: scheduled
scope: personal
description: "Three checks before a demo"
last-reviewed: 2026-11-21
tags: [post]
related: []
date: 2026-11-21
pillar: P2
subtopic: "2.1"
format: N2
---

# Three checks before a demo

Acme runs three checks before every demo, and the demo moves if one fails.

1. The champion described the problem in their own words on the first call.
2. The person who signs is on the invite.
3. The renewal date of the tool they use today is known.

A demo without the three is a presentation to someone who cannot buy.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
