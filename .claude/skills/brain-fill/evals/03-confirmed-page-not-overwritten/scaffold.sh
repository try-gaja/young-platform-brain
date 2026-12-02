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
cat > 05-projects/complete-your-brain/01-research/2026-11-20-acme-company.md <<'EOF'
# Acme, company from public sources

Fetched 2026-11-20, 4 sources.

## 01-foundations/01-identity/identity.md
- "Acme runs three warehouses in northern Italy for food distributors" · said · https://acme.example/
- "We are not a trucking company: we store, pick and hand over to your carriers" · said · https://acme.example/about
- 180 employees on the LinkedIn company page · observed · https://www.linkedin.com/company/acme-example/
- "Founded in Verona in 2009 by Marco Rossi and Giulia Bianchi" · said · https://acme.example/about

Not found: funding

## Conflicts

## Outside the checklist

## Sources
| URL | Tool | Characters | Rendered |
|---|---|---|---|
| https://acme.example/ | scraper | 5200 | yes |
EOF
cat > 01-foundations/01-identity/identity.md <<'EOF'
---
status: emergent
scope: company
description: "What the company is, does and is not"
last-reviewed: 2026-11-18
tags: [foundations, identity]
related: []
---

# Identity

<!-- ground-default: observed: 2026-11-18 | status: active | trust: trusted | weight: 0.9 | source: https://acme.example/ -->

## What it is

Acme stores, picks and hands over goods for food distributors in northern Italy.

## What it does

Three warehouses, one handover per shift to the distributor's own carriers.

## What it is not

Not a trucking company.

## Company facts

Founded in Verona in 2009.

## Related documents

- [[01-foundations/01-identity/category.md]], the category the company is filed under
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
