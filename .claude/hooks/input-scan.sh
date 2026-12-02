#!/usr/bin/env bash
# Wrapper so the PreToolUse registration does not depend on a shebang.
#
# A registration that invokes input-scan.py directly resolves the interpreter through
# `#!/usr/bin/env python3`. That line does not exist on Windows and the name it resolves
# on PATH may be the Microsoft Store alias, so the scan would be dead while the session
# looks healthy. The scan itself lives in input-scan.py: this file only decides which
# interpreter runs it, and refuses the write when there is none, because a scan that
# cannot run must not report a clean pass.
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
[ -n "$PY" ] || { brain_python_missing; echo "BLOCKED: input-scan could not run." >&2; exit 2; }
exec "$PY" "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/input-scan.py" "$@"
