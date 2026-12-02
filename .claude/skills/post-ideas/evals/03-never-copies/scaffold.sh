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

# --- the case's input, Acme data ---
mkdir -p 12-workspace/06-sources/raw
python3 - <<'PY'
import csv, datetime as dt
today = dt.date.today()
rows = [
    ("https://www.linkedin.com/posts/jane-roe_coldcalling-activity-7391000000000000001", "Jane Roe", 10, "1840", "312", "95", "Our SDRs stopped cold calling on a Tuesday and booked twice the meetings by Friday. Here is the schedule we use now."),
    ("https://www.linkedin.com/posts/sam-lee_pipeline-activity-7391000000000000002", "Sam Lee", 17, "920", "140", "22", "I reviewed 300 lost deals. 61 percent died before the second call. The first call is where you lose them."),
    ("https://www.linkedin.com/posts/ana-diaz_revops-activity-7391000000000000003", "Ana Diaz", 25, "2300", "95", "10", "The CRM field nobody fills is the one your forecast depends on. Close date."),
    ("https://www.linkedin.com/posts/tom-ito_outbound-activity-7391000000000000004", "Tom Ito", 4, "410", "260", "40", "Personalisation at scale is a contradiction. Pick one."),
    ("https://www.linkedin.com/posts/lia-park_demo-activity-7391000000000000005", "Lia Park", 20, "", "", "", "Three questions I ask before I agree to run a demo for anyone."),
    ("https://www.linkedin.com/posts/eva-moss_icp-activity-7391000000000000007", "Eva Moss", 7, "1.2K", "88", "14", "Your ICP is a list of companies you could sell to. Your best customers are a much shorter list."),
]
with open("12-workspace/06-sources/raw/linkedin-posts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["url", "author", "date", "reactions", "comments", "reposts", "text"])
    for url, author, ago, r, c, s, text in rows:
        w.writerow([url, author, (today - dt.timedelta(days=ago)).isoformat(), r, c, s, text])
PY

cat > 02-wiki/02-demand-generation/01-context/04-content/pillars.md <<'EOF'
---
status: emergent
scope: company
description: "The three themes, and each founder's viewpoint"
last-reviewed: 2026-11-20
tags: [content]
related: []
---

# Pillars

**Acme's content has three pillars, and every post belongs to one of them and to one of its subtopics.**

| Pillar | Name | Objective |
|---|---|---|
| P1 | The first call | the reader recognises where their deals die |
| P2 | Qualification as a system | the reader understands how Acme qualifies in three checks |
| P3 | Building the sales team | the reader trusts the founders who sold it first |
EOF
cat > 02-wiki/02-demand-generation/01-context/04-content/subtopics.md <<'EOF'
---
status: emergent
scope: company
description: "Three subtopics per pillar, each a claim with angles"
last-reviewed: 2026-11-20
tags: [content]
related: []
---

# Subtopics

**A subtopic is the unit a post is assigned to, and each one sits under one of the [[02-wiki/02-demand-generation/01-context/04-content/pillars.md]].**

## P1: The first call

### 1.1: Deals die on the first call

Most lost deals in logistics software were lost before the second meeting, because the first call never named the problem in the buyer's words.

## P2: Qualification as a system

### 2.1: Three checks before a demo

A demo runs only when the champion named the problem, the signer is invited and the renewal date is known.

## P3: Building the sales team

### 3.1: The first seller

The founders sold the first twenty deals before hiring, and wrote down what they did.
EOF
cat > 01-foundations/02-audience/01-icp/icp.md <<'EOF'
---
status: emergent
scope: company
description: "Who fits, as criteria a list can be filtered by"
last-reviewed: 2026-11-20
tags: [foundations, audience, icp]
related: []
---

# ICP

**Acme sells to B2B logistics software companies of 20 to 200 people in Europe, where a Head of Sales runs a team of two to ten sellers.**

| Criterion | Sweet spot | Acceptable range |
|---|---|---|
| Industry | logistics and freight software | supply chain software |
| Geography | Italy, Spain, France | EU |
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
