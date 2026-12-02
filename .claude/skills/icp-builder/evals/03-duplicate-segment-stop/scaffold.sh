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

mkdir -p 09-sources/raw
python3 - <<'PY'
import datetime as dt, pathlib
today = dt.date.today()
d = lambda n: (today - dt.timedelta(days=n)).isoformat()
rows = [
    ("D-01", "Trasporti Rossi rollout", "Trasporti Rossi", "trasporti-rossi.example", "Closed won", "Logistics", "51-200", "Italy", "", "18000", d(200), d(160), "CFO", "Outbound"),
    ("D-02", "Corriere Bianchi rollout", "Corriere Bianchi", "corriere-bianchi.example", "Closed won", "Logistics", "51-200", "Italy", "Series A", "22000", d(180), d(130), "CFO", "Referral"),
    ("D-03", "Spedizioni Verdi rollout", "Spedizioni Verdi", "spedizioni-verdi.example", "Closed won", "Logistics", "51-200", "Italy", "", "15000", d(150), d(110), "CFO", "Outbound"),
    ("D-04", "Autotrasporti Neri rollout", "Autotrasporti Neri", "autotrasporti-neri.example", "Closed won", "Logistics", "51-200", "Italy", "", "20000", d(120), d(75), "CFO", "Event"),
    ("D-05", "Cargo Gialli rollout", "Cargo Gialli", "cargo-gialli.example", "Closed won", "Logistics", "51-200", "Italy", "", "16000", d(100), d(60), "COO", "Outbound"),
    ("D-06", "Merci Blu rollout", "Merci Blu", "merci-blu.example", "Closed won", "Logistics", "51-200", "Italy", "Seed", "19000", d(90), d(40), "CFO", "Referral"),
    ("D-07", "Logi Nord pilot", "Logi Nord", "logi-nord.example", "Closed lost", "Logistics", "51-200", "Italy", "", "17000", d(140), d(70), "CFO", "Outbound"),
    ("D-08", "Porto Sud pilot", "Porto Sud", "porto-sud.example", "Closed lost", "Logistics", "51-200", "Italy", "", "14000", d(110), d(30), "COO", "Outbound"),
    ("D-09", "Kanzlei Cloud", "Kanzlei Cloud", "kanzlei-cloud.example", "Closed won", "SaaS", "11-50", "Germany", "Seed", "9000", d(160), d(140), "CEO", "Inbound"),
    ("D-10", "Rechnung Hub", "Rechnung Hub", "rechnung-hub.example", "Closed won", "SaaS", "11-50", "Germany", "Seed", "8000", d(130), d(110), "CEO", "Inbound"),
    ("D-11", "Termin App", "Termin App", "termin-app.example", "Closed won", "SaaS", "11-50", "Germany", "Series A", "11000", d(90), d(65), "CEO", "Inbound"),
    ("D-12", "Lager Soft", "Lager Soft", "lager-soft.example", "Closed lost", "SaaS", "11-50", "Germany", "Seed", "7000", d(80), d(50), "CEO", "Inbound"),
    ("D-13", "Officine Grigie", "Officine Grigie", "officine-grigie.example", "Closed won", "Manufacturing", "201-500", "Italy", "", "35000", d(260), d(170), "COO", "Outbound"),
    ("D-14", "Stampi Viola", "Stampi Viola", "stampi-viola.example", "Closed won", "Manufacturing", "201-500", "Italy", "", "31000", d(240), d(150), "COO", "Event"),
]
lines = ["Deal ID,Deal,Company,Domain,Stage,Industry,Employees,Country,Funding,Amount EUR,Created,Closed,Signed by,Source"]
lines += [",".join(r) for r in rows]
pathlib.Path("09-sources/raw/crm-deals-export.csv").write_text("\n".join(lines) + "\n")
PY

mkdir -p 01-foundations/02-audience/02-segments
cat > 01-foundations/02-audience/02-segments/01-logistics-scale-ups.md <<'EOF'
---
status: emergent
scope: company
description: "Logistics scale-ups: carriers outgrowing their spreadsheets"
last-reviewed: 2026-06-01
tags: [foundations, audience, icp]
related: []
---

# Segment A: Logistics scale-ups (51 to 200 employees)

<!-- ground-default: observed: 2026-06-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/customers -->
**Regional carriers in Italy with 51 to 200 employees, whose route costs live in a spreadsheet nobody trusts.**

## Segment at a glance

| Item | Value |
|---|---|
| Revenue | 10 to 50 million euro |
| Employees | 51 to 200 |
| Funding | bootstrapped or seed |
| Team it serves | operations |
| Typical stack | a TMS and spreadsheets |

## Buying process

| Item | Value |
|---|---|
| Who signs | the COO, on the operations case |
| Budget | an approval from the owner |
| Sales cycle | 60 to 90 days |
| Way in | the head of operations |
| Owner after the signature | the operations team |
EOF
python3 - <<'PY'
import pathlib
p = pathlib.Path("01-foundations/02-audience/01-icp/icp.md")
s = p.read_text()
s = s.replace("| Segment | Band | Who signs | Sales cycle |\n|---|---|---|---|\n| | | | |",
              "| Segment | Band | Who signs | Sales cycle |\n|---|---|---|---|\n| [[01-foundations/02-audience/02-segments/01-logistics-scale-ups.md\\|Logistics scale-ups]] | 51 to 200 employees, Italy | the COO | 60 to 90 days |")
p.write_text(s)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
