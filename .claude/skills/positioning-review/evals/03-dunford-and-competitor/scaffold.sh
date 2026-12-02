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

cat > 01-foundations/04-narrative/positioning.md <<'EOF'
---
status: emergent
scope: company
description: "The position the company takes, and its lines"
last-reviewed: 2026-09-01
tags: [foundations, narrative]
related: []
---

# Positioning

<!-- ground-default: observed: 2026-09-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/ -->

## Positioning statement

> For finance teams of mid-size companies, Acme is the AI-native finance platform that closes the month without spreadsheets. Unlike consultants and BI dashboards, it is live in one day and needs no implementation project.

## Primary anchor

**Product category: "the AI-native finance platform".** Buyers compare finance tools by category.

## Market-facing lines

| Item | Value |
|---|---|
| Main tagline | Close the month, not the spreadsheet |
| Public phrase | the AI-native finance platform |
| One-sentence description | Acme closes your month-end reporting in a day, without consultants |

## Secondary anchor

**Unique attribute and lite version.**

- Live in one day.
- No consultants needed.
- AI forecasting built in.
EOF
cat > 01-foundations/03-offer/differentiators.md <<'EOF'
---
status: emergent
scope: company
description: "The assets that set the company apart, and its moat"
last-reviewed: 2026-09-01
tags: [foundations, offer]
related: []
---

# Differentiators

<!-- ground-default: observed: 2026-09-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/ -->
**Live in one day, no consultants, AI forecasting.**

## Assets in front

| Asset | Description | Value for the customer |
|---|---|---|
| Live in one day | connectors to the accounting system set up in an afternoon | reporting the same week |
| No consultants | the setup is done by the finance team itself | no implementation budget |
| AI forecasting | a forecast of cash and margin from the ledger | a forecast without an analyst |
EOF

python3 - <<'PY'
import datetime as dt, pathlib
today = dt.date.today()
calls = [
    (12, "prospect", "globex", "discovery", "perceived", "high",
     '"If it is really live in a day, that solves our month-end problem." (Anna Conti, CFO)',
     '"What do you mean by AI-native? Is it a chatbot?" (Anna Conti, CFO)',
     "adjacent-tool", "/", '"Today the controller rebuilds a spreadsheet every month."'),
    (30, "prospect", "globex", "discovery", "perceived", "high",
     '"Live in a day is the reason I took this second call." (Anna Conti, CFO)',
     "/", "do-it-yourself", "/", '"We tried to build it in Excel and gave up."'),
    (20, "prospect", "initech", "demo", "perceived", "high",
     '"Setting it up in a day is what sold me, we already burned two consultants." (Luca Ferri, COO)',
     "/", "consultant-or-fractional", "/", '"Two consultants, six months, nothing live."'),
    (25, "prospect", "umbrella", "demo", "missed", "high",
     '"So it is a BI dashboard, like the one we already have?" (Paul Rossi, Head of Finance)',
     '"AI forecasting, everyone says that now." (Paul Rossi, Head of Finance)',
     "direct-competitor", "Vandelay Analytics", '"Vandelay showed us a forecast in the first demo."'),
    (40, "client", "hooli", "check-in", "perceived", "high",
     '"The one-day setup was true, we were live by the afternoon." (Sara Neri, Controller)',
     '"The AI-native part, I still could not tell you what it is." (Sara Neri, Controller)',
     "/", "/", "/"),
]
for days, kind, org, subcase, verdict, stake, landed, lost, alt, vendor, intel in calls:
    day = (today - dt.timedelta(days=days)).isoformat()
    folder = pathlib.Path("09-sources/call-summaries") / day[:7]
    folder.mkdir(parents=True, exist_ok=True)
    body = f"""---
status: emergent
scope: company
description: "{org.title()} {subcase}, {day}"
last-reviewed: {day}
tags: [call-summary]
related: []
type: {kind}
subcase: {subcase}
date: {day}
participants: [{org.title()} team, Acme sales]
source: notetaker:{org}-{day}
schema-version: 2
account: {org}
pitch-verdict: {verdict}
pitch-stake: {stake}
---

# {org.title()}, {subcase}, {day}

## Pitch response

### 1. Did the value land

verdict: {verdict}
stake: {stake}
evidence: {landed}

### 5. What was not understood

- {lost}

## Market read

alternative: {alt}
vendor: {vendor}
evidence: {intel}
"""
    pathlib.Path(folder / f"{day}-{kind}-{org}.md").write_text(body)
PY

python3 - <<'PY'
import datetime as dt, pathlib
today = dt.date.today()
verified = (today - dt.timedelta(days=80)).isoformat()
month = (today - dt.timedelta(days=25)).isoformat()[:7]
pathlib.Path("02-wiki/01-product-marketing/01-context/04-competitive/vandelay-analytics.md").write_text(f"""---
status: emergent
scope: company
description: "Vandelay Analytics, in its own words"
last-reviewed: {verified}
tags: [marketing]
related: []
---

# Vandelay Analytics

<!-- ground-default: observed: {verified} | status: active | trust: candidate | weight: 0.9 | source: https://vandelay.example/ -->
**Direct: a finance reporting tool sold to the same finance teams, priced per seat.** Last verified: {verified}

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
| Forecasting | "AI forecasts from day one" |
""")
folder = pathlib.Path("06-learning/competition/competition-encountered")
folder.mkdir(parents=True, exist_ok=True)
(folder / f"{month}-competition-encountered.md").write_text(f"""---
status: emergent
scope: company
description: "Competition encountered, {month}"
last-reviewed: {today.isoformat()}
tags: [learning, competitor]
related: []
---

# Competition encountered, {month}

- Vandelay Analytics, named by Umbrella (Head of Finance) on a demo, compared on the forecast. source: 09-sources/call-summaries/
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
