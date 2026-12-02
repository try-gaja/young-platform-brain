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

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
