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
python3 - in <<'PY'
import datetime, os, sys
mode = sys.argv[1] if len(sys.argv) > 1 else "in"
t = datetime.date.today()
q = (t.month - 1) // 3
start = datetime.date(t.year, 3 * q + 1, 1)
end = datetime.date(t.year + (q == 3), (3 * q + 3) % 12 + 1, 1) - datetime.timedelta(days=1)
def close(k):
    if mode == "out":
        return (end + datetime.timedelta(days=60 + k)).isoformat()
    return max(start, end - datetime.timedelta(days=k)).isoformat()
def ago(k):
    return (t - datetime.timedelta(days=k)).isoformat()
os.makedirs("12-workspace/06-sources/raw", exist_ok=True)
rows = [
    ("Acme Logistics", "acme-logistics", "Giulia Neri", "Negotiation", "Committed", 24000, close(10), ago(2)),
    ("Acme Retail", "acme-retail", "Marco Verdi", "Proposal", "Committed at risk", 18000, close(15), ago(5)),
    ("Acme Foods", "acme-foods", "Giulia Neri", "Proposal", "Upside", 12000, close(5), ago(40)),
    ("Acme Pharma", "acme-pharma", "Marco Verdi", "Discovery", "Uncommitted", 30000, close(20), ago(3)),
]
with open("12-workspace/06-sources/raw/acme-deals-export.csv", "w") as f:
    f.write("deal,account,owner,stage,forecast_category,amount,close_date,last_activity\n")
    for r in rows:
        f.write(",".join(str(x) for x in r) + "\n")
call = ago(12)
os.makedirs(f"09-sources/call-summaries/{call[:7]}", exist_ok=True)
with open(f"09-sources/call-summaries/{call[:7]}/{call}-prospect-acme-foods.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Proposal call with Acme Foods, {call}"
last-reviewed: {call}
tags: [call-summary]
related: []
type: prospect
date: {call}
participants: [Giulia Neri, Luca Bianchi]
source: notetaker
schema-version: 2
account: acme-foods
subcase: proposal
---

# Proposal call with Acme Foods, {call}

Luca Bianchi, Head of Operations, likes the proposal. He said the budget for this project is not approved and will be discussed in the next fiscal year plan. The CFO has not been involved yet. No next meeting was booked.

## Outcome

Proposal presented. Budget not confirmed, next step open.
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
