#!/usr/bin/env bash
# SessionStart: resolves which desk this machine works from and says so.
# The repo is identical for everyone; identity is said by the machine, never committed.
ROOT="${CLAUDE_PROJECT_DIR:-.}"
if [ -f "$ROOT/.operator" ]; then
  OP="$(tr -d '[:space:]' < "$ROOT/.operator")"
  echo "Operator: $OP , desk at 12-workspace/ (read USER.md before working)."
else
  echo "NO .operator FILE. This machine has not been set up: open QUICKSTART.md and run part B with the operator, starting from B1. Never guess a desk."
fi
exit 0
