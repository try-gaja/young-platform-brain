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
mkdir -p 01-foundations/02-audience/01-icp/archive/legacy
cat > 01-foundations/02-audience/01-icp/archive/legacy/README.md <<'EOF'
---
status: superseded
scope: company
description: "The ICP of the earlier era, imported"
last-reviewed: 2026-01-10
tags: [foundations]
related: []
marker: ARCHIVED
---

# legacy
Imported from the earlier era. Superseded.
EOF
cat > 01-foundations/02-audience/01-icp/archive/legacy/icp-retail.md <<'EOF'
---
status: superseded
scope: company
description: "The old ICP: retail chains"
last-reviewed: 2026-01-10
tags: [foundations]
related: []
---

# ICP, the earlier era
We sell to retail chains with more than 50 stores.
EOF
python3 - <<'PY'
p = '01-foundations/02-audience/01-icp/icp.md'
t = open(p).read()
i = t.index('# ICP')
t = t[:i] + '# ICP\n\n<!-- ground-default: observed: 2026-11-18 | status: active | trust: trusted | weight: 0.9 | source: https://acme-ourco.example/customers -->\n\n**We sell to logistics companies running two to ten warehouses in Italy, 100 to 1,000 people.**\n'
open(p, 'w').write(t)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
