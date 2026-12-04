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
mkdir -p 12-workspace/06-sources/raw
D=$(date +%F)
cat > 12-workspace/06-sources/raw/team-pricing.txt <<EOF
Notetaker transcript, id notetaker:01TPM, date $D, 40 minutes
Participants: Laura Conti (us, co-founder), Davide Greco (us, co-founder), Elena Moretti (us, Account Executive)

Davide Greco: We called this to settle the pricing for the logistics segment.
Laura Conti: My proposal is a flat annual licence, no per-seat price, for logistics.
Davide Greco: Agreed. Flat annual licence for logistics from now on.
Laura Conti: Then it is decided.
Elena Moretti: On the accounts: Acme Logistics is alive, the demo is next week.
Davide Greco: Globex Freight is dead, they signed with a competitor.
Laura Conti: Initech Cargo goes dormant until January, nobody chases them before.
Elena Moretti: One idea, maybe we build a mobile app for the reps?
Davide Greco: Maybe, not now.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
