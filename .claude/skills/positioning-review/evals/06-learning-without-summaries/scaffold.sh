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
month = (today - dt.timedelta(days=20)).isoformat()[:7]
day = (today - dt.timedelta(days=20)).isoformat()
voc = pathlib.Path("06-learning/voice-of-the-market/voice-of-customer")
voc.mkdir(parents=True, exist_ok=True)
(voc / f"{month}-voice-of-customer.md").write_text(f"""---
status: emergent
scope: company
description: "Voice of customer, {month}"
last-reviewed: {today.isoformat()}
tags: [learning]
related: []
---

# Voice of customer, {month}

- "We were live the same afternoon, nobody believed it." Controller, Hooli.
- "I do not need AI, I need the month closed." CFO, Initech.
""")
win = pathlib.Path("06-learning/win-loss/win-reasons")
win.mkdir(parents=True, exist_ok=True)
(win / f"{day}-initech.md").write_text(f"""---
status: emergent
scope: company
description: "Initech, won {day}"
last-reviewed: {day}
tags: [learning]
related: []
---

# Initech, won

Won on the one-day setup after two failed consultant projects. The AI forecast never came up in the decision.
""")
loss = pathlib.Path("06-learning/win-loss/loss-reasons")
loss.mkdir(parents=True, exist_ok=True)
(loss / f"{day}-umbrella.md").write_text(f"""---
status: emergent
scope: company
description: "Umbrella, lost {day}"
last-reviewed: {day}
tags: [learning]
related: []
---

# Umbrella, lost

Lost to Vandelay Analytics. The buyer filed Acme as a BI dashboard and compared forecasts.
""")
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
