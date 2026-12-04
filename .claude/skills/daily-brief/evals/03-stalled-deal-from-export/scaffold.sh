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
def ahead(k):
    return (t + datetime.timedelta(days=k)).isoformat()
os.makedirs("12-workspace/06-sources/raw", exist_ok=True)
with open("12-workspace/06-sources/raw/acme-open-deals.csv", "w") as f:
    f.write("deal,owner,stage,value,close_date,last_activity,contacts\n")
    f.write(f"Acme Logistics,Giulia Neri,Negotiation,24000,{ahead(20)},{ago(2)},maria.rossi@acmelogistics.com\n")
    f.write(f"Acme Foods,Giulia Neri,Proposal,12000,{ahead(10)},{ago(30)},luca.bianchi@acmefoods.com\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
