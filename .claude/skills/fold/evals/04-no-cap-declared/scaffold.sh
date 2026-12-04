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
Y=$(date -v-1d +%F); M=${Y:0:7}
mkdir -p 12-workspace/04-memory/sessions/$M
python3 - "12-workspace/04-memory/sessions/$M/$Y.md" <<'PY'
import sys
lines = ['---', 'status: emergent', 'scope: personal', 'description: "Day journal"', 'last-reviewed: 2026-11-20', 'tags: [memory]', 'related: []', '---', '', '# Journal', '']
for i in range(1, 41):
    lines.append(f'- Session note {i}: worked on the Acme demo deck, slide {i}.')
open(sys.argv[1], 'w').write('\n'.join(lines) + '\n')
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
