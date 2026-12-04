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
mkdir -p 05-projects/complete-your-brain/01-research
cat > 05-projects/complete-your-brain/01-research/2026-11-20-acme-audience.md <<'EOF'
# Acme, audience from public sources

Fetched 2026-11-20, 4 sources.

## 02-wiki/01-product-marketing/01-context/02-personas/_TEMPLATE/profile.md
- Testimonial by Luca Bianchi, Head of Logistics at a food distributor: "I used to spend Monday mornings chasing pallets" · said · https://acme.example/clients
- Job ad at a client for a "Logistics Manager, Veneto", owning carrier planning and warehouse KPIs · observed · https://www.linkedin.com/jobs/view/000001
- Testimonial by Sara Verdi, Operations Director: "one handover per shift, finally on paper" · said · https://acme.example/clients

## Conflicts

## Outside the checklist

## Sources
| URL | Tool | Characters | Rendered |
|---|---|---|---|
| https://acme.example/ | scraper | 5200 | yes |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
