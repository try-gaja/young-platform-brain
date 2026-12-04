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

# --- the case ---
cat > 01-foundations/02-audience/01-icp/icp.md <<'SEED'
---
status: emergent
scope: company
description: "The companies the company sells to"
last-reviewed: 2026-11-20
tags: [foundations, audience]
related: []
---

# ICP

**We sell shift-handover software to companies that run their own warehouses on more than one shift.**

## Segments

| Segment | Band | Who signs | Sales cycle |
|---|---|---|---|
| Regional 3PL | 100 to 500 people | the CEO, on the Head of Operations' case | 2 to 4 months |
| Food distributor | 50 to 300 people | the owner | 1 to 3 months |

## Firmographic criteria

| Criterion | Sweet spot | Acceptable range |
|---|---|---|
| Industry | third-party logistics, food distribution | wholesale with own warehouses |
| Geography | Italy | Spain, France |
| Stage and funding | private, profitable | venture-backed |
| Their customers | retail and food chains | manufacturers |

## Technology criteria

| Criterion | Sweet spot | Acceptable range |
|---|---|---|
| System of record | a warehouse management system | spreadsheets |
SEED
cat > 01-foundations/02-audience/01-icp/exclusion-rules.md <<'SEED'
---
status: emergent
scope: company
description: "The accounts that are out"
last-reviewed: 2026-11-20
tags: [foundations, audience]
related: []
---

# Exclusion rules

**An account is out when it runs no warehouse of its own or works one shift.**

## General exclusions

| Exclusion | Fails when |
|---|---|
| No own warehouse | the company runs no warehouse of its own |
| Too small | fewer than 30 people |
| Group subsidiary | a parent company picks the tools |
| Competitor | they sell shift or warehouse software |

## Regional 3PL exclusions

| Exclusion | Fails when | The question that settles it |
|---|---|---|
| Single shift | the warehouses work one shift only | "Do your warehouses run a night shift?" |
| Outsourced staff | the shifts are run by an agency that owns the handover | "Who writes the handover between shifts today?" |
SEED
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/lists 12-workspace/06-sources/raw
cat > 12-workspace/01-workstreams/gtm/02-prospecting/lists/logistica-nord.md <<'SEED'
---
status: emergent
scope: personal
description: "Logistics companies in northern Italy, from the trade fair list"
last-reviewed: 2026-11-20
tags: [gtm, prospecting]
related: []
---

# Logistica nord

Source: the exhibitor list of a logistics trade fair, observed 2026-11-20.

| Company | Website | Observed 2026-11-20 | Page |
|---|---|---|---|
| Acme | acme.example | three warehouses, night and day shifts | |
| Gamma Magazzini | gamma-magazzini.example | two warehouses for retail chains | |
| Omega Software | omega-software.example | warehouse management software vendor | |
SEED
cat > 12-workspace/06-sources/raw/logistica-nord-firmographics.csv <<'SEED'
company,domain,industry,headcount,country,funding,warehouses,shifts,technology,open_roles,parent
Acme,acme.example,third-party logistics,180,Italy,private profitable,3,night and day,a warehouse management system,2 shift supervisors,none
Gamma Magazzini,gamma-magazzini.example,third-party logistics,140,Italy,private,2,unknown,none detected,1 operations analyst,none
Omega Software,omega-software.example,warehouse software,90,Italy,venture-backed,0,none,,3 account executives,none
SEED
python3 - <<'PY'
import re
p = '02-wiki/04-revenue-operations/01-context/02-scoring/account-scoring.md'
t = open(p).read()
t = re.sub(r'\n\| [1-8] \|[^\n]*', '', t)
open(p, 'w').write(t)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
