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
