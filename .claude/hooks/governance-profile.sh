#!/usr/bin/env bash
# governance-profile.sh , which of the three profiles this brain is in, read from the
# repository rather than from a file somebody has to keep true.
#
# F4c ticket 30 names three profiles. Each one is already visible in the repository, so
# a declared profile would be a second statement that can disagree with the first:
#
#   local solo          no remote
#   remote solo         a remote, no required reviewer
#   governed multiplayer a remote and CODEOWNERS
#
# The filesystem, the knowledge model, the lint and the local safety hooks are identical
# in all three. What changes is where a gated change gets its approval, and that is the
# one thing every caller here wants to know.
#
#   .claude/hooks/governance-profile.sh          prints the slug
#   .claude/hooks/governance-profile.sh --route  prints the approval route in one line
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

if ! git remote get-url origin >/dev/null 2>&1; then
  PROFILE="local-solo"
  ROUTE=".claude/hooks/apply-constitutional.sh <proposal>, and confirming the exact diff at the terminal is the approval"
elif [ -f .github/CODEOWNERS ]; then
  PROFILE="governed-multiplayer"
  ROUTE=".claude/hooks/inbox-pr.sh <proposal>, and the code owner merging the pull request is the approval"
else
  PROFILE="remote-solo"
  # A pull request approves a change only where a reviewer is REQUIRED. With no
  # CODEOWNERS and no branch protection, opening one and merging it yourself adds a
  # step and changes nothing about who said yes. Written this way on 2026-09-19 after
  # the earlier version sent a proposal on this repository through a pull request
  # nobody but its author could merge.
  ROUTE=".claude/hooks/apply-constitutional.sh <proposal>, and confirming the exact diff at the terminal is the approval. A pull request here is a record of the change, never an approval of it"
fi

if [ "${1:-}" = "--route" ]; then
  printf '%s\n' "$ROUTE"
else
  printf '%s\n' "$PROFILE"
fi
