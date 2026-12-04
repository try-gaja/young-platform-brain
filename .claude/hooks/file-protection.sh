#!/usr/bin/env bash
# Guard (PreToolUse on Write/Edit). The only hook that BLOCKS.
# Two jobs from the security baseline:
#   1. 09-sources/raw/ is read-only by contract. The agent reads it, never writes it.
#   2. secrets never get committed: a write to .env or content carrying an obvious
#      key pattern is refused.
# Blocking protocol: exit 2 with the reason on stderr. The python exit code is
# propagated deliberately: a trailing `exit 0` here would print the refusal and
# allow the write anyway.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# GATE: fails CLOSED. A write that cannot be inspected is refused, because a gate
# that waves writes through when its interpreter is missing is the silent failure
# this resolver exists to end.
[ -n "$PY" ] || { brain_python_missing; echo "BLOCKED: the gate could not run." >&2; exit 2; }

"$PY" - << 'PYEOF'
import os, json, pathlib, re, sys
try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
tool_input = data.get("tool_input") or {}
path = tool_input.get("file_path", "")
if not path:
    raise SystemExit(0)
try:
    rel = pathlib.Path(path).resolve().relative_to(root.resolve()).as_posix()
except Exception:
    raise SystemExit(0)

# 09-sources/raw/processing-log.md is the one written file in here and it is named,
# not pattern-matched: it is the RECEIPT for the evidence beside it, not evidence, and
# it is updated every time a source is mined. Everything else under raw/ stays
# immutable.
if rel.startswith("09-sources/raw/") and rel != "09-sources/raw/processing-log.md":
    sys.stderr.write(
        "BLOCKED: 09-sources/raw/ is immutable by contract. The agent reads raw sources, "
        "never writes them. Write the derived page to its own home and point source: back here.\n"
        "The one exception is 09-sources/raw/processing-log.md, the receipt.\n")
    raise SystemExit(2)

if rel == ".env" or rel.endswith("/.env"):
    sys.stderr.write("BLOCKED: .env holds live secrets and is git-ignored. Edit .env.example instead.\n")
    raise SystemExit(2)

content = tool_input.get("content") or tool_input.get("new_string") or ""
# The character class has to admit - and _ : an Anthropic key is sk-ant-api03-...
# and a class of [A-Za-z0-9] stops at the first hyphen, three characters in, far
# under the length floor, and the hook lets a key-shaped string straight through.
patterns = [
    (r"\bsk-[A-Za-z0-9_-]{20,}", "an API key"),
    (r"xox[baprs]-[A-Za-z0-9-]{10,}", "a Slack token"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "a GitHub token"),
    (r"github_pat_[A-Za-z0-9_]{20,}", "a GitHub fine-grained token"),
    (r"AIza[0-9A-Za-z_-]{35}", "a Google API key"),
    (r"AKIA[0-9A-Z]{16}", "an AWS access key id"),
    (r"secret_[A-Za-z0-9]{32,}", "a Notion integration token"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "a private key"),
]
for pat, what in patterns:
    if re.search(pat, content):
        sys.stderr.write(
            f"BLOCKED: this write appears to contain {what}. Secrets live in .env "
            f"(git-ignored), never in a tracked file. Replace it with a placeholder.\n")
        raise SystemExit(2)
PYEOF
exit $?
