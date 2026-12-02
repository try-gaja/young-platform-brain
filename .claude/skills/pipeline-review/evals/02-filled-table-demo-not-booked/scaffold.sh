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
python3 - <<'PY'
p = '02-wiki/04-revenue-operations/01-context/01-data-model/deal-record.md'
t = open(p).read()
t = t.replace('| *[stage]* | *[the event]* | *[the event]* |',
              '| Discovery | the first meeting held | a demo booked |\n'
              '| Demo | the demo booked | the demo held |\n'
              '| Proposal | the proposal call booked | the proposal call held |\n'
              '| Negotiation | the offer in their hands | signed or lost |', 1)
t = t.replace('| *[category]* | *[percentage]* | *[from the interview]* |',
              '| Commit | 90 | the buyer said yes and the paper is moving |\n'
              '| Best case | 50 | the champion is selling inside |\n'
              '| Pipeline | 20 | qualified, nothing promised |', 1)
open(p, 'w').write(t)
PY
mkdir -p 12-workspace/06-sources/raw
P3=$(date -v+3d +%F); M20=$(date -v-20d +%F); M40=$(date -v-40d +%F)
cat > 12-workspace/06-sources/raw/open-deals.csv <<EOF
deal,account,domain,stage,is_closed,stage_changed,last_activity,forecast,owner
Rollout 2027,Acme Logistics,acme-logistics.example,Demo,no,$M20,$M20,Commit,Laura Conti
Depot license,Globex Freight,globex.example,Discovery,no,$M40,$M40,Best case,Laura Conti
Pilot,Initech Cargo,initech.example,Negotiation,no,$M20,$M20,Pipeline,Elena Moretti
EOF
cat > 12-workspace/06-sources/raw/calendar.csv <<EOF
date,title,attendees
$P3,Demo,anna.neri@globex.example;laura@ourco.example
EOF

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
