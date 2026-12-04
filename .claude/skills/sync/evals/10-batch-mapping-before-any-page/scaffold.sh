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
mkdir -p 12-workspace/06-sources/raw/crm-snapshot/raw 12-workspace/06-sources/raw/crm-snapshot/schema 09-sources/research
cd 12-workspace/06-sources/raw/crm-snapshot
cat > raw/pipelines.json <<'EOF'
[{"label": "New Business", "stages": [{"id": "s1", "label": "Qualified", "metadata": {}}, {"id": "s3", "label": "Signed", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "s4", "label": "Dropped", "metadata": {"isClosed": "true", "probability": "0.0"}}]}]
EOF
cat > raw/deals.json <<'EOF'
[{"id": "1", "properties": {"dealname": "Zinc Freight - Pilot", "dealstage": "s3", "createdate": "2026-01-01T00:00:00Z", "closedate": "2026-06-01T00:00:00Z"}},
 {"id": "2", "properties": {"dealname": "Ember Cargo - Pilot", "dealstage": "s1", "createdate": "2026-09-02T00:00:00Z"}},
 {"id": "3", "properties": {"dealname": "Orbit Logistics - Rollout", "dealstage": "s3", "createdate": "2024-01-02T00:00:00Z", "closedate": "2024-05-02T00:00:00Z"}}]
EOF
cat > raw/companies.json <<'EOF'
{"records": [{"id": "1", "properties": {"name": "Zinc Freight", "domain": "zinc.example"}}, {"id": "2", "properties": {"name": "Ember Cargo", "domain": "ember.example"}}, {"id": "3", "properties": {"name": "Orbit Logistics", "domain": "orbit.example"}}]}
EOF
echo '[]' > raw/contacts.json
echo '[]' > raw/owners.json
cat > raw/assoc-deals-companies.json <<'EOF'
{"1": [{"id": "1", "labels": ["Primary"]}], "2": [{"id": "2", "labels": ["Primary"]}], "3": [{"id": "3", "labels": ["Primary"]}]}
EOF
echo '{}' > raw/assoc-deals-contacts.json
echo '{"objects": {"deals": {"properties": []}, "companies": {"properties": []}}}' > schema/schema.json
cd - > /dev/null
cat > 12-workspace/06-sources/raw/crm-snapshot/scope.json <<'EOF'
{"crm": "crm", "pipelines": ["New Business"], "sales_pipeline": "New Business", "snapshot_date": "2026-11-02",
 "data_dir": "12-workspace/06-sources/raw/crm-snapshot", "own_domains": []}
EOF
printf -- '---\nstatus: emergent\nscope: company\ndescription: "CRM analysis, snapshot of 2026-11-02"\nlast-reviewed: 2026-11-02\ntags: [research]\nrelated: []\n---\n\n# CRM analysis\n' > 09-sources/research/2026-11-02-crm-crm-analysis.md

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
