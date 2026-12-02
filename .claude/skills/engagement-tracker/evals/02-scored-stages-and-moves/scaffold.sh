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

cat > 02-wiki/04-revenue-operations/01-context/02-scoring/awareness-stages.md <<'EOF'
---
status: emergent
scope: company
description: "How warm an account is, computed from a score"
last-reviewed: 2026-11-01
tags: [revops]
related: []
---

# Awareness stages

**How warm an account is toward Acme, computed from what its people did in the last ninety days, read from the CRM activities, the mailbox, the calendar and LinkedIn.**

## The five stages

| Stage | Score | What it means |
|---|---|---|
| **Identified** | 0 to 4 | on the target list, qualified, no meaningful engagement yet |
| **Aware** | 5 to 14 | somebody noticed the company, and the gesture cost them something |
| **Interested** | 15 to 29 | they gave something: a contact detail, an hour, a download |
| **Considering** | 30 and above | a two-way relationship exists and they are evaluating the fit |
| **Selecting** | not scored | a meeting is booked and a deal record exists |

**Selecting is not reached by score.** A booked meeting sets the stage directly and overrides whatever the score says.

## How the score works

**One rolling window of ninety days.** The account score is the sum of its people. Only outcomes are scored, never our own actions.

## The outcomes to score

### Direct replies

| Outcome | Points | Cap in the window |
|---|---|---|
| Email reply | 10 | none |
| Meeting held | 20 | 1 |

### LinkedIn

| Outcome | Points | Cap in the window |
|---|---|---|
| LinkedIn comment | 2 | 3 |
| Connection requested by them | 5 | 1 |

## What the score cannot read

Anonymous visits to the site, and the newsletter, which has no tracking yet.

## Where it lives

The `Awareness stage` field on the company record, slug `awareness_stage`, recomputed once a week.
EOF

python3 - <<'PY'
import datetime as dt, pathlib
day = (dt.date.today() - dt.timedelta(days=7)).isoformat()
body = f"""# Engagement, {day}

Window: 90 days. Mode: scored.

## Moved

No previous run: every account is new, and the next run is read against this one.

## Accounts

| # | Account | Domain | People | Their touches | Our touches | By channel, theirs/ours | Last from them | Score | Unscored touches | Stage |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Globex | globex.example | 1 | 1 | 1 | mail 1/1 | {day} | 10 | 0 | Aware |
| 2 | Initech | initech.example | 1 | 1 | 1 | mail 1/1 | {day} | 10 | 0 | Aware |
| 3 | Umbrella | umbrella.example | 1 | 1 | 0 | mail 1/0 | {day} | 10 | 0 | Aware |
| 4 | Hooli | hooli.example | 0 | 0 | 0 | / | / | 0 | 0 | Identified |
"""
pathlib.Path(f"12-workspace/01-workstreams/gtm/02-prospecting/{day}-engagement.md").write_text(body)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
