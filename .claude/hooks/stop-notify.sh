#!/usr/bin/env bash
# Stop: end-of-run marker. Deliberately quiet (no desktop notification, no sound):
# it writes the run boundary so the telemetry can be segmented per run instead of
# per day. Loudness can be added later if someone actually wants it.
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

line = {"ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "run": (data.get("session_id") or "")[:8],
        "op": op, "event": "stop"}
out = root / ".claude/telemetry" / "runs.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "a", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(line) + "\n")
PYEOF
exit 0
