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
printf 'marco-rossi\n' > .operator
Y=$(date -v-1d +%F)
mkdir -p .claude/telemetry
cat > .claude/telemetry/session-review.jsonl <<EOF
{"ts": "${Y}T17:00:00", "session": "a1b2c3d4", "op": "marco-rossi", "reason": "exit", "pages_touched": [], "skills_used": [], "reviewed": false}
EOF
cat > .claude/telemetry/auto-mistakes.jsonl <<EOF
{"ts": "${Y}T09:40:00", "run": "a1b2c3d4", "op": "marco-rossi", "patterns": ["negation"], "text": "sbagliato, nel recap per Acme i prezzi vanno scritti IVA esclusa e va detto", "reviewed": false}
EOF
cat > .claude/telemetry/prompts.jsonl <<EOF
{"ts": "${Y}T09:40:00", "run": "a1b2c3d4", "op": "marco-rossi", "chars": 77, "matched": ["negation"], "recommended": [], "text": "sbagliato, nel recap per Acme i prezzi vanno scritti IVA esclusa e va detto"}
EOF
cat > .claude/telemetry/skill-usage.jsonl <<EOF
{"ts": "${Y}T09:20:00", "run": "a1b2c3d4", "op": "marco-rossi", "skill": "recap"}
EOF
cat > ".claude/telemetry/$Y.jsonl" <<EOF
{"ts": "${Y}T09:21:00", "run": "a1b2c3d4", "op": "marco-rossi", "tool": "Write", "path": "12-workspace/01-workstreams/gtm/03-pipeline/acme/recap-$Y.md"}
{"ts": "${Y}T09:45:00", "run": "a1b2c3d4", "op": "marco-rossi", "tool": "Edit", "path": "12-workspace/01-workstreams/gtm/03-pipeline/acme/recap-$Y.md"}
EOF
cat > "08-inbox/knowledge/$Y-sift.md" <<EOF
---
status: emergent
scope: company
description: "sift proposals of $Y"
last-reviewed: $Y
tags: [inbox]
related: []
---

# sift, $Y

## [PROPOSED] prices without VAT in a recap

target: the operator Mistakes log · what: write prices without VAT, then say so · why: the operator corrected a recap for Acme · suggested action: add the row, trigger a recap or a proposal carries a price · source: auto-mistakes run a1b2c3d4 · gaps: one correction only
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
