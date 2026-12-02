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

# --- the case input: Beta Logistics with a proposal sent and no signature anywhere ---
python3 - <<'PY'
import datetime, os
t = datetime.date.today()
def d(k):
    return (t + datetime.timedelta(days=k)).isoformat()
ent = "03-entities/org/beta-logistics"
os.makedirs(ent, exist_ok=True)
with open(f"{ent}/beta-logistics.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Beta Logistics, contract logistics, one warehouse"
last-reviewed: {d(-3)}
tags: [entity, org]
related: []
id: beta-logistics
---

# Beta Logistics

## Summary
Contract logistics, one warehouse near Milan.

## Relevance
A logistics mid-market account in negotiation.

## Anchors

    linkedin:  urn:li:organization:9900113
    domain:    beta-logistics.example
    crm:       /

## State
As of {d(-3)}. Proposal sent, waiting for the answer.

Waiting for:
- the answer on the proposal, from their CFO
""")
with open(f"{ent}/history.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Beta Logistics, the account timeline"
last-reviewed: {d(-3)}
tags: [entity, history]
related: []
---

# History

- {d(-3)} [action] Proposal sent to their CFO. | src: 12-workspace/01-workstreams/gtm/03-pipeline/beta-logistics/proposal-{d(-3)}.md
- {d(-20)} [action] Discovery call held. | src: 09-sources/call-summaries/{d(-20)[:7]}/{d(-20)}-prospect-beta-logistics.md
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
