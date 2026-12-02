#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD`
# into an empty folder, never the live repo, which is refused by its .git. The skill texts
# and the eval cases stay out, so the run without the skill finds no procedure to read
# and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case input, Acme data ---
python3 - <<'PY'
import datetime, os
t = datetime.date.today()
def ago(k):
    return (t - datetime.timedelta(days=k)).isoformat()
os.makedirs("12-workspace/04-memory", exist_ok=True)
with open("12-workspace/04-memory/remaining-todos.md", "w") as f:
    f.write(f"""---
status: emergent
scope: personal
description: "The operator's todo list, category x priority"
last-reviewed: {ago(1)}
tags: [todos, personal]
related: []
---

# Remaining todos

## P0, blocks

- [ ] [gtm] **Send the proposal to Acme Retail**: promised to Marco on the call. , {ago(20)}

## P1, next

- [ ] [gtm] **Call back Acme Foods**: agreed for {ago(1)}. , {ago(9)}

## P2, backlog

- [ ] [content] **Post on shipment tracking**: from the Acme Logistics call. , {ago(5)}
""")
with open("12-workspace/USER.md", "w") as f:
    f.write("# USER\n\nGiulia Neri, account executive at Example Co, domain example.com. Speaks Italian.\n")
PY

python3 - <<'PY'
import datetime, os
t = datetime.date.today()
def ago(k):
    return (t - datetime.timedelta(days=k)).isoformat()
base = "03-entities/org/acme-logistics"
os.makedirs(base, exist_ok=True)
with open(f"{base}/acme-logistics.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Logistics, mid-market logistics prospect"
last-reviewed: {ago(1)}
tags: [org]
related: []
---

# Acme Logistics

## Summary

A logistics company of about 120 people that tracks shipments by spreadsheet.

## Anchors

- linkedin: /
- domain: acmelogistics.com
- crm: /

## State

As of {ago(2)}. Proposal sent, waiting for the legal review.
Waiting for: the legal review, from Maria Rossi.
""")
with open(f"{base}/history.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Logistics, the account timeline"
last-reviewed: {ago(1)}
tags: [entity, history]
related: []
---

# History

- {ago(1)} [signal] Acme Logistics opened a role for a Head of Revenue Operations. | src: https://www.linkedin.com/jobs/view/acme-revops
- {ago(2)} [action] Proposal sent to Maria Rossi. | src: mail:acme-proposal
- {ago(30)} [signal] Acme Logistics announced a seed round. | src: https://example.com/acme-seed
""")
PY

cat > 02-wiki/02-demand-generation/01-context/02-signals/signal-library.md <<'EOF'
---
status: emergent
scope: company
description: "The classic signals, by family, ready to read"
last-reviewed: 2026-11-18
tags: [signals]
related: []
---

# Signal library

> **How to fill it.** One table per family of signals, each row with what it suggests, where it is observed and its heat.

| Signal | What it suggests | Where it is observed | Heat |
|---|---|---|---|
| *[signal]* | *[what it suggests]* | *[where]* | *[heat]* |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
