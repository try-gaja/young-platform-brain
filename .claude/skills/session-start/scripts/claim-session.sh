#!/usr/bin/env bash
# claim-session.sh <workstream>
# Claims the next session number in today's day journal, atomically.
# Prints the number claimed on stdout. Exits 2 with a reason on failure.
set -euo pipefail

WORKSTREAM="${1:?usage: claim-session.sh <workstream>}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"

OPERATOR="$(cat "$ROOT/.operator" 2>/dev/null || true)"
[ -n "$OPERATOR" ] || { echo "claim-session: .operator missing, ask who is working" >&2; exit 2; }

DAY="$(date +%F)"
# Month folder, not flat. A flat folder of one journal per day becomes unreadable
# within a quarter; the call summaries already use this shape.
MONTH="${DAY%-*}"
JOURNAL="$ROOT/12-workspace/04-memory/sessions/$MONTH/$DAY.md"
mkdir -p "$(dirname "$JOURNAL")"
LOCK="$JOURNAL.lock"

# mkdir is atomic everywhere and flock does not exist on macOS.
for _ in $(seq 1 50); do
  mkdir "$LOCK" 2>/dev/null && break
  sleep 0.1
done
[ -d "$LOCK" ] || { echo "claim-session: lock busy on $JOURNAL" >&2; exit 2; }
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

[ -f "$JOURNAL" ] || { echo "claim-session: $JOURNAL absent, session-start creates it first" >&2; exit 2; }

N=$(( $(grep -c '^## Session ' "$JOURNAL" || true) + 1 ))

cat >> "$JOURNAL" <<EOF

## Session $N, $(date +%H:%M), $WORKSTREAM

**Status:** open
**Scope:** [session-start]
**Opened:** [session-start]
**Done:** [session-end]
**Decisions:** [session-end]
**Carries:** [session-end]
**SOP candidate:** [session-end]
EOF

# The counter is DERIVED from the headings, never incremented from what was read.
# Written through a temporary file rather than an in-place flag: the in-place flag takes
# a different form on macOS and on Linux or Git Bash, and the wrong form leaves the
# counter stale while the block is still appended. The lock above makes a fixed name safe.
if grep -q '^sessions: ' "$JOURNAL"; then
  sed "s/^sessions: .*/sessions: $N/" "$JOURNAL" > "$JOURNAL.tmp" && mv "$JOURNAL.tmp" "$JOURNAL"
fi

echo "$N"
