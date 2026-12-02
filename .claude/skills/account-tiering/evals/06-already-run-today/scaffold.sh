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

mkdir -p 09-sources/raw 12-workspace/01-workstreams/gtm/02-prospecting/lists
python3 - <<'PY'
import datetime as dt, pathlib
today = dt.date.today()
d = lambda n: (today + dt.timedelta(days=n)).isoformat()
scores = True
rows = [
    ("Globex", "globex.example", "82", "verified", "Logistics scale-ups", d(-10), d(20), "", "Outbound"),
    ("Initech", "initech.example", "61", "provisional", "Manufacturing payroll", "", "", d(-4), "Outbound"),
    ("Umbrella", "umbrella.example", "40", "verified", "Clinical research", "", "", "", "Outbound"),
    ("Hooli", "hooli.example", "70", "verified", "Agencies", "", "", d(-5), "Referral"),
    ("Vandelay", "vandelay.example", "", "", "Out-of-ICP", "", "", "", "Event"),
    ("Soylent", "soylent.example", "", "", "", "", "", "", "Inbound"),
]
lines = ["Company,Domain,Account Score,Score state,Segment,Last signal,Signal expires,Last inbound reply,Source"]
for r in rows:
    r = list(r)
    if not scores:
        r[2], r[3] = "", ""
    lines.append(",".join(r))
pathlib.Path("09-sources/raw/crm-companies-export.csv").write_text("\n".join(lines) + "\n")
PY

python3 - <<'PY'
import datetime as dt, pathlib
day = dt.date.today().isoformat()
pathlib.Path(f"12-workspace/01-workstreams/gtm/02-prospecting/{day}-tiering.md").write_text(
    f"# Tiering, {day}\n\n## Accounts\n\n| # | Account | Domain | Tier |\n|---|---|---|---|\n| 1 | Globex | globex.example | Tier 1 |\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
