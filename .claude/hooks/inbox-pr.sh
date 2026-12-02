#!/usr/bin/env bash
# inbox-pr.sh , a proposal written into 08-inbox/ opens its own pull request.
#
# The pull request is the PIPE and disappears when it closes, the inbox file is the
# REASONING and survives as a document. So the branch carries ONLY that one file, and a
# client never holds a commit that touches `01-foundations/`.
#
# WHO CALLS IT is read from the DESTINATION and never from a list of skills. Any skill
# whose declared `outcome` lands in `08-inbox/` routes its write through here. That is
# the same rule update/memory already states for the four memory homes, and it is there
# because a list of callers goes stale the day a fourth writer exists. Today the writers
# are `sift`, `ingest` and `brain-lint`.
#
# It never checks out a branch, never touches HEAD, never touches the index and never
# touches the working tree. The commit is built with plumbing from the current HEAD tree
# plus one blob, so a parallel session working in the same clone sees nothing move.
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

die() { printf 'STOP: %s\n' "$1" >&2; exit 2; }

FILE="${1:-}"
[ -n "$FILE" ] || die "usage: inbox-pr.sh 08-inbox/{queue}/{file}.md"
[ -f "$FILE" ] || die "no such file: $FILE"

REL="$(git ls-files --full-name --others --cached -- "$FILE" | head -1)"
[ -n "$REL" ] || REL="${FILE#./}"
case "$REL" in
  08-inbox/*) : ;;
  *) die "inbox-pr.sh takes a file under 08-inbox/. Got: $REL" ;;
esac

QUEUE="$(printf '%s' "$REL" | cut -d/ -f2)"
STEM="$(basename "$REL" .md)"
BRANCH="inbox/${QUEUE}-${STEM}"
SUBJECT="inbox(${QUEUE}): ${STEM}"

git remote get-url origin >/dev/null 2>&1 || die "no origin remote. Nothing to open a pull request against."

# The base is the REMOTE base branch and never local HEAD. A local main a few commits
# ahead of origin/main would put another session's work into a pull request that is
# supposed to carry one file.
git fetch -q origin main 2>/dev/null || true
BASE="$(git rev-parse origin/main 2>/dev/null || git rev-parse HEAD)"
BLOB="$(git hash-object -w "$FILE")"
TMPIDX="$(mktemp)"
trap 'rm -f "$TMPIDX"' EXIT
GIT_INDEX_FILE="$TMPIDX" git read-tree "$BASE"
GIT_INDEX_FILE="$TMPIDX" git update-index --add --cacheinfo "100644,$BLOB,$REL"
TREE="$(GIT_INDEX_FILE="$TMPIDX" git write-tree)"

if [ "$TREE" = "$(git rev-parse "$BASE^{tree}")" ]; then
  # A branch carrying a file already identical on `origin/main` has no diff, so there is
  # no pull request to open and there never will be. The approval for this one travels by
  # the other signal instead.
  printf 'This file is already on origin/main unchanged, so it has no diff to propose.\n'
  printf 'Approve it by changing [PROPOSED] to [APPROVED] in the file on main.\n'
  printf '.claude/hooks/apply-merged-proposals.sh then applies it.\n'
  exit 0
fi

COMMIT="$(git commit-tree "$TREE" -p "$BASE" -m "$SUBJECT")"
printf 'Built %s carrying one file: %s\n' "$(git rev-parse --short "$COMMIT")" "$REL"

git push -q origin "$COMMIT:refs/heads/$BRANCH" --force-with-lease 2>/dev/null \
  || git push -q origin "$COMMIT:refs/heads/$BRANCH" \
  || die "push of $BRANCH refused. Read the remote error above."
printf 'Pushed %s\n' "$BRANCH"

command -v gh >/dev/null 2>&1 || {
  printf 'gh is not installed. Open the pull request by hand from %s\n' "$BRANCH"
  exit 0
}

# The body is written by pr-body.sh, in the format the GitHub page and the Slack message
# share, and carries what the approver needs on top of it: the gap the proposal closes,
# and what the merge sets off for its queue. The proposal file is listed under the new
# pages, so the first line does not name it twice.
GAP="$(awk '/^## The gap/{f=1; next} /^## /{f=0} f' "$FILE" | sed '/^[[:space:]]*$/d' | head -c 1500)"
AFTER="After the merge, the next session open lists it as TO APPLY and a session applies it."
[ "$QUEUE" = "policy" ] && AFTER="After the merge, apply-merged-proposals.sh applies it at the next session open, nothing to type."
PR_TOOL="$REPO_ROOT/.claude/hooks/pr-body.sh"
BODY="$(PR_NOTE="${GAP:+**The gap it closes**: ${GAP}

}${AFTER}" bash "$PR_TOOL" body "$BASE" "$COMMIT" gated)"

if gh pr view "$BRANCH" >/dev/null 2>&1; then
  printf 'A pull request for %s already exists, the branch was updated.\n' "$BRANCH"
  gh pr edit "$BRANCH" --body "$BODY" >/dev/null 2>&1 || true
  PR_URL="$(gh pr view "$BRANCH" --json url --jq .url 2>/dev/null || true)"
  ACTION="updated"
else
  gh pr create --base main --head "$BRANCH" --title "$(bash "$PR_TOOL" title "$BASE" "$COMMIT")" --body "$BODY"
  PR_URL="$(gh pr view "$BRANCH" --json url --jq .url 2>/dev/null || true)"
  ACTION="opened"
fi
bash "$PR_TOOL" label "$BRANCH"

# Slack: nothing is printed and nothing is posted from here. `{{channel}}` is subscribed
# to this repository's pull requests through the GitHub app, so the pull request just
# opened posts itself, with no caller to remember it and no approval in front of it.
# This is the one Slack flow outside slack.
printf 'pr: %s (%s)\n' "${PR_URL:-none, gh did not return a url}" "$ACTION"
