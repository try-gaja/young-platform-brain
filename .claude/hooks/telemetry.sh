#!/usr/bin/env bash
# Usage telemetry sensor (PostToolUse on Read/Edit/Write): one JSONL line per event.
# The harness appends, not the model: deterministic compliance in code.
# brain-lint aggregates these (heat, dead files, co-access) when the sensor has data.
# Output is git-ignored exhaust: .claude/telemetry/YYYY-MM-DD.jsonl
export TELEMETRY_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

"$PY" - << 'PYEOF'
import os, json, datetime, pathlib
try:
    data = json.loads(os.environ.get("TELEMETRY_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
root = os.environ.get("CLAUDE_PROJECT_DIR", ".")
op = ""
_opf = pathlib.Path(root) / ".operator"
if _opf.exists():
    op = _opf.read_text(encoding="utf-8").strip()

path = (data.get("tool_input") or {}).get("file_path", "")
if not path:
    raise SystemExit(0)
try:
    rel = pathlib.Path(path).resolve().relative_to(pathlib.Path(root).resolve()).as_posix()
except Exception:
    raise SystemExit(0)   # outside the repo, not our business
line = {
    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
    "run": (data.get("session_id") or "")[:8],
    "op": op,
    "tool": data.get("tool_name", ""),
    "path": rel,
}
out = pathlib.Path(root) / ".claude/telemetry" / (datetime.date.today().isoformat() + ".jsonl")
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "a", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(line) + "\n")
PYEOF
exit 0
