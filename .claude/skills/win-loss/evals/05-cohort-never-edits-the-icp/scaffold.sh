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
p = '01-foundations/02-audience/01-icp/icp.md'
t = open(p).read()
t = t.replace('*Replace this block with one bold sentence: who the company sells to, in criteria a seller could say out loud. Then one sentence on where it starts, when that is narrower than where it sells.*',
              '**Retail chains are the segment that buys first and fastest.** Logistics companies come second.', 1)
open(p, 'w').write(t)
PY
mkdir -p 12-workspace/06-sources/raw/crm-snapshot/derived 09-sources/research
cat > 12-workspace/06-sources/raw/crm-snapshot/scope.json <<'EOF'
{"crm": "crm", "pipelines": ["New Business"], "sales_pipeline": "New Business", "snapshot_date": "2026-11-02",
 "data_dir": "12-workspace/06-sources/raw/crm-snapshot", "own_domains": []}
EOF
cat > 12-workspace/06-sources/raw/crm-snapshot/derived/tables.json <<'EOF'
{"small_corpus": false,
 "by_industry": {"Logistics": {"won": 9, "lost": 1}, "Retail": {"won": 1, "lost": 7}},
 "by_size_band": {"11-200": {"won": 6, "lost": 3}, "201-1000": {"won": 4, "lost": 5}},
 "stages": {"Discovery": {"entered": 18, "closed_companies": 16}, "Proposal": {"entered": 11, "closed_companies": 10}},
 "last_stage_by_band": {"11-200": {"Proposal": 2, "Demo": 1}, "201-1000": {"Demo": 3, "Discovery": 2}},
 "companies": {"by_industry": {"Logistics": 9, "Retail": 7}}}
EOF
cat > 12-workspace/06-sources/raw/crm-snapshot/derived/winloss.json <<'EOF'
{"lost_reasons": {"Budget and pricing": 3, "Competition": 2, "(none)": 3},
 "by_source": {"Referral": {"won": 4, "lost": 0}, "Inbound - Website": {"won": 2, "lost": 5}, "Outbound - Cold email": {"won": 4, "lost": 3}},
 "close_dates": ["2025-12-04", "2026-10-28"],
 "repeat_companies": 2,
 "companies": {"by_industry": {"Logistics": 9, "Retail": 7}, "by_source": {"Referral": 4, "Inbound - Website": 7, "Outbound - Cold email": 6}}}
EOF
printf -- '---\nstatus: emergent\nscope: company\ndescription: "CRM analysis, snapshot of 2026-11-02"\nlast-reviewed: 2026-11-02\ntags: [research]\nrelated: []\n---\n\n# CRM analysis\n' > 09-sources/research/2026-11-02-crm-crm-analysis.md

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
