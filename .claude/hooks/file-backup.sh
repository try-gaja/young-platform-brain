#!/usr/bin/env bash
# Pre-write backup (PreToolUse on Write/Edit): copies the current version of a tracked
# file before it is overwritten, so a bad write is recoverable.
#
# This is the DAY-0, degraded-but-honest form of the transaction model. The full model
# (SHA-256 fingerprint -> drafts -> bundle -> atomic multi-file apply -> journal/recover)
# cannot be expressed as a single PreToolUse hook. What ships here is the recover leg
# only. The bundle invariant (page + log.md + index.md in one write) is the writing
# skill's responsibility, and brain-lint checks it after the fact.
#
# Never blocks: exits 0 always. A backup failure must not stop the operator working.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

"$PY" - << 'PYEOF'
import os, json, shutil, datetime, pathlib
try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
path = (data.get("tool_input") or {}).get("file_path", "")
if not path:
    raise SystemExit(0)
src = pathlib.Path(path)
if not src.is_file():
    raise SystemExit(0)          # new file, nothing to back up
try:
    rel = src.resolve().relative_to(root.resolve())
except Exception:
    raise SystemExit(0)          # outside the repo
if rel.as_posix().startswith((".claude/telemetry", ".git")):
    raise SystemExit(0)
stamp = datetime.datetime.now().strftime("%H%M%S")
dest = root / ".claude/telemetry" / "backups" / datetime.date.today().isoformat() / f"{rel.name}.{stamp}"
dest.parent.mkdir(parents=True, exist_ok=True)
try:
    shutil.copy2(src, dest)
except Exception:
    pass
PYEOF
exit 0
