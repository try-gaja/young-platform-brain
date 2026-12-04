#!/usr/bin/env bash
# Constitutional gate (PreToolUse on Write|Edit).
#
# The rule exists in prose in two places, CLAUDE.md constitutional 8 and
# security-baseline section 9, and prose alone lets an agent edit constitutional
# files many times in one session, each time on a theme the operator approved
# rather than on the change itself. A rule nothing checks is a rule that drifts.
# Constitutional 9: deterministic work is code, not prompt discipline.
#
# What it blocks: the root CLAUDE.md and everything in .claude/rules/.
# Nested CLAUDE.md files are Structural tier, not Constitutional, and pass.
#
# There is no unlock the agent can reach. BRAIN_CONSTITUTIONAL_UNLOCK is read
# from the environment of the process running the hooks, which an agent's own
# shell calls cannot alter: a subshell dies with its export. The operator sets it
# in their shell if they ever want direct edits for a session.
#
# The human path is not blocked at all: apply-constitutional.sh runs from a
# terminal and never passes through a PreToolUse hook.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# GATE: fails CLOSED. A write that cannot be inspected is refused, because a gate
# that waves writes through when its interpreter is missing is the silent failure
# this resolver exists to end.
[ -n "$PY" ] || { brain_python_missing; echo "BLOCKED: the gate could not run." >&2; exit 2; }

"$PY" - << 'PYEOF'
import json, os, pathlib, sys

try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)

root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
path = (data.get("tool_input") or {}).get("file_path", "")
if not path:
    raise SystemExit(0)
try:
    rel = pathlib.Path(path).resolve().relative_to(root).as_posix()
except Exception:
    raise SystemExit(0)

# The baseline of `constitutional-intact` is protected with the tier it records.
# An agent able to edit both a rule and the file that remembers its hash would defeat
# the tripwire in one turn, so the record is written only by apply-constitutional.sh.
constitutional = (rel == "CLAUDE.md" or rel.startswith(".claude/rules/")
                  or rel == ".claude/constitutional-baseline.txt")
if not constitutional:
    raise SystemExit(0)

if os.environ.get("BRAIN_CONSTITUTIONAL_UNLOCK", "") == rel:
    sys.stderr.write(f"NOTE: constitutional gate unlocked for {rel} by the environment.\n")
    raise SystemExit(0)

sys.stderr.write(
    f"BLOCKED: {rel} is CONSTITUTIONAL tier. An agent never edits it directly,\n"
    f"however clearly the change was discussed.\n"
    f"\n"
    f"The two approved routes:\n"
    f"  1. The operator is in the conversation: propose the exact diff IN CHAT and wait\n"
    f"     for an ok on THAT diff. Only THEN write the full new text to 08-inbox/policy/\n"
    f"     and ask them to run: .claude/hooks/apply-constitutional.sh <proposal-file>\n"
    f"     The way this gets skipped is not refusal, it is speed: the agent goes straight\n"
    f"     to the proposal file because the change was already discussed at length, and\n"
    f"     the operator first meets it as hundreds of lines of generated markdown instead\n"
    f"     of as a diff they can answer. Discussing the THEME is not seeing the DIFF.\n"
    f"  2. The operator is not available, or the change comes out of a processed meeting:\n"
    f"     file it in 08-inbox/policy/ as a typed [PROPOSED] row and stop there.\n"
    f"\n"
    f"Approving a topic, a block of work, or saying 'trust you' is NOT approval of an\n"
    f"edit nobody has seen. Structural tier (skills, taxonomy, templates, hooks) needs a\n"
    f"chat discussion but not this gate; Working tier (desks, journals, todos) is free.\n")
raise SystemExit(2)
PYEOF
exit $?
