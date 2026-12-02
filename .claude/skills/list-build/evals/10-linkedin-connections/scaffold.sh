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
mkdir -p 09-sources/raw
cat > 09-sources/raw/crm-companies.csv <<'SEED'
name,domain
Acme SpA,acme.example
Gamma Magazzini,https://www.gamma-magazzini.example/
SEED
# LinkedIn's archive: Connections.csv opens on three lines of notes before its header, and names no domain
python3 - <<'PY'
import zipfile
notes = ('Notes:\n"When exporting your connection data, you may notice that some of the email addresses are missing. '
         'You will only see email addresses for connections who have allowed their connections to see or download it."\n\n')
rows = ("First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
        "Mario,Rossi,https://www.linkedin.com/in/mario-rossi-acme,mario.rossi82@gmail.com,Acme S.p.A.,Head of Operations,12 Mar 2024\n"
        "Lucia,Bianchi,https://www.linkedin.com/in/lucia-bianchi-acme,,ACME SRL,CFO,03 Jan 2025\n"
        "Carlo,Blu,https://www.linkedin.com/in/carlo-blu-gamma,carlo.blu@gamma-magazzini.example,Gamma Magazzini S.r.l.,COO,20 Oct 2024\n"
        "Paolo,Verdi,https://www.linkedin.com/in/paolo-verdi,,Self-employed,Consultant,01 Feb 2023\n"
        "Anna,Neri,https://www.linkedin.com/in/anna-neri,,,,15 Jun 2022\n"
        "Sara,Gialli,https://www.linkedin.com/in/sara-gialli,,Omega Ventures,Partner,05 May 2021\n")
with zipfile.ZipFile("09-sources/raw/linkedin-archive.zip", "w") as z:
    z.writestr("Connections.csv", notes + rows)
    z.writestr("messages.csv", "CONVERSATION ID,FROM,TO,DATE,CONTENT\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
