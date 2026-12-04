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
mkdir -p 12-workspace/01-workstreams/content/02-artifacts/visuals/three-checks/renders
cat > 12-workspace/01-workstreams/content/02-artifacts/visuals/three-checks/README.md <<'EOF'
# three-checks

Claim: Acme runs three checks before every demo, and the demo moves if one fails.
Variant: poster. Rendered 2026-11-21, renders/three-checks-poster.png.
EOF
cat > 12-workspace/01-workstreams/content/02-artifacts/visuals/three-checks/index.html <<'EOF'
<!doctype html><html><body><div id="root" data-width="1080" data-height="1350"><h1>Three checks before a demo</h1></div></body></html>
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
