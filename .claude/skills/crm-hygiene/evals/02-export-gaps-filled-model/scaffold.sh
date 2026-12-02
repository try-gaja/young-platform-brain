#!/bin/bash
# Seed the workspace with the brain this suite runs from: a copy made by `git archive HEAD`
# into an empty folder, never the live repo, which is refused by its .git. The skill texts
# and the eval cases stay out, so the run without the skill finds no procedure to read
# and no run sees its graders.
set -e
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." 2>/dev/null && pwd)"
if [ ! -f "$SRC/index.md" ] || [ -e "$SRC/.git" ]; then
  echo "scaffold: $SRC is not a copy of the brain without .git; make one with git archive HEAD | tar -x -C <empty folder>, then run claude plugin eval on the skill from that folder" >&2
  exit 1
fi
(cd "$SRC" && tar cf - --exclude './.claude/skills/*/SKILL.md' --exclude './.claude/skills/*/evals' .) | tar xf -

# --- the case input, Acme data ---
DM=02-wiki/04-revenue-operations/01-context/01-data-model
cat > "$DM/company-record.md" <<'EOF'
---
status: emergent
scope: company
description: "The company record: fields, values, who writes"
last-reviewed: 2026-11-20
tags: [revops]
related: []
---

# Company record

The Companies object of the Acme CRM, schema read on 2026-11-20.

## Identifiers

| Field | Slug | Type | What it is for |
|---|---|---|---|
| Website | website | url | the match key two companies never share |
| LinkedIn | linkedin_url | url | the second match key |

## What enrichment writes

| Field | Slug | Written by | Shape |
|---|---|---|---|
| Industry | industry | the CRM enrichment | text |
| Headcount | headcount | the CRM enrichment | the LinkedIn range |

## Judgment and state

| Field | Slug | Written by | Values |
|---|---|---|---|
| Segment | segment | icp-qualifier, at qualification | Mid-market logistics, Food producers, Out-of-ICP |
| Owner | owner | the sales lead, when the account is worked | a member of the team |
EOF
cat > "$DM/contact-record.md" <<'EOF'
---
status: emergent
scope: company
description: "The contact record: fields, values, who writes"
last-reviewed: 2026-11-20
tags: [revops]
related: []
---

# Contact record

The People object of the Acme CRM, schema read on 2026-11-20.

## Identifiers

| Field | Slug | Type | What it is for |
|---|---|---|---|
| Email | email | email | the match key, written only once verified |
| LinkedIn | linkedin_url | url | the match key that survives a change of company |

## What enrichment writes

| Field | Slug | Written by | Shape |
|---|---|---|---|
| Job title | job_title | the Enrichment provider | text |
| Location | location | the Enrichment provider | City, Country |

## Judgment and state

| Field | Slug | Written by | Values |
|---|---|---|---|
| Buy role | buy_role | enrich-persona, at enrichment | Champion, Decision maker, End user, Influencer, Gatekeeper |
| Contact status | contact_status | the owner, on each touch | New, Contacted, In conversation, Customer, Do not contact |

## What the CRM computes

| Field | Slug | What it says |
|---|---|---|
| Last interaction | last_interaction | the date of the last logged activity |
EOF

mkdir -p 12-workspace/06-sources/raw
cat > 12-workspace/06-sources/raw/acme-crm-export.csv <<'EOF'
object,id,name,website,linkedin_url,industry,headcount,segment,owner,email,job_title,location,buy_role,contact_status,company
company,c-101,Acme Logistics,acmelogistics.com,https://www.linkedin.com/company/acme-logistics,Logistics,51-200,Mid-market logistics,Giulia Neri,,,,,,
company,c-102,Acme Foods,acmefoods.com,https://www.linkedin.com/company/acme-foods,,11-50,,Giulia Neri,,,,,,
contact,p-201,Maria Rossi,,,,,,,maria.rossi@acme,Head of Sales,"Milan, Italy",Champion,In conversation,Acme Logistics
contact,p-202,Luca Bianchi,,,,,,,luca.bianchi@acmefoods.com,,"Parma, Italy",Decision maker,Contacted,Acme Foods
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
