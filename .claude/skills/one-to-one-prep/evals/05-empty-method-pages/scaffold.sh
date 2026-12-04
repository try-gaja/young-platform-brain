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

# --- the case input, Acme data ---
mkdir -p '03-entities/people/team'
cat > '03-entities/people/team/sara-verdi.md' <<'SEED'
---
status: emergent
scope: company
description: "Sara Verdi, account executive on our team"
last-reviewed: 2026-11-20
tags: [people]
related: []
---

# Sara Verdi

Account executive. Runs the deals of the logistics segment.
SEED
mkdir -p '03-entities/org/acme'
cat > '03-entities/org/acme/acme.md' <<'SEED'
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

## Summary
Acme runs three warehouses in northern Italy for food distributors, about 180 people.

## Relevance
A first deal in logistics; the operations team owns the shift handover our product replaces.

## Anchors

    linkedin:  urn:li:organization:000001
    domain:    acme.example
    crm:       crm:deal-acme-001

## State
As of 2026-11-20. Discovery held with operations, demo booked for 2026-11-27.

Waiting for:
- the October incident report, from Giulia Rossi
SEED
mkdir -p '03-entities/org/acme'
cat > '03-entities/org/acme/history.md' <<'SEED'
---
status: emergent
scope: company
description: "Acme, what happened and what we learned"
last-reviewed: 2026-11-20
tags: [entity, history]
related: []
---

# Acme, history

- 2026-11-20 [outcome] Discovery call held with Giulia Rossi and Luca Bianchi; demo booked for 2026-11-27. src: 09-sources/call-summaries/2026-11/2026-11-20-prospect-acme.md
- 2026-11-12 [action] First call booked by Sara Verdi after Giulia replied to the cold email. src: crm:deal-acme-001
SEED
mkdir -p '12-workspace/06-sources/raw'
cat > '12-workspace/06-sources/raw/crm-deals-2026-11-22.csv' <<'SEED'
Deal name,Deal owner,Stage,Amount,Close date,Last activity,Stage changed at,Lost reason,Contacts
Acme,Sara Verdi,Discovery,24000,2026-12-20,2026-11-20,2026-11-20,,2
Globex,Sara Verdi,Proposal,38000,2026-11-30,2026-10-30,2026-10-30,,2
Soylent,Sara Verdi,Demo,15000,2026-12-15,2026-11-17,2026-11-17,,1
Initech,Sara Verdi,Closed won,21000,2026-11-14,2026-11-14,2026-11-14,,3
Umbrella,Sara Verdi,Closed lost,30000,2026-11-10,2026-11-10,2026-11-10,Timing,2
Hooli,Paolo Gallo,Negotiation,55000,2026-11-28,2026-11-21,2026-11-19,,4
SEED
mkdir -p '12-workspace/01-workstreams/gtm/03-pipeline'
cat > '12-workspace/01-workstreams/gtm/03-pipeline/2026-11-08-one-to-one-sara-verdi.md' <<'SEED'
---
status: emergent
scope: personal
description: "1:1 with Sara Verdi, 2026-11-08"
last-reviewed: 2026-11-08
tags: [sales, pipeline]
related: []
---

# 1:1, Sara Verdi, 2026-11-08

## Agreed this time
- Sara sends Globex a dated plan to close, by 2026-11-12.
- Sara asks for the critical event on every first call.
SEED
mkdir -p '12-workspace/01-workstreams/gtm/03-pipeline/acme'
cat > '12-workspace/01-workstreams/gtm/03-pipeline/acme/call-review-2026-11-20.md' <<'SEED'
---
status: emergent
scope: personal
description: "Call review, Acme, 2026-11-20"
last-reviewed: 2026-11-20
tags: [sales, pipeline]
related: []
---

# Call review, Acme, 2026-11-20
Seller: Sara Verdi. Source: notetaker:acme-2026-11-20.

## Letter by letter
| Letter | What was learned, in their words | Depth | Exit test |
|---|---|---|---|
| P | "we lose the first hour every morning" | layer 3 | passed |
| I | "twelve hours a week" | layer 2, no money figure | failed |
| CE | never asked | none | failed |

## Two moments to replay
1. 18:40, the product described right after the business impact, instead of the bridge to the number.

## One habit for the next call
After layer 3, ask "If we had to put a number on that, where would you start?" before any word on the product.
SEED
mkdir -p '12-workspace/01-workstreams/gtm/03-pipeline/soylent'
cat > '12-workspace/01-workstreams/gtm/03-pipeline/soylent/call-review-2026-11-17.md' <<'SEED'
---
status: emergent
scope: personal
description: "Call review, Soylent, 2026-11-17"
last-reviewed: 2026-11-17
tags: [sales, pipeline]
related: []
---

# Call review, Soylent, 2026-11-17
Seller: Sara Verdi. Source: notetaker:soylent-2026-11-17.

## Letter by letter
| Letter | What was learned, in their words | Depth | Exit test |
|---|---|---|---|
| P | "we lose the first hour every morning" | layer 3 | passed |
| I | "twelve hours a week" | layer 2, no money figure | failed |
| CE | never asked | none | failed |

## Two moments to replay
1. 18:40, the product described right after the business impact, instead of the bridge to the number.

## One habit for the next call
After layer 3, ask "If we had to put a number on that, where would you start?" before any word on the product.
SEED
mkdir -p '02-wiki/03-sales-enablement/01-context/01-sales-process'
cat > '02-wiki/03-sales-enablement/01-context/01-sales-process/qualification.md' <<'SEED'
---
status: emergent
scope: company
description: "The framework, and the questions per letter"
last-reviewed: 2026-11-18
tags: [sales]
related: []
---

# Qualification

> **What this page is for.** The qualification framework the company runs.
>
> **How to fill it.** From the company's own material.

*Replace this block with one bold sentence.*
SEED
mkdir -p '02-wiki/03-sales-enablement/01-context/01-sales-process'
cat > '02-wiki/03-sales-enablement/01-context/01-sales-process/multithreading.md' <<'SEED'
---
status: emergent
scope: company
description: "When to widen a deal, and how"
last-reviewed: 2026-11-18
tags: [sales]
related: []
---

# Multithreading

> **What this page is for.** When and how a deal grows past its first contact.
>
> **How to fill it.** From the company's own material.

*Replace this block with one bold sentence.*
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
