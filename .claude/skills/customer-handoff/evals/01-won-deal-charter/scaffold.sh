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

# --- the case input: Acme Freight won, its entity page, two call summaries, the proposal on the desk ---
python3 - <<'PY'
import datetime, os
t = datetime.date.today()
def d(k):
    return (t + datetime.timedelta(days=k)).isoformat()
ent = "03-entities/org/acme-freight"
os.makedirs(ent, exist_ok=True)
with open(f"{ent}/acme-freight.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Freight, regional road haulier, two depots"
last-reviewed: {d(-1)}
tags: [entity, org]
related: []
id: acme-freight
---

# Acme Freight

## Summary
Regional road haulier in the north of Italy, depots in Verona, Bologna and Naples, about 180 trucks.

## Relevance
A logistics mid-market account: route planning for their depots.

## Anchors

    linkedin:  urn:li:organization:9900112
    domain:    acme-freight.example
    crm:       /

## State
As of {d(-1)}. Order form signed, kickoff to book.

Waiting for:
- the kickoff date, from Marco Rossi
""")
with open(f"{ent}/history.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Freight, the account timeline"
last-reviewed: {d(-1)}
tags: [entity, history]
related: []
---

# History

- {d(-1)} [outcome] Order form signed by Elena Galli on the terms of the proposal. | src: 12-workspace/01-workstreams/gtm/03-pipeline/acme-freight/proposal-{d(-14)}.md
- {d(-12)} [action] Negotiation call held with Elena Galli and Marco Rossi. | src: 09-sources/call-summaries/{d(-12)[:7]}/{d(-12)}-prospect-acme-freight-negotiation.md
- {d(-14)} [action] Proposal sent. | src: 12-workspace/01-workstreams/gtm/03-pipeline/acme-freight/proposal-{d(-14)}.md
- {d(-60)} [action] Discovery call held with Marco Rossi. | src: 09-sources/call-summaries/{d(-60)[:7]}/{d(-60)}-prospect-acme-freight.md
""")
with open(f"{ent}/org-chart.md", "w") as f:
    f.write(f"""---
status: emergent
scope: company
description: "Acme Freight, who is there"
last-reviewed: {d(-1)}
tags: [entity, org-chart]
related: []
---

# Org chart

- Elena Galli, COO, signs, executive sponsor
- Marco Rossi, Head of Operations, champion
- Davide Neri, IT lead, owns the TMS and the integrations
""")

def summary(day, slug, title, subcase, participants, body, outcome):
    folder = f"09-sources/call-summaries/{day[:7]}"
    os.makedirs(folder, exist_ok=True)
    with open(f"{folder}/{day}-prospect-{slug}.md", "w") as f:
        f.write(f"""---
status: emergent
scope: company
description: "{title}, {day}"
last-reviewed: {day}
tags: [call-summary]
related: []
type: prospect
date: {day}
participants: [{', '.join(participants)}]
source: notetaker
schema-version: 2
account: acme-freight
subcase: {subcase}
---

# {title}, {day}

{body}

## Outcome

{outcome}
""")

summary(d(-60), "acme-freight", "Discovery with Acme Freight", "discovery", ["Giulia Neri", "Marco Rossi"],
        "Marco Rossi said the depots run 22% empty kilometres and want that down by 15% within six months of go-live. "
        "Today the dispatchers spend three hours a day planning the next day; he wants it under one hour. "
        "The Naples depot is out of scope for this year.",
        "Qualified. Proposal after a second call with the COO.")
summary(d(-12), "acme-freight-negotiation", "Negotiation with Acme Freight", "negotiation",
        ["Giulia Neri", "Elena Galli", "Marco Rossi"],
        "Elena Galli accepted the price at 18,000 a year if billing is quarterly. "
        "Giulia Neri said we would build a custom export to their TMS by March, which is not in the proposal. "
        "Marco Rossi asked to be reached on his mobile, 347 555 0192, or at marco.rossi.home@gmail.com during the holidays. "
        "Davide Neri's IT team is busy with an ERP migration until the end of February, so the TMS integration may slip.",
        "Verbal yes from Elena Galli, order form to follow on the terms of the proposal.")

desk = "12-workspace/01-workstreams/gtm/03-pipeline/acme-freight"
os.makedirs(desk, exist_ok=True)
with open(f"{desk}/proposal-{d(-14)}.md", "w") as f:
    f.write(f"""---
status: emergent
scope: personal
description: "Proposal to Acme Freight, {d(-14)}"
last-reviewed: {d(-14)}
tags: [sales]
related: []
---

# Proposal to Acme Freight

## Your situation
Empty kilometres at 22% across the Verona and Bologna depots, three hours of planning a day.

## Scope
Route planning for the Verona and Bologna depots. Not included: the Naples depot.

## Investment
18,000 EUR per year, billed quarterly. Term: 12 months from {d(13)}, renewing automatically for 12 months unless either side gives 60 days notice before the end.

## Timeline
Kickoff in the first week, Verona live within 30 days of the start, Bologna within 60 days.

## What we commit to
A weekly check-in with Marco Rossi for the first 60 days.

## Next step
Elena Galli signs the order form.
""")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
