#!/usr/bin/env bash
# close-session.sh <workstream> <body-file> [YYYY-MM-DD]
# Fills the four close fields of the block whose heading carries <workstream>, then
# flips its Status to closed. Prints the block number. Exits 2 with a reason on failure.
#
# It exists because claim-session.sh owned the NUMBER and nothing owned the BODY.
# A close written by hand can land in a block belonging to another chat, or in one
# that was never claimed at all. Constitutional 9: a rule a script can enforce is a
# script.
#
# <body-file> holds the fields verbatim, starting at `**Done:**` and running to the
# end of the block. Scope and Opened are never touched: they belong
# to the session that opened the block.
set -euo pipefail

WORKSTREAM="${1:?usage: close-session.sh <workstream> <body-file> [YYYY-MM-DD]}"
BODY="${2:?usage: close-session.sh <workstream> <body-file> [YYYY-MM-DD]}"
DAY="${3:-$(date +%F)}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"

# Python through the shared resolver: a bare `python3` is the Windows Store alias on
# some machines. A close that cannot run refuses with exit 2, like every other refusal.
. "$ROOT/.claude/hooks/_python.sh"
[ -n "$PY" ] || { brain_python_missing; exit 2; }

[ -f "$BODY" ] || { echo "close-session: body file $BODY not found" >&2; exit 2; }

OPERATOR="$(cat "$ROOT/.operator" 2>/dev/null || true)"
[ -n "$OPERATOR" ] || { echo "close-session: .operator missing, ask who is working" >&2; exit 2; }

JOURNAL="$ROOT/12-workspace/04-memory/sessions/${DAY%-*}/$DAY.md"
[ -f "$JOURNAL" ] || { echo "close-session: $JOURNAL absent, nothing to close" >&2; exit 2; }
LOCK="$JOURNAL.lock"

# mkdir is atomic everywhere and flock does not exist on macOS. Same lock the claim takes.
for _ in $(seq 1 50); do
  mkdir "$LOCK" 2>/dev/null && break
  sleep 0.1
done
[ -d "$LOCK" ] || { echo "close-session: lock busy on $JOURNAL" >&2; exit 2; }
trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT

"$PY" - "$JOURNAL" "$WORKSTREAM" "$BODY" <<'PY'
import re, sys

journal, workstream, bodyfile = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(journal, encoding="utf-8").read().split("\n")

heads = [(i, l) for i, l in enumerate(lines) if l.startswith("## Session ")]
mine = [(i, l) for i, l in heads if l.rstrip().endswith(", " + workstream)]

if not mine:
    sys.exit("close-session: no block carries workstream '%s'. Run claim-session.sh first, "
             "and never hand-write a block." % workstream)
if len(mine) > 1:
    sys.exit("close-session: %d blocks carry workstream '%s'. Ambiguous, resolve by hand."
             % (len(mine), workstream))

start, head = mine[0]
number = re.match(r"## Session (\d+),", head).group(1)

# The block runs to the next heading of any level, or to the end of the file.
end = len(lines)
for i in range(start + 1, len(lines)):
    if lines[i].startswith("## "):
        end = i
        break
block = lines[start:end]

if any(l.strip() == "**Status:** closed" for l in block):
    sys.exit("close-session: block %s '%s' is already closed. A close never overwrites a close."
             % (number, workstream))

done = [i for i, l in enumerate(block) if l.startswith("**Done:**")]
if not done:
    sys.exit("close-session: block %s has no **Done:** field to fill." % number)

body = open(bodyfile, encoding="utf-8").read().rstrip("\n").split("\n")
if not body[0].startswith("**Done:**"):
    sys.exit("close-session: the body file must start at '**Done:**'.")

# Everything from **Done:** to the end of the block is replaced. Scope and Opened,
# which sit above it, are the opening session's and are never touched.
new_block = block[:done[0]] + body
new_block = [("**Status:** closed" if l.strip() == "**Status:** open" else l) for l in new_block]

open(journal, "w", encoding="utf-8", newline="\n").write("\n".join(lines[:start] + new_block + [""] + lines[end:]))
print(number)
PY
