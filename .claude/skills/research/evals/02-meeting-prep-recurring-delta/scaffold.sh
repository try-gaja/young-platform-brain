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
mkdir -p 09-sources/call-summaries/2026-11 12-workspace/01-workstreams/gtm/03-pipeline/acme
cat > 09-sources/call-summaries/2026-11/2026-11-10-prospect-acme.md <<'SEED'
---
status: emergent
scope: company
description: "Prospect call with Acme, demo"
last-reviewed: 2026-11-10
tags: [call-summary]
related: []
type: prospect
subcase: demo
schema-version: 2
date: 2026-11-10
participants: [Giulia Rossi (Head of Operations), Luca Bianchi (Operations Analyst), Sara Verdi (Account Executive)]
account: acme
source: notetaker:01ABC
---

# Acme demo: the morning reconciliation, shown on one warehouse

## What happened
Giulia and Luca saw the handover list built from one night shift. Giulia asked for the price for three warehouses.

## Actions
- Ours: Sara Verdi sends the proposal for three warehouses, by 2026-11-14. Sent on 2026-11-13.
- Theirs: Giulia Rossi brings Marco Neri, the CEO, to the next call.

## Next steps
- Proposal call with Giulia and Marco Neri.
SEED
cat > 12-workspace/01-workstreams/gtm/03-pipeline/acme/precall-2026-11-09.md <<'SEED'
---
status: emergent
scope: personal
description: "Precall brief, Acme demo of 2026-11-10"
last-reviewed: 2026-11-09
tags: [gtm, pipeline]
related: []
---

# Precall, Acme, 2026-11-10, demo

TL;DR: show the handover list on one warehouse; Giulia said the first hour of every morning is lost.
SEED
cat >> 03-entities/org/acme/history.md <<'SEED'
- 2026-11-13 [action] Proposal for three warehouses sent to Giulia Rossi. | src: crm:activity-0051
- 2026-11-10 [action] Demo held with Giulia Rossi and Luca Bianchi. | src: [[09-sources/call-summaries/2026-11/2026-11-10-prospect-acme.md]]
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
