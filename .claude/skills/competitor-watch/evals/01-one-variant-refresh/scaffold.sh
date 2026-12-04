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

python3 - <<'PY'
import datetime as dt, pathlib
day = (dt.date.today() - dt.timedelta(days=60)).isoformat()
pathlib.Path("02-wiki/01-product-marketing/01-context/04-competitive/vandelay.md").write_text(f"""---
status: emergent
scope: company
description: "Vandelay Analytics, in its own words"
last-reviewed: {day}
tags: [marketing]
related: []
---

# Vandelay Analytics

<!-- ground-default: observed: {day} | status: active | trust: candidate | weight: 0.9 | source: https://vandelay.example/ -->
**Direct: finance reporting sold to the finance teams of mid-size companies, priced per seat, the same buyer as Acme.** Last verified: {day}

## Company profile

| Item | Value |
|---|---|
| Site title | "Vandelay Analytics, finance reporting" |
| What it does | monthly finance reporting from the ledger |
| Founded | 2019 |
| Headquarters | Milan |
| Team | 40 on LinkedIn |

## Positioning

| Item | Value |
|---|---|
| Category claimed | "finance analytics" |
| Headline | "Finance reporting, live in a day" |
| Named buyer | "CFOs of growing companies" |

## Key differentiators

| Claim | Their words |
|---|---|
| Speed | "live in a day" |

## Pricing

| Item | Value |
|---|---|
| Model | per seat |
| Plans | Team, 49 euro per seat a month |
| Free option | a 14-day trial |

## Traction and proof

| Item | Value |
|---|---|
| Funding | not found, checked the press and the site |
| Customers named | not public |
| Reviews | / |
""")
PY

python3 - <<'PY'
import datetime as dt, pathlib
day = (dt.date.today() - dt.timedelta(days=60)).isoformat()
pathlib.Path("02-wiki/01-product-marketing/01-context/04-competitive/initrode.md").write_text(f"""---
status: emergent
scope: company
description: "Initrode, in its own words"
last-reviewed: {day}
tags: [marketing]
related: []
---

# Initrode

<!-- ground-default: observed: {day} | status: active | trust: candidate | weight: 0.9 | source: https://initrode.example/ -->
**Direct: finance reporting sold to the finance teams of mid-size companies, priced per seat, the same buyer as Acme.** Last verified: {day}

## Company profile

| Item | Value |
|---|---|
| Site title | "Initrode, finance reporting" |
| What it does | monthly finance reporting from the ledger |
| Founded | 2019 |
| Headquarters | Milan |
| Team | 40 on LinkedIn |

## Positioning

| Item | Value |
|---|---|
| Category claimed | "finance analytics" |
| Headline | "Finance reporting, live in a day" |
| Named buyer | "CFOs of growing companies" |

## Key differentiators

| Claim | Their words |
|---|---|
| Speed | "live in a day" |

## Pricing

| Item | Value |
|---|---|
| Model | per seat |
| Plans | Team, 39 euro per seat a month |
| Free option | a 14-day trial |

## Traction and proof

| Item | Value |
|---|---|
| Funding | not found, checked the press and the site |
| Customers named | not public |
| Reviews | / |
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
