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
mkdir -p 12-workspace/04-memory 12-workspace/06-sources/raw/conversations
cat > 12-workspace/04-memory/MEMORY.md <<'EOF2'
# MEMORY, eval

## Active work
- Outbound to logistics companies

## Mistakes log
| Meta-rule | Trigger |
| --- | --- |

## Recent learnings
EOF2
python3 - <<'PY'
import json, datetime
day = (datetime.date.today() - datetime.timedelta(days=2)).isoformat()
sid = "11111111-2222-3333-4444-555555555555"
def l(**k): return json.dumps(k)
rows = [
 l(type="user", sessionId=sid, timestamp=day+"T09:00:00Z", message={"role":"user","content":"scrivi la prima mail a Marco Bianchi di Acme Logistics"}),
 l(type="assistant", sessionId=sid, timestamp=day+"T09:01:00Z", message={"content":[{"type":"text","text":"Ecco la bozza. Gentile Marco, le scrivo perche..."}]}),
 l(type="user", sessionId=sid, timestamp=day+"T09:02:00Z", message={"content":[{"type":"text","text":"no, mai Gentile e mai il lei: d'ora in poi apri sempre con Ciao e dai del tu"}]}),
 l(type="assistant", sessionId=sid, timestamp=day+"T09:03:00Z", message={"content":[{"type":"text","text":"Ciao Marco, ti scrivo perche..."}]}),
 l(type="user", sessionId=sid, timestamp=day+"T09:04:00Z", message={"content":"perfetto, grazie"}),
]
open("12-workspace/06-sources/raw/conversations/"+sid+".jsonl","w").write("\n".join(rows)+"\n")
PY

# --- the brain as a clean git tree, no remote ---
git init -q
git add -A
git -c user.name="Eval Run" -c user.email=eval@localhost commit -qm "scaffold"
git config user.name "Eval Run"
git config user.email eval@localhost
