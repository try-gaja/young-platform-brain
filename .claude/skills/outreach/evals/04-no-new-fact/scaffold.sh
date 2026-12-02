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
mkdir -p 03-entities/people/contacts
cat > 03-entities/people/contacts/giulia-rossi.md <<'SEED'
---
status: emergent
scope: company
description: "Giulia Rossi, Head of Operations at Acme"
last-reviewed: 2026-11-20
tags: [entity, people]
related: []
id: giulia-rossi
---

# Giulia Rossi

<!-- ground-default: observed: 2026-11-20 | status: active | trust: candidate | weight: 0.9 | source: https://www.linkedin.com/in/giulia-rossi-example/ -->

## Summary
Head of Operations at [[03-entities/org/acme/acme.md]] since 2025, runs the three warehouses and the shift plan.

## Anchors

    linkedin:  https://www.linkedin.com/in/giulia-rossi-example/
    org:       [[03-entities/org/acme/acme.md]]
    crm:       crm:contact-giulia-001

## State
As of 2026-11-20. Not contacted yet.

## History
- 2026-11-10 [signal] Posted about the first hour of every morning lost to working out what the night shift left open. | src: https://www.linkedin.com/posts/giulia-rossi-example-001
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
cat > 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme/enrichment.md <<'SEED'
---
status: emergent
scope: personal
description: "Acme, the people enriched"
last-reviewed: 2026-11-20
tags: [gtm, prospecting]
related: []
---

# Acme, enrichment

## Giulia Rossi, Head of Operations
- Role: Champion. Persona: none of the three shipped fits, enriched on the role.
- B1 strong: 2026-11-10 post on the first hour lost every morning to the night shift's open tickets.
- B5 strong: Head of Operations since 2025, came from a 3PL where she ran one site.
- Pain: the first hour of every morning goes on reconstructing what the night shift left open.
- Desire: a morning that starts from a list, not from a search.
- Goal: on-time deliveries across three, soon four, warehouses.
- Angle: the fourth warehouse doubles a reconciliation that already costs her team an hour a day.
- Channel: email, verified.
SEED
mkdir -p 12-workspace/01-workstreams/gtm/01-knowledge
cat > 12-workspace/01-workstreams/gtm/01-knowledge/voice.md <<'SEED'
---
status: emergent
scope: personal
description: "The operator's outreach voice"
last-reviewed: 2026-11-20
tags: [gtm, voice]
related: []
---

# Outreach voice

- Short sentences, first person singular, no greeting beyond the first name.
- Never "I hope this finds you well", never "quick question".
- One number of theirs in the first three lines.
- Italian to Italian prospects, the informal "tu" with operations people.
- Cut on sight: "leverage", "seamless", "solution".
SEED
D=$(date -v-21d +%F)
cat > 12-workspace/01-workstreams/gtm/02-prospecting/accounts/acme/outreach-log.md <<SEED
---
status: emergent
scope: personal
description: "Acme, the touches sent"
last-reviewed: $D
tags: [gtm, prospecting]
related: []
---

# Acme, outreach log

## $D, email, Giulia Rossi (Champion), sent
Angle: the fourth warehouse doubles the morning reconciliation.
Subject: il turno di notte
Giulia, un'ora ogni mattina per capire cosa ha lasciato aperto la notte: con Piacenza diventano due. Ti mando come lo misurano altri magazzini?
Outcome: no reply.
SEED
cat >> 03-entities/org/acme/history.md <<SEED
- $D [action] First email sent to Giulia Rossi on the morning reconciliation. | src: crm:activity-0060
SEED

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
