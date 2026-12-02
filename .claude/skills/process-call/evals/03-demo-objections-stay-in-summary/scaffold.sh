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
mkdir -p 03-entities/org/acme-logistics
cat > 03-entities/org/acme-logistics/acme-logistics.md <<'EOF'
---
status: emergent
scope: company
description: "Acme Logistics: freight forwarder, prospect"
last-reviewed: 2026-10-01
tags: [entity, org]
related: []
id: acme-logistics
---

# Acme Logistics

<!-- ground-default: observed: 2026-10-01 | status: active | trust: candidate | weight: 0.75 | source: https://acme-logistics.example/ -->

## Summary
A freight forwarder in northern Italy, about 120 people, road and sea freight for retailers.

## Relevance
A prospect: a sales team of eight reps working from a spreadsheet.

## Anchors

    linkedin:  urn:li:organization:5550001
    domain:    acme-logistics.example
    crm:       crm:1001

## State
As of 2026-10-01. A discovery call is booked with their head of sales operations.

Waiting for:
- the discovery call, from Marco Rossi
EOF
cat > 03-entities/org/acme-logistics/history.md <<'EOF'
---
status: emergent
scope: company
description: "Append-only account timeline, six typed kinds"
last-reviewed: 2026-10-01
tags: [entity, history]
related: []
---

# History

- 2026-10-01 [action] Discovery call booked with Marco Rossi, Head of Sales Operations. | src: crm:activity_77
- 2026-09-20 [signal] Acme Logistics posted a Sales Operations Manager role. | src: https://acme-logistics.example/careers
EOF
mkdir -p 12-workspace/06-sources/raw
D=$(date +%F)
cat > 12-workspace/06-sources/raw/acme-demo.txt <<EOF
Notetaker transcript, id notetaker:01ADE, date $D, 45 minutes
Participants: Laura Conti (us, Account Executive), Marco Rossi (Acme Logistics, Head of Sales Operations), Sara Ferri (Acme Logistics, Sales Rep)

Laura Conti: This is the quote screen, the price list is read from one place.
Sara Ferri: Can I still export it to PDF? Our clients want PDFs.
Laura Conti: Yes, one click.
Marco Rossi: The pipeline view is what I need. Can you show it again with the lanes filter?
Laura Conti: Sure, here it is filtered by lane.
Sara Ferri: Honestly, we tried a CRM before and nobody updated it. Why would this be different?
Marco Rossi: And our IT will ask where the data sits. We had trouble with that last time.
Laura Conti: The data is hosted in the EU, I will send the security sheet.
Marco Rossi: Paolo, our CEO, needs to see this before anything moves.
Laura Conti: Shall we book the proposal call with Paolo?
Marco Rossi: Not yet, I will come back to you after I talk to him.
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
