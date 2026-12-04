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
cat > '03-entities/org/acme/org-chart.md' <<'SEED'
---
status: emergent
scope: company
description: "Acme, the current roster"
last-reviewed: 2026-11-20
tags: [entity, org-chart]
related: []
---

# Acme, org chart

- Marco Neri (CEO), signs every contract above the operations budget.
- Giulia Rossi (Head of Operations), owns the three warehouses and the shift handover.
- Luca Bianchi (Operations Analyst), reports to Giulia, builds the weekly operations report.
SEED
mkdir -p '02-wiki/03-sales-enablement/01-context/04-commercial'
cat > '02-wiki/03-sales-enablement/01-context/04-commercial/pricing.md' <<'SEED'
---
status: emergent
scope: company
description: "The list price of everything we sell"
last-reviewed: 2026-11-18
tags: [sales, pricing]
related: []
---

# Pricing

**One package per warehouse count, billed yearly up front, priced per site.**

## Packages

| Package | Price | Billing |
|---|---|---|
| Standard, up to three sites | 24000 per year | yearly, up front |
| Plus, up to ten sites | 60000 per year | yearly, up front |

## One-off fees

| Fee | What it covers | Amount | When it is waived |
|---|---|---|---|
| Onboarding | setup, the handover checklist built with the team, training | 3000 | never |
SEED
mkdir -p '02-wiki/03-sales-enablement/01-context/04-commercial'
cat > '02-wiki/03-sales-enablement/01-context/04-commercial/discount-rules.md' <<'SEED'
---
status: emergent
scope: company
description: "Who may move the price, and what it buys back"
last-reviewed: 2026-11-18
tags: [sales, pricing]
related: []
---

# Discount rules

**Two bands, up to twenty percent in all, and every discount is an exchange.**

## Discount bands

| Discount | Who approves | On what condition | What we get back |
|---|---|---|---|
| up to 10% | Account executive | a two-year term | the second year committed |
| up to 20% | Head of sales | a two-year term and a case study | the case study and a reference call |

## Price floor

Standard is never signed below 19200 per year.

## Items never discounted

Onboarding, because it is the team's time.
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
