#!/usr/bin/env bash
# Write sensor (PostToolUse on Write/Edit): records that a knowledge page changed.
#
# It does NOT write log.md. The constitutional says the log line ships in the same
# bundle as the page write, which is the writing skill's job. This hook is the
# INDEPENDENT witness: brain-lint compares what actually changed against what the
# log claims, and flags the gap. A sensor that also wrote the log could not catch it.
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

path = (data.get("tool_input") or {}).get("file_path", "")
if not path or not path.endswith(".md"):
    raise SystemExit(0)
try:
    rel = pathlib.Path(path).resolve().relative_to(root.resolve()).as_posix()
except Exception:
    raise SystemExit(0)
if rel.startswith((".claude/telemetry", ".git")):
    raise SystemExit(0)
knowledge = ("01-foundations/", "02-wiki/", "03-entities/", "06-learning/", "07-memory/")
if not rel.startswith(knowledge):
    raise SystemExit(0)
line = {
    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
    "run": (data.get("session_id") or "")[:8],
    "op": op,
    "path": rel,
}
out = root / ".claude/telemetry" / "writes.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "a", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(line) + "\n")
PYEOF
exit 0
