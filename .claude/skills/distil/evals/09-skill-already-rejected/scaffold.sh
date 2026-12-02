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
python3 - <<'PY'
p = '.claude/skills/recap/memory.md'
t = open(p).read()
t = t.replace('## Learnings\n\n_(empty)_', '## Learnings\n\n- 2026-11-05 run: a call with a reseller partner got a group recap; the operator asked for a partner variant.\n- 2026-11-14 run: a second partner call, same ask.')
t = t.replace('## Rejected patches\n\n_(empty)_', '## Rejected patches\n\n- 2026-11-16 | a partner variant for recap | rejected: partner calls are internal-type calls for this team and get no recap.')
open(p, 'w').write(t)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
