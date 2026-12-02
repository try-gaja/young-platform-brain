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

mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/lists 09-sources/raw
cat > 12-workspace/01-workstreams/gtm/02-prospecting/lists/acme-targets.md <<'EOF'
---
status: emergent
scope: personal
description: "Acme target accounts, November"
last-reviewed: 2026-11-01
tags: [outbound]
related: []
---

# acme-targets

| Company | Domain | One-liner | In CRM |
|---|---|---|---|
| Globex | globex.example | logistics software for regional carriers | yes |
| Initech | initech.example | payroll platform for mid-size manufacturers | yes |
| Umbrella | umbrella.example | lab software for clinical research teams | yes |
| Hooli | hooli.example | collaboration suite for agencies | yes |
EOF

python3 - <<'PY'
import datetime as dt, pathlib
today = dt.date.today()
d = lambda n: (today + dt.timedelta(days=n)).isoformat()
rows = [
    ("A-101", "Globex", "globex.example", "anna@globex.example", "Email sent", "Outbound", d(-14)),
    ("A-102", "Globex", "globex.example", "anna@globex.example", "Email reply", "Inbound", d(-10)),
    ("A-103", "Globex", "globex.example", "marco@globex.example", "LinkedIn comment", "Inbound", d(-9)),
    ("A-104", "Globex", "globex.example", "marco@globex.example", "LinkedIn comment", "Inbound", d(-8)),
    ("A-105", "Globex", "globex.example", "marco@globex.example", "LinkedIn comment", "Inbound", d(-6)),
    ("A-106", "Globex", "globex.example", "marco@globex.example", "LinkedIn comment", "Inbound", d(-5)),
    ("A-201", "Initech", "initech.example", "lisa@initech.example", "Email sent", "Outbound", d(-20)),
    ("A-202", "Initech", "initech.example", "lisa@initech.example", "Meeting booked", "Inbound", d(5)),
    ("A-301", "Umbrella", "umbrella.example", "paul@umbrella.example", "Email reply", "Inbound", d(-120)),
    ("A-302", "Umbrella", "umbrella.example", "paul@umbrella.example", "Email sent", "Outbound", d(-3)),
]
lines = ["Activity ID,Company,Company domain,Contact,Type,Direction,Date"]
lines += [",".join(r) for r in rows]
pathlib.Path("09-sources/raw/crm-activities-export.csv").write_text("\n".join(lines) + "\n")
pathlib.Path("09-sources/raw/crm-deals-export.csv").write_text(
    "Deal,Company domain,Stage,Status,Created\nInitech payroll rollout,initech.example,Discovery,open," + d(-2) + "\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
