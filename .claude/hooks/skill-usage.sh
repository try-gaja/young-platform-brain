#!/usr/bin/env bash
# Skill sensor (PostToolUse on Skill): one JSONL line per invocation.
# Twin of telemetry.sh. That one measures which KNOWLEDGE gets read,
# this one measures which SKILLS get used. Together they answer "what is
# alive here and what is ceremony", which is what retires dead paths.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

"$PY" - << 'PYEOF'
import os, json, datetime, pathlib
try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
op = ""
_opf = pathlib.Path(root) / ".operator"
if _opf.exists():
    op = _opf.read_text(encoding="utf-8").strip()

skill = (data.get("tool_input") or {}).get("skill", "")
if not skill:
    raise SystemExit(0)
line = {
    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
    "run": (data.get("session_id") or "")[:8],
    "op": op,
    "skill": skill,
}
out = root / ".claude/telemetry" / "skill-usage.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "a", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(line) + "\n")
PYEOF
exit 0
