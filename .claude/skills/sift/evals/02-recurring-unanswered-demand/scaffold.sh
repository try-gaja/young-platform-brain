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
{"ts": "${Y}T17:00:00", "session": "q0q0q0q0", "op": "marco-rossi", "reason": "exit", "pages_touched": [], "skills_used": [], "reviewed": false}
{"ts": "${Y}T18:00:00", "session": "q1q1q1q1", "op": "marco-rossi", "reason": "exit", "pages_touched": [], "skills_used": [], "reviewed": false}
{"ts": "${Y}T19:00:00", "session": "q2q2q2q2", "op": "marco-rossi", "reason": "exit", "pages_touched": [], "skills_used": [], "reviewed": false}
EOF
cat > .claude/telemetry/queries.jsonl <<EOF
{"ts": "${Y}T10:00:00", "run": "q0q0q0q0", "op": "marco-rossi", "mode": "answer", "question": "quanto costa il competitor di Acme, versione 1", "topic": "competitor-pricing", "answered": "none", "paths": [], "gap": "no competitor price on record", "reviewed": false}
{"ts": "${Y}T11:00:00", "run": "q1q1q1q1", "op": "marco-rossi", "mode": "answer", "question": "quanto costa il competitor di Acme, versione 2", "topic": "competitor-pricing", "answered": "none", "paths": [], "gap": "no competitor price on record", "reviewed": false}
{"ts": "${Y}T12:00:00", "run": "q2q2q2q2", "op": "marco-rossi", "mode": "answer", "question": "quanto costa il competitor di Acme, versione 3", "topic": "competitor-pricing", "answered": "none", "paths": [], "gap": "no competitor price on record", "reviewed": false}
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
