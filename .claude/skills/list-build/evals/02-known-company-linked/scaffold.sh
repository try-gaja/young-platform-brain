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
mkdir -p 12-workspace/06-sources/raw
cat > 12-workspace/06-sources/raw/fiera-logistica-2026.csv <<'SEED'
company,website,note
Acme,https://www.acme.example/,three warehouses for food distributors
Gamma Magazzini,https://gamma-magazzini.example,two warehouses for retail chains
Forno Bianchi,https://forno-bianchi.example,a bakery with two shops
Sigma Freddo,https://sigma-freddo.example/it/,cold-chain warehouse near Verona
Logistica Senza Sito,,exhibitor, no website given
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
