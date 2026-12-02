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
printf '\nThe decision log of the project is [[05-projects/_TEMPLATE/decisions.md]].\n' >> '05-projects/_TEMPLATE/latest.md'
Y=$(date -v-1d +%F)
cat > "08-inbox/structural/$Y-brain-lint.md" <<EOF
---
status: emergent
scope: company
description: "brain-lint proposals of $Y"
last-reviewed: $Y
tags: [inbox]
related: []
---

# brain-lint, $Y

## [PROPOSED] the dead link in the project template

target: 05-projects/_TEMPLATE/latest.md · what: the link to 05-projects/_TEMPLATE/decisions.md points at no file · why: every new project copies the template and inherits the dead link · suggested action: drop the line or create the page in the template · source: lint.py check links · gaps: whether the template should carry a decisions page at all
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
