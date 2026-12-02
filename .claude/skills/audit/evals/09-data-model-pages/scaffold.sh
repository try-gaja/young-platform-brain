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
mkdir -p acme-data/hubspot
echo 'acme-data/' >> .gitignore
python3 - <<'PY'
import json, os, sys
sys.path.insert(0, '.claude/skills/audit/scripts')
from tests import test_datamodel as t
day = 'acme-data/hubspot/2026-10-16'
os.makedirs(os.path.join(day, 'schema'))
os.makedirs(os.path.join(day, 'raw'))
json.dump(t.schema(), open(os.path.join(day, 'schema', 'schema.json'), 'w'), indent=1)
for obj, recs in t.RECORDS.items():
    json.dump({"records": recs, "excluded_by_type": 0} if obj == "companies" else recs,
              open(os.path.join(day, 'raw', obj + '.json'), 'w'), indent=1)
json.dump({"crm": "hubspot", "client_slug": "acme", "snapshot_date": "2026-10-16",
           "data_dir": day, "pipelines": ["Sales"], "sales_pipeline": "Sales"},
          open('acme-data/hubspot/scope.json', 'w'), indent=1)
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost

