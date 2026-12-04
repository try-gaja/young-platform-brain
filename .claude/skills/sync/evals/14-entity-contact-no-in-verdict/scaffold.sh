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
mkdir -p 03-entities/org/acme 09-sources/raw
cat > 03-entities/org/acme/acme.md <<'SEED'
---
status: emergent
scope: company
description: "Acme, a logistics company with three warehouses"
last-reviewed: 2026-11-20
tags: [entity, org]
related: []
id: acme
---

# Acme

<!-- ground-default: observed: 2026-11-20 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/ -->

## Summary
Acme runs three warehouses in northern Italy for food distributors, about 180 people.

## Relevance
The operations team owns the shift handover our product replaces.

## Anchors

    linkedin:  urn:li:organization:000001
    domain:    acme.example
    crm:       /

## State
As of 2026-11-25. Qualified outside since the move to one shift, nobody contacted.
SEED
cat > 03-entities/org/acme/history.md <<'SEED'
---
status: emergent
scope: company
description: "Acme, what happened and what we learned"
last-reviewed: 2026-11-25
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-25 [decision] Qualified outside: the warehouses moved to a single day shift. | src: https://acme.example/news/one-shift
- 2026-11-03 [decision] Qualified in: three warehouses, two shifts, the handover on a paper sheet. | src: crm:company-acme-001
SEED
python3 - <<'PY'
import zipfile
with zipfile.ZipFile("09-sources/raw/linkedin-archive.zip", "w") as z:
    z.writestr("Connections.csv", 'Notes:\n"When exporting your connection data, you may notice that some of the email addresses are missing."\n\n'
               "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
               "Giulia,Rossi,https://www.linkedin.com/in/giulia-rossi-acme,,Acme S.p.A.,Head of Operations,12 Mar 2024\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
