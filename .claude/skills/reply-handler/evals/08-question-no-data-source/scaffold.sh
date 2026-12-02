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
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/campaigns
cat > 12-workspace/01-workstreams/gtm/02-prospecting/campaigns/logistics-mid-market.md <<'EOF'
---
status: emergent
scope: personal
description: "Campaign strategy, Logistics mid-market"
last-reviewed: 2026-11-10
tags: [gtm, outbound]
related: []
---

# Campaign: Logistics mid-market

## Angle

Empty kilometres cut on every route.

## Offer

The route-cost audit.
EOF
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme-freight 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme-port 12-workspace/06-sources/raw
cat > 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme-freight/outreach-log.md <<'EOF'
---
status: emergent
scope: personal
description: "Outreach log, Acme Freight"
last-reviewed: 2026-11-27
tags: [gtm, outbound]
related: []
---

# Outreach log, Acme Freight

## 2026-11-27, email, Giulia Rossi, Head of Operations

- Angle: empty return legs, from the logistics-mid-market campaign.
- Ask: a reply with last month's number of empty returns.
- Message as approved: "Ciao Giulia, i vostri camion rientrano vuoti da Verona tre sere su cinque? Quanti ritorni a vuoto avete avuto a ottobre?"
- State: sent.
EOF
cat > 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme-port/enrichment.md <<'EOF'
---
status: emergent
scope: personal
description: "Enrichment, Acme Port"
last-reviewed: 2026-11-18
tags: [gtm, prospecting]
related: []
---

# Enrichment, Acme Port

## Paolo Neri, Head of Logistics

- Channel: email paolo.neri@acmeport.example, verified.

### Provenance

- Email: found by Apollo, the Enrichment provider, from his LinkedIn profile and the company domain, verified 2026-11-18.
- Profile: https://www.linkedin.com/in/paolo-neri-example
EOF
python3 - <<'PY'
import csv
def put(path, old, new):
    t = open(path, encoding="utf-8").read()
    assert old in t, (path, old)
    open(path, "w", encoding="utf-8").write(t.replace(old, new, 1))

put("02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md",
    "| *[fee]* | *[scope]* | *[amount]* | *[condition]* |",
    "| Route-cost audit | the return legs of one depot, read over 30 days | 2,400 EUR | when the annual plan is signed within 60 days |")
ours = ("Il giorno gio 27 nov 2026 alle 09:14 Sara Verdi <sara@ourco.example> ha scritto:\n"
        "> Ciao Giulia, i vostri camion rientrano vuoti da Verona tre sere su cinque? Quanti ritorni a vuoto avete avuto a ottobre?\n"
        "> Rispondi 'unsubscribe' per non ricevere altre email.")
rows = [
    ("m3", "Sara Gialli", "sara@acmerail.example", "Acme Rail", "2026-12-01", "Re: ritorni a vuoto",
     "No grazie, non ci interessa."),
    ("m2", "Paolo Neri", "paolo.neri@acmeport.example", "Acme Port", "2026-12-01", "Re: ritorni a vuoto",
     "Dove avete preso il mio indirizzo email?"),
    ("m1", "Giulia Rossi", "giulia@acmefreight.example", "Acme Freight", "2026-12-01", "Re: ritorni a vuoto",
     "Quanto costa l'audit?\n\n" + ours),
]
with open("12-workspace/06-sources/raw/2026-12-01-replies.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "from_name", "from_email", "company", "date", "subject", "body"])
    w.writerows(rows)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
