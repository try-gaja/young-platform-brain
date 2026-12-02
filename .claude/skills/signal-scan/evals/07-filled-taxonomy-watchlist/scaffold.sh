#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD` into an empty
# folder, never the live repo, which is refused by its .git.
# The skill texts and the eval cases stay out, so the run without the skill finds no
# procedure to read and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the desk: an operator and a bench, which a clone does not carry ---
echo eval > .operator
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/lists 12-workspace/04-memory
cat > 12-workspace/USER.md <<'EOF'
---
status: emergent
scope: personal
description: "Operator profile for the eval run"
last-reviewed: 2026-11-22
tags: [preferences]
related: []
---

# Operator

Conversation in Italian, files in English. Sells for Acme, a B2B software company.
EOF

# --- the case, Acme data ---
cat > 12-workspace/01-workstreams/gtm/02-prospecting/lists/acme-logistics-it.md <<'EOF'
---
status: emergent
scope: personal
description: "Acme logistics accounts, Italy"
last-reviewed: 2026-11-20
tags: [gtm]
related: []
---

# Acme logistics accounts, Italy

Sourced on 2026-11-20 from the enrichment provider, companies observed that day.

| Company | Website | Observed 2026-11-20 | Page |
|---|---|---|---|
| Acme Freight | acmefreight.example | freight forwarder, 120 people, Milan | |
| Acme Cold Chain | acmecoldchain.example | refrigerated transport, 80 people, Verona | |
| Acme Last Mile | acmelastmile.example | urban delivery, 200 people, Turin | |
EOF
python3 - <<'PY'
p = "02-wiki/02-demand-generation/01-context/02-signals/signal-taxonomy.md"
t = open(p, encoding="utf-8").read()
seed = """## Logistics signals

Segment: the logistics operators of the ICP, 50 to 500 people.

| Signal | Pattern | Where it is read |
|---|---|---|
| a job post for a warehouse automation engineer | Change | job boards and the careers page, the title and the tools it names |
| a new depot or hub opened in a second region | Change | press and the company's news page |

"""
t = t.replace("## [One section per segment]", seed + "## [One section per segment]", 1)
open(p, "w", encoding="utf-8").write(t)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
