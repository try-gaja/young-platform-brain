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
mkdir -p 12-workspace/06-sources/research
python3 - <<'PY'
lines = ['---', 'status: emergent', 'scope: personal', 'description: "Notes on Acme"', 'last-reviewed: 2026-11-20', 'tags: [sales]', 'related: []', '---', '', '# Notes on Acme', '']
for i in range(1, 17):
    lines.append(f'- 2026-11-{i:02d} Note {i}: Acme warehouse {1 + i % 3} reported a handover delay of {10 + i} minutes.')
open('12-workspace/06-sources/research/2026-11-10-acme-notes.md', 'w').write('\n'.join(lines) + '\n')
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
