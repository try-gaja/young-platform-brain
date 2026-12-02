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

mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/lists 09-sources/raw
cat > 12-workspace/01-workstreams/gtm/02-prospecting/lists/acme-targets.md <<'EOF'
---
status: emergent
scope: personal
description: "Acme target accounts, November"
last-reviewed: 2026-11-01
tags: [outbound]
related: []
---

# acme-targets

| Company | Domain | One-liner | In CRM |
|---|---|---|---|
| Globex | globex.example | logistics software for regional carriers | yes |
| Initech | initech.example | payroll platform for mid-size manufacturers | yes |
| Umbrella | umbrella.example | lab software for clinical research teams | yes |
| Hooli | hooli.example | collaboration suite for agencies | yes |
EOF

python3 - <<'PY'
import datetime as dt, pathlib
day = dt.date.today().isoformat()
pathlib.Path(f"12-workspace/01-workstreams/gtm/02-prospecting/{day}-engagement.md").write_text(
    f"# Engagement, {day}\n\nWindow: 90 days. Mode: ranked.\n\n## Accounts\n\n| # | Account | Domain | Their touches |\n|---|---|---|---|\n| 1 | Globex | globex.example | 5 |\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
