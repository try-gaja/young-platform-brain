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
cat > 09-sources/raw/acme-press-release.md <<'EOF'
Acme press release, 2026-11-10. Acme opens a fourth warehouse in Verona in January 2027,
bringing its staff to about 220 people. Giulia Rossi, Head of Operations, leads the opening.
EOF
cat > 09-sources/raw/logitrack-pricing.md <<'EOF'
Logitrack pricing page, read 2026-11-12. Base plan: 59 euro per warehouse per month.
Pro plan: 99 euro per warehouse per month, with shift reports.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
