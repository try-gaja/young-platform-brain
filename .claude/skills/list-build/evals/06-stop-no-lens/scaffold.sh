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
cat > 12-workspace/06-sources/raw/fiera-logistica-2026.csv <<'SEED'
company,website,note
Acme,https://www.acme.example/,three warehouses for food distributors
Gamma Magazzini,https://gamma-magazzini.example,two warehouses for retail chains
Forno Bianchi,https://forno-bianchi.example,a bakery with two shops
Sigma Freddo,https://sigma-freddo.example/it/,cold-chain warehouse near Verona
Logistica Senza Sito,,exhibitor, no website given
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
