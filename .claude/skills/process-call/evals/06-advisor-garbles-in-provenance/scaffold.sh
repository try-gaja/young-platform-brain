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
cat > 12-workspace/06-sources/raw/advisor-review.txt <<EOF
Notetaker transcript, id notetaker:01ADV, date $D, 30 minutes, the recording starts after the call began
Participants: Laura Conti (us, co-founder), Roberto Gallo (advisor)

Roberto Gallo: ...and that is why the deck does not work for me. Your slide on Sales Force and Hab Spot compares you to tools nobody in logistics uses.
Laura Conti: Which ones would you name?
Roberto Gallo: The real alternative is Excel and the freight management system, Transporeon or Alpega, transcribed here as Trans Poreon and All Pega.
Roberto Gallo: Second, your pricing page reads like you sell seats. Logistics buys by depot.
Laura Conti: So per depot pricing?
Roberto Gallo: Test it on two prospects before you change anything. Read the book by April Dunford, Obviously Awesome, chapter on alternatives.
Laura Conti: Next review in a month?
Roberto Gallo: Yes, send me the new deck before.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
