#!/usr/bin/env bash
# git-bundle.sh , the commit half of constitutional 6.
#
# NOT a hook. It lives here for the same reason apply-constitutional.sh does: it is an
# agent-invoked script that performs a gated write, it is called by many skills, and a
# shared script placed inside one skill would make every other skill reach into that
# skill's private folder, which is the cross-skill read ruled out on 2026-09-09.
#
# Two modes.
#   bundle "<message>" <path> [<path>...]   the MECHANISM. One bundle, one commit.
#   net    "<message>"                      the SAFETY NET, run by session-end at close.
#
# Why `bundle` stages and then commits with NO pathspec: `git commit -- <path>` takes
# the WORKING TREE for that path and not the index, so in a repo with parallel sessions
# it carries another chat's half-finished edits to the same file. Desk Mistakes log,
# 2026-09-09. This script stages the named paths, then REFUSES if anything else is
# already staged, and names what to unstage. It never silently carries another session.
#
# Push: a commit touching a path .github/CODEOWNERS holds is approved by a MERGE and never
# by a push, security-baseline section 9. The script reads every unpushed commit against
# CODEOWNERS through codeowners-match.py, puts them on a `gated/` branch (`decision/` when
# a company decision is among them) and opens the pull request. Everything else pushes to
# `main`, and a push the remote refuses moves to a `session/` branch the same way. A
# rejected push is therefore expected and not an error.
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"
# The CODEOWNERS gate below reads the commit through a Python module, and a bare
# `python3` is the Windows Store alias on some machines: resolved through the shared
# resolver, the same way every hook does it, and a gate with no interpreter stops.
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"

die() { printf 'STOP: %s\n' "$1" >&2; exit 2; }

# abort_merge: only when one is in progress. A merge git refuses to START, because an
# uncommitted or untracked file would be overwritten, leaves no MERGE_HEAD, and
# `git merge --abort` on that state fails with a fatal of its own, which under set -e ended
# this script on git's raw text: case B of the governance proof, twice on 2026-09-24.
abort_merge() {
  git rev-parse -q --verify MERGE_HEAD >/dev/null 2>&1 && git merge --abort || true
}

# failed_merge <what>: abort what started, say which of the two things happened, and let
# the caller stop. A conflict names the files in conflict. A merge that never started has
# already printed git's own line naming the files that would be overwritten, and the
# commit this run made is safe on the branch: the next run of this script pushes it.
failed_merge() {
  local conflicted
  conflicted="$(git diff --name-only --diff-filter=U)"
  abort_merge
  if [ -n "$conflicted" ]; then
    printf 'Merging %s conflicted and was ABORTED, working tree untouched. In conflict:\n%s\n' "$1" "$conflicted" >&2
  else
    printf 'Merging %s did not start: git named the files above. Commit them or set them aside, then re-run this bundle, which pushes the commit it already made.\n' "$1" >&2
  fi
}

MODE="${1:-}"; shift || true
[ -n "$MODE" ] || die "usage: git-bundle.sh bundle|net \"<message>\" [<path>...]"
MESSAGE="${1:-}"; shift || true
[ -n "$MESSAGE" ] || die "a commit message is required"

case "$MODE" in
  bundle)
    [ "$#" -gt 0 ] || die "bundle needs at least one path. Use 'net' to take everything."
    # A directory stages every dirty file under it, another session's half-finished work
    # included, and the check below lets it through because a directory IS a named path.
    # Four of the seven pull requests opened on 2026-09-22 were that. Approved as
    # 08-inbox/archive/skills/2026-10-06-bundle-refuses-a-directory.md.
    for p in "$@"; do
      if [ -d "$p" ]; then
        die "bundle names files and $p is a directory. Name the files under it that this bundle wrote."
      fi
    done
    git add -- "$@"
    # Everything staged that the caller did not name is another session's work.
    # Written with temp files rather than `mapfile`, which does not exist in bash 3.2,
    # the version macOS ships and the one this repo is developed on.
    REQ="$(mktemp)"; ALL="$(mktemp)"
    trap 'rm -f "$REQ" "$ALL"' EXIT
    git diff --cached --name-only -- "$@" | sort -u > "$REQ"
    git diff --cached --name-only          | sort -u > "$ALL"
    EXTRA="$(comm -13 "$REQ" "$ALL")"
    if [ -n "$EXTRA" ]; then
      printf 'Staged but not named by this bundle:\n%s\n\n' "$EXTRA" >&2
      printf 'Unstage it, then re-run:\n  git restore --staged %s\n' "$(printf '%s ' $EXTRA)" >&2
      die "the index holds paths this bundle did not name"
    fi
    ;;
  net)
    git add -A
    ;;
  *)
    die "unknown mode '$MODE'. Use bundle or net."
    ;;
esac

# `08-inbox/` has a pipe of its own and neither mode may race it. A proposal travels on
# a branch carrying that one file, opened by inbox-pr.sh, whose name apply-merged-proposals.sh
# looks up: inbox/{queue}-{stem}. A bundle that carries it to any other branch, main or a
# gated/ one, closes that door for good: a branch carrying a file already identical on
# main has no diff to propose, which is why the [APPROVED]-on-main fallback exists at all.
#
# Measured 2026-09-11: session 1 wrote 08-inbox/structural/2026-09-11-reindex-owed.md
# and the net carried it straight to main in the same commit as an unrelated index
# update. Held back from both modes since 2026-09-24, when the gated route below was
# added and a named proposal would otherwise have ridden a gated/ branch under the wrong
# name. The archive is excluded from the exclusion: a decided proposal is history and
# has no pipe left to race.
INBOX_STAGED="$(git diff --cached --name-only -- '08-inbox' \
                | grep -v '^08-inbox/archive/' \
                | grep -v '^08-inbox/[^/]*$' || true)"
if [ -n "$INBOX_STAGED" ]; then
  git restore --staged -- $INBOX_STAGED
  printf 'Held back from this %s, 08-inbox/ has its own pipe:\n%s\n\n' "$MODE" "$INBOX_STAGED" >&2
  # Which pipe depends on the governance profile, F4c ticket 30. With a remote the
  # proposal becomes a pull request and the merge is the approval. Without one there
  # is nothing to open, and the approval is the operator confirming the exact diff at
  # the terminal. Naming inbox-pr.sh on a local brain sends the reader to a script
  # that exits 2, which is what it did before 2026-09-19.
  if git remote get-url origin >/dev/null 2>&1; then
    printf 'Open its pull request instead:\n' >&2
    printf '  .claude/hooks/inbox-pr.sh %s\n\n' "$(printf '%s ' $INBOX_STAGED)" >&2
  else
    printf 'This brain is local, so there is no pull request to open. Apply it at the terminal,\n' >&2
    printf 'where confirming the exact diff IS the approval:\n' >&2
    printf '  .claude/hooks/apply-constitutional.sh %s\n\n' "$(printf '%s ' $INBOX_STAGED)" >&2
  fi
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"

if git diff --cached --quiet; then
  # Nothing new, and possibly something old: a commit the last run made and never pushed,
  # because its catch-up merge stopped. A second run used to print "Nothing to commit" and
  # exit 0 with that commit still on local main, so the operator read success twice while
  # nothing had left the machine: case B of the governance proof, 2026-09-24. With an
  # origin and unpushed commits on this branch, the run goes on from here and takes them
  # through the route below. With nothing unpushed, or no origin, there is nothing to do.
  if git remote get-url origin >/dev/null 2>&1 \
     && git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1 \
     && [ "$(git rev-list --count "origin/$BRANCH..HEAD")" != "0" ]; then
    printf 'Nothing new to commit. %s commit(s) on %s not yet on origin: taking them through the route.\n' \
      "$(git rev-list --count "origin/$BRANCH..HEAD")" "$BRANCH"
    SHA="$(git rev-parse --short HEAD)"
  else
    printf 'Nothing to commit. No commit made, nothing pushed.\n'
    exit 0
  fi
else
  printf 'Files in this commit:\n'
  git diff --cached --name-status
  printf '\n'
  git commit -q -m "$MESSAGE"
  SHA="$(git rev-parse --short HEAD)"
  printf 'Committed %s\n' "$SHA"
fi

# NO REMOTE is the local-solo profile of F4c ticket 30, not an error. Everything below
# this line talks to `origin`, and without one the script used to run all of it anyway:
# on 2026-09-19 a probe on a clone with the remote removed committed correctly, printed
# "Opening session/... instead, working tree untouched" about a branch it could not
# create, then exited 128 with git's raw "Could not read from remote repository". Both
# modes did it. A caller reading the exit code saw a successful commit as a failure.
# The commit is already made when this runs, so the work is safe either way: what
# changes is that the operator is told the local route instead of a remote error.
if ! git remote get-url origin >/dev/null 2>&1; then
  printf 'No origin remote: this brain is local. The commit is on %s at %s.\n' "$BRANCH" "$SHA"
  printf 'Nothing is pushed and nothing is backed up off this machine.\n'
  printf 'Adding a remote later is configuration, never a migration: the history moves with it.\n'
  exit 0
fi

# open_branch_of_this_clone <prefix>...: ONE open branch per clone and per kind. A new
# branch cut from HEAD carried every earlier bundle the remote had refused and nobody had
# merged yet, so each pull request stacked the ones before it: measured 2026-09-15 on the
# second operator's machine, three pull requests with 3, 5 and 6 commits, the last one
# containing the other two. Rebuilding each bundle alone on origin/main was tried and
# refused the same day in a scratch remote: a log line placed beside an unmerged one does
# not apply by itself, and a rebuilt commit merged upstream conflicts with the original
# the next time the same line moves. So a branch still open on the remote whose own
# commits this clone already holds is the earlier bundle's branch, and this bundle joins
# it. Merge commits are ignored in that test because pr-sync-merge adds one when it
# brings main in. Prints the branch name without `origin/`, or nothing.
open_branch_of_this_clone() {
  local prefix ref refs=""
  for prefix in "$@"; do refs="$refs refs/remotes/origin/$prefix/"; done
  for ref in $(git for-each-ref --format='%(refname:short)' $refs); do
    git merge-base --is-ancestor "$ref" "origin/$BRANCH" 2>/dev/null && continue
    if [ -z "$(git rev-list --no-merges "$ref" --not HEAD "origin/$BRANCH" 2>/dev/null)" ]; then
      printf '%s' "${ref#origin/}"
      return 0
    fi
  done
}

# join_open_branch <topic>: pr-sync-merge may have brought main into the open branch.
# Taking that merge commit is what lets the push fast-forward, and its content is main
# plus commits this clone already has. A failed merge leaves MERGE_HEAD and markers in a
# tree every open chat shares, so it is aborted and named, never walked past.
join_open_branch() {
  if ! git merge-base --is-ancestor "origin/$1" HEAD; then
    if ! git merge --no-edit -q "origin/$1"; then
      failed_merge "the open $1"
      die "the commit is safe at $SHA and not pushed."
    fi
  fi
}

# pr_title, pr_body auto|gated and pr_label <branch>: the title, the description and the
# label .claude/hooks/pr-body.sh writes for everything this clone holds beyond
# origin/main, in the format the GitHub page and the Slack message share.
# rewrite_pr_body <branch> <mode> writes the description again after a push to a branch
# whose pull request is already open, so the pages it names are the pages the pull
# request carries and not only those of the first bundle, and a gated one gets its label.
# None of them fails the bundle: the commit is pushed by then, and a stale description or
# a missing label is the only cost.
PR_TOOL="$REPO_ROOT/.claude/hooks/pr-body.sh"
pr_title() { bash "$PR_TOOL" title origin/main HEAD; }
pr_body() { PR_GATED="${GATED_FILES:-}" bash "$PR_TOOL" body origin/main HEAD "$1"; }
pr_label() { bash "$PR_TOOL" label "$1"; }
rewrite_pr_body() {
  command -v gh >/dev/null 2>&1 || return 0
  gh pr edit "$1" --body "$(pr_body "$2")" >/dev/null 2>&1 || true
  [ "$2" != "gated" ] || pr_label "$1"
}

# merge_origin_first: bring origin/$BRANCH in with ORIGIN as the merge's first parent.
# `git merge` makes the local line the first parent, so every commit this clone had put
# through a pull request reappeared on main's first-parent walk the moment the next
# catch-up merge was pushed, and brain-lint check 33 read them as pushed: measured
# 2026-09-24 in the scratch prover, two gated commits reported after a clean merge. The
# merge runs as usual, then the commit is rebuilt from the same tree with the parents
# swapped and the branch ref moved onto it. Index and working tree already hold that
# tree, so nothing on disk moves. A fast-forward has nothing to swap. On a conflict it
# returns non-zero with the merge still in progress, for the caller to abort and name.
merge_origin_first() {
  local before merged origin_sha new
  before="$(git rev-parse HEAD)"
  origin_sha="$(git rev-parse "origin/$BRANCH")"
  git merge --no-edit -q "origin/$BRANCH" || return 1
  merged="$(git rev-parse HEAD)"
  [ "$merged" = "$before" ] && return 0
  git rev-parse -q --verify "$merged^2" >/dev/null 2>&1 || return 0
  new="$(git commit-tree "$merged^{tree}" -p "$origin_sha" -p "$before" \
         -m "Merge origin/$BRANCH into this clone's line, origin first")"
  git update-ref "refs/heads/$BRANCH" "$new" "$merged"
}

# The gate of security-baseline section 9, read BEFORE the push and not after a refusal.
# A commit touching a path .github/CODEOWNERS holds is approved by a merge, never by a
# push: the code owner reviews the pull request, and an organisation admin merges their
# own with the bypass. Until 2026-09-24 this script routed only a company decision to a
# branch, and because the operator's push to main succeeds with enforce_admins off,
# twenty commits touching foundations, doors, memory and the wiki context reached main
# by push that month, the last one deleting a foundations folder. The script's silence
# read as the gate's consent. codeowners-match.py is the one reader of the CODEOWNERS
# file, and brain-lint check 33 reads the same module after the fact.
#
# It reads every UNPUSHED commit and not only HEAD. The decision route of 2026-09-17
# read HEAD alone, so the next ordinary bundle carried the unmerged decision to main
# inside its own push: 56404da, the decision of 2026-09-23, sits on main's first parent
# with its pull request 92 merged after it. While a gated pull request is open, every
# later bundle joins it, and main receives them all in the one merge.
git fetch -q origin 2>/dev/null || true
UNPUSHED="HEAD"
git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1 && UNPUSHED="origin/$BRANCH..HEAD"
# GATE: fails CLOSED. A commit that cannot be read against CODEOWNERS is not pushed.
[ -n "$PY" ] || die "the CODEOWNERS gate needs Python and none was found. Nothing is pushed, the commit is safe at $SHA."
GATED_FILES="$(git log --format= --name-only "$UNPUSHED" | grep . | sort -u \
               | "$PY" "$REPO_ROOT/.claude/hooks/codeowners-match.py" || true)"
if [ -n "$GATED_FILES" ] && [ "$BRANCH" = "main" ]; then
  TITLE="$(printf '%s' "$MESSAGE" | head -1)"
  SLUG="$(printf '%s' "$TITLE" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | cut -c1-40 | sed 's/-*$//')"
  # A company decision keeps the branch name its readers know, decision/{slug}: the
  # merged history spells it and so does the inbox door. The folder's own index,
  # template and door are machinery, not decisions.
  DECISION_FILES="$(printf '%s\n' "$GATED_FILES" | grep '^07-memory/decisions/' \
                    | grep -v -e '/index\.md$' -e '/_TEMPLATE\.md$' -e '/README\.md$' || true)"
  if [ -n "$DECISION_FILES" ]; then
    DSLUG="$(printf '%s' "$DECISION_FILES" | head -1 | xargs basename | sed 's/\.md$//' | cut -c1-50)"
    TOPIC="decision/${DSLUG:-$(date +%F)}"
    WHY="a company decision"
  else
    TOPIC="gated/$(date +%F)-${SLUG:-bundle}"
    WHY="a path .github/CODEOWNERS holds"
  fi
  printf 'The unpushed commits carry %s:\n%s\n\n' "$WHY" "$GATED_FILES"
  OPEN="$(open_branch_of_this_clone gated decision)"
  if [ -n "$OPEN" ]; then
    TOPIC="$OPEN"
    join_open_branch "$TOPIC"
    printf 'Adding %s to the pull request already open on %s, working tree untouched.\n' "$SHA" "$TOPIC"
    git push -q origin "HEAD:refs/heads/$TOPIC" || die "the push to $TOPIC failed. The commit is safe at $SHA."
    rewrite_pr_body "$TOPIC" gated
    printf 'Local main stays ahead of origin/main until that merge, which is the true state.\n'
    exit 0
  fi
  printf 'It goes on %s and the merge is the approval, never a push to main.\n' "$TOPIC"
  git push -q origin "HEAD:refs/heads/$TOPIC" || die "the push to $TOPIC failed. The commit is safe at $SHA."
  if command -v gh >/dev/null 2>&1; then
    if gh pr create --base main --head "$TOPIC" --title "$(pr_title)" --body "$(pr_body gated)"; then
      pr_label "$TOPIC"
    else
      printf 'Branch pushed, gh could not open its pull request. pr-sync-merge on GitHub opens it: %s\n' "$TOPIC"
    fi
  else
    printf 'Branch pushed, gh is not installed. pr-sync-merge on GitHub opens its pull request: %s\n' "$TOPIC"
  fi
  printf 'Local main sits ahead of origin/main until that merge, which is the true state.\n'
  exit 0
fi

# Catch up BEFORE pushing, and not only after the remote has refused. The reactive path
# further down runs once a push has already been rejected, which means an hour of work,
# or a week of it in a chat left open, happened on top of a tree a second operator had
# already moved. `fetch` never touches the working tree, so it is safe with several
# chats holding dirty files. F4c ticket 21, 2026-09-10.
if git fetch -q origin 2>/dev/null && git rev-parse --verify -q "origin/$BRANCH" >/dev/null 2>&1; then
  BEHIND="$(git rev-list --count "HEAD..origin/$BRANCH")"
  if [ "$BEHIND" != "0" ]; then
    printf 'origin/%s is %s commit(s) ahead. Merging before the push.\n' "$BRANCH" "$BEHIND"
    if ! merge_origin_first; then
      failed_merge "origin/$BRANCH"
      die "the commit is safe at $SHA and not pushed."
    fi
    printf 'Merged origin/%s.\n' "$BRANCH"
  fi
fi

# Push with an EXPLICIT refspec. A bare `git push` needs an upstream, and a branch with
# none fails with "no upstream branch", which is a local configuration gap and not a
# remote decision. On 2026-09-09 local `main` had no upstream, every bundle fell through
# to the branch fallback, and the script announced "refused by branch protection" on all
# five of them. The account was an organisation admin, `enforce_admins` was false and the
# push would have succeeded. A script that names a cause it did not observe teaches the
# reader something false, and this one did it five times in one session.
PUSH_LOG="$(mktemp)"
if git push -q origin "HEAD:refs/heads/$BRANCH" 2>"$PUSH_LOG"; then
  git branch -q --set-upstream-to="origin/$BRANCH" "$BRANCH" >/dev/null 2>&1 || true
  printf 'Pushed to %s\n' "$BRANCH"
  rm -f "$PUSH_LOG"
  exit 0
fi

# The remote refused it. Report WHAT IT SAID and never a guess at why.
REMOTE_SAID="$(cat "$PUSH_LOG")"
rm -f "$PUSH_LOG"
printf 'The remote refused the push to %s. It said:\n%s\n\n' "$BRANCH" "$REMOTE_SAID" >&2

# A non-fast-forward is not a gate, it is somebody else having pushed first, and the
# answer is to catch up rather than to open a pull request. On 2026-09-10 Pietro merged
# pull request 1 on GitHub, local `main` fell one merge behind, and the fallback opened
# pull request 7 for a commit that needed a `git merge` and nothing else.
case "$REMOTE_SAID" in
  *"fetch first"*|*"non-fast-forward"*|*"Updates were rejected"*)
    printf 'That is a non-fast-forward: the remote moved. Catching up and retrying once.\n' >&2
    git fetch -q origin
    # A failed merge leaves MERGE_HEAD, a conflicted index and `<<<<<<<` markers in the
    # files, and the working tree in this repo belongs to every chat open at once.
    # Reproduced 2026-09-10 in a scratch repository: the merge exits non-zero, the old
    # `&&` chain short-circuited, and the script walked on to open a pull request while
    # the tree sat mid-merge with nothing saying so. Abort and name the files.
    if merge_origin_first; then
      if git push -q origin "HEAD:refs/heads/$BRANCH" 2>/dev/null; then
        printf 'Merged origin/%s and pushed.\n' "$BRANCH"
        exit 0
      fi
      printf 'Merged origin/%s and the push was still refused. Falling through.\n' "$BRANCH" >&2
    else
      failed_merge "origin/$BRANCH"
      die "the commit is safe at $SHA and not pushed."
    fi
    ;;
esac

if [ "$BRANCH" != "main" ]; then
  die "push to $BRANCH refused, and this is not main, so there is no fallback to take."
fi

# The fallback NEVER moves the branch and NEVER touches the working tree. An earlier
# version created the topic branch, reset main one commit back with a hard reset, and
# checked the topic out. A hard reset discards UNSTAGED modifications, and in a repo where
# six chats run at once those modifications belong to the other five: on 2026-09-09 it
# destroyed uncommitted work in seven files across two parallel sessions, four recovered
# from `.claude/telemetry/backups/` and the editor local history, three not. The commit already
# exists on this branch, so all the fallback owes is a second ref pointing at it and a
# pull request. Local `main` sitting ahead of `origin/main` is the true statement of what
# happened, and it fast-forwards cleanly the moment the pull request merges.
SLUG="$(printf '%s' "$MESSAGE" | head -1 | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | cut -c1-40 | sed 's/-*$//')"
TOPIC="session/$(date +%F)-${SLUG:-bundle}"
# ONE open session branch per clone, the reason in open_branch_of_this_clone above.
EXISTING="$(open_branch_of_this_clone session)"
if [ -n "$EXISTING" ]; then
  TOPIC="$EXISTING"
  join_open_branch "$TOPIC"
  printf 'Adding %s to the pull request already open on %s, working tree untouched.\n' "$SHA" "$TOPIC"
  git push -q origin "HEAD:refs/heads/$TOPIC"
  rewrite_pr_body "$TOPIC" auto
  exit 0
fi
printf 'Opening %s at %s instead, working tree untouched.\n' "$TOPIC" "$SHA"
git push -q origin "HEAD:refs/heads/$TOPIC"
if command -v gh >/dev/null 2>&1; then
  gh pr create --base main --head "$TOPIC" --title "$(pr_title)" --body "$(pr_body auto)" \
    || printf 'Branch pushed, gh could not open its pull request. pr-sync-merge on GitHub opens it: %s\n' "$TOPIC"
else
  printf 'Branch pushed, gh is not installed. pr-sync-merge on GitHub opens its pull request: %s\n' "$TOPIC"
fi
