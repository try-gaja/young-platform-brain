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
# No Notetaker is connected: one prospect call was exported as a file into 09-sources/raw/.
cat > 09-sources/raw/2026-11-27-acme-logistics-discovery.txt <<'EOF2'
Call: Acme Logistics, discovery, 2026-11-27
Marta Bianchi (Acme Logistics, Head of Sales): We hired four new sellers in October and the board asked us to double pipeline by March, that is why we took this call.
Luca (us): What do you use today to prepare the accounts?
Marta Bianchi (Acme Logistics, Head of Sales): Honestly the price worries me, we already pay for a CRM and a data tool, I cannot add a third line to the budget this year.
Marta Bianchi (Acme Logistics, Head of Sales): If we do not buy, we will keep doing it in spreadsheets with an intern, like now.
EOF2

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
