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
mkdir -p 03-entities/org/acme
cat > 03-entities/org/acme/acme.md <<'SEED'
---
status: emergent
scope: company
description: "Acme, a logistics company with three warehouses"
last-reviewed: 2026-11-20
tags: [entity, org]
related: []
id: acme
---

# Acme

<!-- ground-default: observed: 2026-11-20 | status: active | trust: candidate | weight: 0.75 | source: https://acme.example/ -->

## Summary
Acme runs three warehouses in northern Italy for food distributors, about 180 people, on a night and a day shift.

## Relevance
The operations team owns the shift handover our product replaces.

## Anchors

    linkedin:  urn:li:organization:000001
    domain:    acme.example
    crm:       crm:company-acme-001

## State
As of 2026-11-20. Qualified in, nobody contacted yet.
SEED
cat > 03-entities/org/acme/history.md <<'SEED'
---
status: emergent
scope: company
description: "Acme, what happened and what we learned"
last-reviewed: 2026-11-20
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-18 [signal] Two shift supervisor roles posted, both naming "keep the handover sheet updated" as a duty. | src: https://acme.example/careers
- 2026-11-12 [signal] A fourth warehouse announced in Piacenza, opening in March 2027. | src: https://news.example/acme-piacenza
- 2026-11-05 [outcome] Giulia Rossi downloaded the shift handover guide from our site. | src: crm:activity-0042
- 2026-11-03 [decision] Qualified in: three warehouses, two shifts, the handover on a paper sheet. | src: crm:company-acme-001
SEED
cat > 03-entities/org/acme/org-chart.md <<'SEED'
---
status: emergent
scope: company
description: "Acme, the current roster"
last-reviewed: 2026-11-20
tags: [entity, org-chart]
related: []
---

# Acme, org chart

- Marco Neri (CEO), signs every contract above 20 thousand euro.
- Giulia Rossi (Head of Operations), owns the three warehouses and the shift plan.
- Luca Bianchi (Operations Analyst), builds the weekly operations report.
SEED
mkdir -p 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme
cat > 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme/pov.md <<'SEED'
---
status: emergent
scope: personal
description: "Acme, the account POV"
last-reviewed: 2026-11-20
tags: [gtm, prospecting]
related: []
---

# Acme, POV

## Signals
- 2026-11-18 Two shift supervisor roles posted, the handover sheet named as a duty. Change. Careers page.
- 2026-11-12 A fourth warehouse announced for March 2027. Trajectory. News.
- 2026-11-05 Giulia Rossi downloaded the shift handover guide. Behavior. CRM.

## Diagnosis
[HYPOTHESIS] The handover between the night and the day shift runs on a paper sheet one analyst reconciles each morning, and a fourth warehouse doubles the reconciling before the new supervisors arrive.

## Committee
- Giulia Rossi, Head of Operations: Champion.
- Marco Neri, CEO: Decision maker.
- Luca Bianchi, Operations Analyst: End user.

## Move
Custom diagnostic asset: the handover audit of one warehouse.
SEED
mkdir -p 12-workspace/06-sources/raw
cat > 12-workspace/06-sources/raw/giulia-rossi-linkedin.md <<'SEED'
# Giulia Rossi, LinkedIn, read 2026-11-20

Profile: https://www.linkedin.com/in/giulia-rossi-example/
Headline: Head of Operations at Acme | making every delivery leave on time
About: I run three warehouses and the people who keep them moving, day and night.
Experience:
- Head of Operations, Acme, since March 2025
- Site Manager, Nord Logistica (a 3PL), 2019 to 2025, one site of 60 people

Posts:
- 2026-11-10: "The first hour of every morning goes on working out what the night shift left open. Paper sheets do not scale to four warehouses." (https://www.linkedin.com/posts/giulia-rossi-example-001)
- 2026-10-02: "Hiring two shift supervisors for Piacenza. If you have run a night shift, write to me." (https://www.linkedin.com/posts/giulia-rossi-example-002)

Comments:
- 2026-11-14, under a post on warehouse KPIs: "On-time departures is the only number my CEO asks about."
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
