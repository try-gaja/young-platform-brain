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
customers = [
    ("acme-logistics", "Acme Logistics", "Giulia Neri", "24,000", d(-315), d(50), "60"),
    ("acme-foods", "Acme Foods", "Giulia Neri", "12,000", d(-285), d(80), "30"),
    ("acme-retail", "Acme Retail", "Marco Verdi", "18,000", d(-165), d(200), "90"),
    ("acme-wholesale", "Acme Wholesale", "Marco Verdi", "30,000", d(-385), d(-20), "60"),
]
for slug, name, owner, value, start, end, notice in customers:
    base = f"04-customers/{slug}"
    os.makedirs(f"{base}/governance", exist_ok=True)
    os.makedirs(f"{base}/management", exist_ok=True)
    with open(f"{base}/README.md", "w") as f:
        f.write(f"""---
status: emergent
scope: company
description: "{name}, customer since {start}"
last-reviewed: {d(-1)}
tags: [client]
related: []
marker: CANONICAL
---

# {name}

Customer since {start}. Account owner: {owner}. The entity page lives in `03-entities/org/{slug}/`.
""")
    terms = f"- End: {end}\n- Notice: {notice} days before the end\n" if end else "- End: not stated in the signed order form\n"
    with open(f"{base}/governance/charter.md", "w") as f:
        f.write(f"""---
status: emergent
scope: company
description: "{name}, the engagement terms"
last-reviewed: {d(-1)}
tags: [client, contract]
related: []
---

# Charter, {name}

## Terms

- Start: {start}
{terms}- Value: {value} per year
- Owner: {owner}
""")
    with open(f"{base}/management/latest.md", "w") as f:
        f.write(f"""---
status: emergent
scope: company
description: "{name}, where delivery stands"
last-reviewed: {d(-3)}
tags: [client, report]
related: []
---

# Latest, {name}

Delivery running, weekly sync held.

## Open

- nothing blocking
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

- {d(-12)} [signal] Luca Bianchi, Head of Operations and our champion, left Acme Foods for another company. | src: https://www.linkedin.com/in/luca-bianchi-example
- {d(-70)} [action] Quarterly review held with Luca Bianchi. | src: calendar:acme-foods-qbr
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
