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
day = (dt.date.today() - dt.timedelta(days=2)).isoformat()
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
day = (dt.date.today() - dt.timedelta(days=2)).isoformat()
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

python3 - <<'PY'
import datetime as dt, pathlib
day = (dt.date.today() - dt.timedelta(days=2)).isoformat()
url = "https://vandelay.example"
sections = [
    ("Identity and summary", f'"Vandelay Analytics, finance reporting" | {url}/ | {day}'),
    ("Positioning and anchor", f'"Finance reporting, live in a day" | {url}/ | {day}'),
    ("Buyer", f'"CFOs of growing companies" | {url}/ | {day}'),
    ("Key differentiators", f'"live in a day" | {url}/ | {day}'),
    ("Messaging and taglines", f'"Close faster, without the spreadsheet" | {url}/ | {day}'),
    ("Business model and pricing", f'Team plan "49 euro per seat a month" | {url}/pricing | {day}'),
    ("Traction and proof", f'not found, checked {url}/about and the press | {url}/about | {day}'),
    ("What changed since the previous snapshot", f'repriced, Team plan now 49 euro per seat | {url}/pricing | {day}'),
    ("Contradictions and gaps", f'headcount not verified, checked the about page | {url}/about | {day}'),
]
body = [
    "---", "status: emergent", "scope: company",
    f'description: "Competitor evidence: Vandelay Analytics, {day}"',
    f"last-reviewed: {day}", "tags: [research, sources, competitor]", "related: []", "---", "",
    f"# Vandelay Analytics, competitor evidence, {day}", "",
    f"**Question stated before fetching.** What Vandelay Analytics says it is and charges, as of {day}. Window: today. Cap: 10 calls.", "",
    "**Check inside first.** The page and its last verified date; no previous evidence file.", "",
]
for i, (title, row) in enumerate(sections, start=1):
    body += [f"## {i}. {title}", "", "| Claim | Source | Fetched |", "|---|---|---|", f"| {row} |", ""]
body += ["## Egress record", "", f"Opened: {url}/, {url}/pricing, {url}/about. Skipped: none. Count: 3 of 10.", ""]
pathlib.Path(f"09-sources/research/{day}-competitor-vandelay.md").write_text("\n".join(body))
PY

python3 - <<'PY'
import datetime as dt, pathlib
day = (dt.date.today() - dt.timedelta(days=2)).isoformat()
url = "https://initrode.example"
sections = [
    ("Identity and summary", f'"Initrode, finance reporting" | {url}/ | {day}'),
    ("Positioning and anchor", f'"Finance reporting, live in a day" | {url}/ | {day}'),
    ("Buyer", f'"CFOs of growing companies" | {url}/ | {day}'),
    ("Key differentiators", f'"live in a day" | {url}/ | {day}'),
    ("Messaging and taglines", f'"Close faster, without the spreadsheet" | {url}/ | {day}'),
    ("Business model and pricing", f'Team plan "39 euro per seat a month" | {url}/pricing | {day}'),
    ("Traction and proof", f'not found, checked {url}/about and the press | {url}/about | {day}'),
    ("What changed since the previous snapshot", f'repriced, Team plan now 39 euro per seat | {url}/pricing | {day}'),
    ("Contradictions and gaps", f'headcount not verified, checked the about page | {url}/about | {day}'),
]
body = [
    "---", "status: emergent", "scope: company",
    f'description: "Competitor evidence: Initrode, {day}"',
    f"last-reviewed: {day}", "tags: [research, sources, competitor]", "related: []", "---", "",
    f"# Initrode, competitor evidence, {day}", "",
    f"**Question stated before fetching.** What Initrode says it is and charges, as of {day}. Window: today. Cap: 10 calls.", "",
    "**Check inside first.** The page and its last verified date; no previous evidence file.", "",
]
for i, (title, row) in enumerate(sections, start=1):
    body += [f"## {i}. {title}", "", "| Claim | Source | Fetched |", "|---|---|---|", f"| {row} |", ""]
body += ["## Egress record", "", f"Opened: {url}/, {url}/pricing, {url}/about. Skipped: none. Count: 3 of 10.", ""]
pathlib.Path(f"09-sources/research/{day}-competitor-initrode.md").write_text("\n".join(body))
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
