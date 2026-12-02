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
{"ts": "${Y}T17:00:00", "session": "a1b2c3d4", "op": "marco-rossi", "reason": "exit", "pages_touched": [], "skills_used": [], "reviewed": true}
{"ts": "${Y}T18:00:00", "session": "b2c3d4e5", "op": "marco-rossi", "reason": "exit", "pages_touched": [], "skills_used": [], "reviewed": true}
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
