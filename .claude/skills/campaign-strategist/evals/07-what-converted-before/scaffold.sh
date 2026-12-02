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
python3 - <<'PY'
import re
def put(path, old, new):
    t = open(path, encoding="utf-8").read()
    assert old in t, (path, old)
    open(path, "w", encoding="utf-8").write(t.replace(old, new, 1))

put("01-foundations/02-audience/01-icp/icp.md",
    "| Segment | Band | Who signs | Sales cycle |\n|---|---|---|---|\n| | | | |",
    "| Segment | Band | Who signs | Sales cycle |\n|---|---|---|---|\n"
    "| [[01-foundations/02-audience/02-segments/01-logistics-mid-market.md]] | 50 to 500 people | the COO | 6 to 10 weeks |\n"
    "| Retail chains | 20 to 200 stores | the CFO | 3 to 6 months |")

put("02-wiki/01-product-marketing/01-context/01-messaging/messaging-matrix.md",
    "| *the segment* | *the USP it opens on, in a few words* | *the second angle, in a few words* |",
    "| Logistics mid-market | empty kilometres cut on every route | the dispatcher's day back |")

put("02-wiki/02-demand-generation/01-context/01-motion/entry-wedges.md",
    "## Standard wedges, the same for everyone\n",
    "## Standard wedges, the same for everyone\n\n### Route-cost audit\n\n| Item | Value |\n|---|---|\n"
    "| What it is | a free audit of last month's routes, the empty kilometres and their cost |\n"
    "| For whom | the head of operations of a logistics operator, Logistics mid-market |\n"
    "| Why saying no feels stupid | their own export, no access asked, back in two days |\n"
    "| What is handed back | a two-page report: empty kilometres per route, cost per month |\n"
    "| The gap it leaves open | how to cut them every day, which the product answers |\n"
    "| What it costs us | two hours of an analyst |\n")
PY

cat > 01-foundations/02-audience/02-segments/01-logistics-mid-market.md <<'EOF'
---
status: emergent
scope: company
description: "Segment A: logistics operators, 50 to 500 people"
last-reviewed: 2026-11-20
tags: [foundations, audience, icp]
related: []
---

# Segment A: Logistics mid-market (50 to 500 people)

## Segment at a glance

| Item | Value |
|---|---|
| Revenue | 10 to 80 million |
| Employees | 50 to 500 |
| Funding | family-owned or PE-backed |
| Team it serves | operations and dispatch, 5 to 30 people |
| Typical stack | a TMS, spreadsheets for planning |

## Pain points

| Pain | How they say it | What it costs | Deeper truth |
|---|---|---|---|
| empty return trips | "half our trucks come back empty" | 15% of fuel spend | routes are planned the night before by hand |
| dispatch by phone | "my dispatchers live on the phone" | two hours per dispatcher a day | nobody owns the planning tool |

## Buying process

| Item | Value |
|---|---|
| Who signs | the COO, on the head of operations' case |
| Budget | an approval from the COO |
| Sales cycle | 6 to 10 weeks |
| Way in | the head of operations, after a bad month on fuel |
| Owner after the signature | the head of operations |

## Channels

- **Email to the head of operations.** They read email in the morning before dispatch.
- **LinkedIn for the COO.** They post about fleet efficiency.
EOF
python3 - <<'PY'
p = "02-wiki/02-demand-generation/01-context/03-outbound/our-best-emails.md"
t = open(p, encoding="utf-8").read()
seed = """## The empty-trucks question

Logistics mid-market, head of operations, sent 2026-10-02, replied the same day.

**Why it worked:** it asked about their own empty return trips and offered the audit before any call.

```
Subject: {{company}} return trips

{{first_name}}, how many of your trucks came back empty last month?
```

"""
t = t.replace("## [One section per email", seed + "## [One section per email", 1)
open(p, "w", encoding="utf-8").write(t)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
