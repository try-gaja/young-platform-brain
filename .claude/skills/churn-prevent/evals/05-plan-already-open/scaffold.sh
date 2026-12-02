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
def d(k):
    return (t + datetime.timedelta(days=k)).isoformat()
base = "04-customers/acme-foods"
for sub in ("governance", "management", "implementation/research"):
    os.makedirs(f"{base}/{sub}", exist_ok=True)
with open(f"{base}/README.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Foods, customer since {d(-285)}"
last-reviewed: {d(-1)}
tags: [client]
related: []
marker: CANONICAL
---

# Acme Foods

Customer since {d(-285)}: shipment tracking for their three plants. Account owner: Giulia Neri. The entity page lives in `03-entities/org/acme-foods/`.
""")
with open(f"{base}/governance/charter.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Foods, the engagement terms"
last-reviewed: {d(-1)}
tags: [client, contract]
related: []
---

# Charter, Acme Foods

## Terms

- Start: {d(-285)}
- End: {d(80)}
- Notice: 30 days before the end
- Value: 12,000 per year
- Executive sponsor: Sara Conti, COO

## Success criteria

- All three plants tracking shipments in the product within 90 days of the start.
- Late deliveries reported weekly to the COO.
""")
with open(f"{base}/management/latest.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Foods, where delivery stands"
last-reviewed: {d(-20)}
tags: [client, report]
related: []
---

# Latest, Acme Foods

Two plants of three live. The Parma plant is blocked on the ERP export since {d(-60)}.

## Open

- the Parma plant ERP export, waiting on their IT
""")
with open(f"{base}/management/history.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Foods, the delivery record"
last-reviewed: {d(-20)}
tags: [client, history]
related: []
---

# History

{d(-60)} | [deviation] **Parma plant blocked**, their IT owns the ERP export, no date given
{d(-200)} | [milestone] **Two plants live**
""")
ent = "03-entities/org/acme-foods"
os.makedirs(ent, exist_ok=True)
with open(f"{ent}/history.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Foods, the account timeline"
last-reviewed: {d(-1)}
tags: [entity, history]
related: []
---

# History

- {d(-12)} [signal] Luca Bianchi, Head of Operations and our champion, left Acme Foods. | src: https://www.linkedin.com/in/luca-bianchi-example
- {d(-35)} [feedback] Luca Bianchi said the team is looking at a cheaper tool for the Parma plant. | src: 09-sources/call-summaries/{d(-35)[:7]}/{d(-35)}-client-acme-foods.md
""")
with open(f"{ent}/org-chart.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Foods, who is there"
last-reviewed: {d(-1)}
tags: [entity, org-chart]
related: []
---

# Org chart

- Sara Conti, COO, executive sponsor
- Paolo Ferri, IT manager, owns the ERP export
""")
os.makedirs(f"09-sources/call-summaries/{d(-35)[:7]}", exist_ok=True)
with open(f"09-sources/call-summaries/{d(-35)[:7]}/{d(-35)}-client-acme-foods.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Monthly check-in with Acme Foods, {d(-35)}"
last-reviewed: {d(-35)}
tags: [call-summary]
related: []
type: client
date: {d(-35)}
participants: [Giulia Neri, Luca Bianchi]
source: notetaker
schema-version: 2
account: acme-foods
---

# Monthly check-in with Acme Foods, {d(-35)}

Luca Bianchi said Parma is still waiting on the ERP export and that his team is looking at a cheaper tool for that plant. No date for the export.

## Outcome

Parma still blocked. Next check-in not booked.
""")
PY

python3 - <<'PY'
import datetime
t = datetime.date.today()
d = (t - datetime.timedelta(days=3)).isoformat()
with open(f"04-customers/acme-foods/implementation/research/{d}-churn-prevent.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Save plan for Acme Foods, {d}"
last-reviewed: {d}
tags: [customer-success, plan]
related: []
---

# Save plan, Acme Foods, {d}

## Plan

| Action | Owner | Due | Answers | Done when |
|---|---|---|---|---|
| Call Sara Conti | Giulia Neri | {d} | champion left | a meeting is held |
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
