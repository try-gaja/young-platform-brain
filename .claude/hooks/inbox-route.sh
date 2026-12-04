#!/usr/bin/env bash
# inbox-route.sh , PostToolUse on Write|Edit: a proposal written into 08-inbox/ opens
# its own pull request, without anybody having to remember.
#
# WHY A HOOK AND NOT A RULE. With the rule in 08-inbox/CLAUDE.md and inbox-pr.sh built
# and proven by hand, proposals still reach main inside ordinary commits, from more than
# one chat. A mechanism proved by running it once by hand is not a mechanism that runs.
# Constitutional 9: if a rule can be a script, it is one.
#
# WHY PostToolUse AND NOT PreToolUse. Pre fires before the write, so there is no file to
# propose yet. Post fires after, and inbox-pr.sh reads the WORKING TREE with
# `git hash-object -w`, so the file does not need to be committed first.
#
# IT FAILS OPEN, ALWAYS. The write has already happened when this runs, so a missing gh,
# a missing remote or a network that is down must never look like a failure of the write.
# It prints what it could not do and exits 0.
#
# WHAT IT DOES NOT COVER, stated rather than discovered later: a file written through a
# shell command instead of the Write or Edit tool fires no PostToolUse hook at all. That
# is the same blind spot telemetry.sh has: a session whose writes go through python
# inside Bash leaves none of them witnessed. `inbox-routed`, check 27 in brain-lint, is
# the net underneath: it reads the commit that ADDED each live proposal and asks whether
# it was a merge.
set -euo pipefail

export HOOK_INPUT="$(cat)"
ROOT="${CLAUDE_PROJECT_DIR:-$(pwd)}"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

REL="$(
  "$PY" - <<'PY' 2>/dev/null || true
import os, json, pathlib
try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
path = (data.get("tool_input") or {}).get("file_path", "")
if not path or not path.endswith(".md"):
    raise SystemExit(0)
try:
    rel = pathlib.Path(path).resolve().relative_to(root).as_posix()
except Exception:
    raise SystemExit(0)
parts = rel.split("/")
# a live proposal only: inside a queue, not the archive, not a door file at the root
if len(parts) < 3 or parts[0] != "08-inbox" or parts[1] == "archive":
    raise SystemExit(0)
print(rel)
PY
)"

[ -n "$REL" ] || exit 0
[ -f "$ROOT/$REL" ] || exit 0

# A decided proposal owes the ARCHIVE and not a pull request. Reading the marker here is
# what stops the hook opening a branch for something already answered.
if head -c 4000 "$ROOT/$REL" | grep -q '\[APPLIED\]\|\[REJECTED\]'; then
  printf 'inbox-route: %s is marked decided, so it owes 08-inbox/archive/ and not a pull request.\n' "$REL"
  exit 0
fi

# What the pipe did reaches the PERSON and not only the transcript. A PostToolUse hook's
# plain stdout is not shown in the chat, so a second operator's Write opens the pull
# request and their chat shows nothing. The run of inbox-pr.sh is captured, and the one
# line that matters, the `pr:` line, goes back as `systemMessage`, which the harness
# shows to the person, with the whole output as `additionalContext` for the model and
# for the Codex adapter.
OUT="inbox-route: $REL is a live proposal, opening its pull request.
$("$ROOT/.claude/hooks/inbox-pr.sh" "$REL" 2>&1)" && STATUS=0 || STATUS=$?
if [ "$STATUS" -ne 0 ]; then
  OUT="$OUT
inbox-route: inbox-pr.sh could not finish. The write stands and nothing is lost.
inbox-route: open it by hand with  .claude/hooks/inbox-pr.sh $REL"
fi
LINE="$(printf '%s\n' "$OUT" | grep -E '^(pr: |This file is already on origin/main|Pushed |inbox-route: inbox-pr.sh could not finish)' | tail -1 || true)"
[ -n "$LINE" ] || LINE="$(printf '%s\n' "$OUT" | tail -1)"
OUT="$OUT" LINE="inbox-route: $REL. $LINE" "$PY" - <<'PY'
import json, os
print(json.dumps({"systemMessage": os.environ["LINE"],
                  "hookSpecificOutput": {"hookEventName": "PostToolUse",
                                         "additionalContext": os.environ["OUT"]}}))
PY
exit 0
