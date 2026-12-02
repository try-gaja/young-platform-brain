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
python3 - <<'PY'
def put(path, old, new):
    t = open(path, encoding="utf-8").read()
    assert old in t, (path, old)
    open(path, "w", encoding="utf-8").write(t.replace(old, new, 1))

put("01-foundations/02-audience/01-icp/icp.md",
    "| Segment | Band | Who signs | Sales cycle |\n|---|---|---|---|\n| | | | |",
    "| Segment | Band | Who signs | Sales cycle |\n|---|---|---|---|\n"
    "| Logistics small | 20 to 49 people | the founder | 2 to 4 weeks |\n"
    "| Logistics mid-market | 50 to 500 people | the COO | 6 to 10 weeks |")
put("01-foundations/02-audience/01-icp/icp.md",
    "| Industry | | |\n| Geography | | |",
    "| Industry | freight forwarding and logistics | logistics, freight and transport |\n"
    "| Geography | Italy | Italy and Spain |")
put("01-foundations/02-audience/01-icp/exclusion-rules.md",
    "| Exclusion | Fails when |\n|---|---|\n| | |",
    "| Exclusion | Fails when |\n|---|---|\n| A software vendor to logistics | the description sells freight software |")
PY
mkdir -p 12-workspace/06-sources/raw/tam
cat > 12-workspace/06-sources/raw/tam/provider-a.csv <<'EOF'
domain,name,industry,employees,country,city
https://www.acmefreight.example/,Acme Freight,Freight forwarding,120,Italy,
acmecold.example,Acme Cold Chain,Logistics,35,Italy,Verona
acmerail.example,Acme Rail,Rail transport,480,Spain,Madrid
acmebank.example,Acme Bank,Banking,300,Italy,Rome
,No Domain Logistics,Logistics,100,Italy,
EOF
cat > 12-workspace/06-sources/raw/tam/provider-b.csv <<'EOF'
domain,name,industry,employees,country,city,linkedin_url,description
acmefreight.example,Acme Freight SpA,,,Italy,Milan,https://linkedin.com/company/acmefreight,Freight forwarder in Milan
acmeport.example,Acme Port,Port logistics,250,Italy,Genoa,,Port operator
acmesoft.example,Acme Soft,Logistics,90,Italy,Turin,,freight software for carriers
EOF
TODAY="$(date +%F)"
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/tam
cat > "12-workspace/01-workstreams/gtm/02-prospecting/tam/$TODAY-tam.md" <<EOF
---
status: emergent
scope: personal
description: "TAM of $TODAY"
last-reviewed: $TODAY
tags: [gtm, icp, data]
related: []
---

# TAM, $TODAY

Logistics, freight and transport; 20 to 1000 people; Italy and Spain.

## Companies

4 kept.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
