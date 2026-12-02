#!/usr/bin/env bash
# pr-body.sh, the one writer of how a pull request presents itself: its title, its
# description and its label.
#
# All three are read twice: on GitHub, and in the Slack channel subscribed to this
# repository through the GitHub app, which copies the title and the description into its
# message. So the title is short enough to scan in a list, the description opens with what
# the reader has to do and then names the pages the change adds, removes and edits, and a
# pull request waiting for an approval carries one red label, the only state a reader of
# the list has to act on. git-bundle.sh and inbox-pr.sh both go through here, so a change
# to the format is made once.
#
#   pr-body.sh title <base> <head>              the newest commit's subject, shortened
#   pr-body.sh body  <base> <head> auto|gated   the description
#   pr-body.sh label <pull request>             marks it as waiting for the Brain Manager
#
#   auto     the change touches no path .github/CODEOWNERS holds
#   gated    it does, and merging is the Brain Manager's approval
#   PR_GATED optional, the held paths, one per line, named in the first line
#   PR_NOTE  optional, a paragraph printed under the first line
#   GH_REPO  read by gh when the caller runs outside a clone, as a workflow does
#
# Written for bash 3.2, the version macOS ships.

set -u
USAGE="usage: pr-body.sh title <base> <head> | body <base> <head> auto|gated | label <pull request>"
CMD="${1:?$USAGE}"; shift

LABEL="needs-approval"
TITLE_MAX=90

count() { printf '%s\n' "$1" | grep -c .; }

# subject <base> <head>: the newest commit the range ADDS, never the catch-up merge
# git-bundle.sh makes before it pushes, which titled pull request 94 `Merge
# remote-tracking branch 'origin/main'` on 2026-09-24 while it carried an entity page.
subject() {
  git log --no-merges -1 --format=%s "$1..$2" 2>/dev/null | grep . || git log -1 --format=%s "$2"
}

# shorten <subject>: the first clause, the text before the first semicolon. Over
# TITLE_MAX characters it drops trailing comma clauses, and a single clause still over
# the cap is cut at a word. The full subject is never lost: the description lists it.
shorten() {
  s="${1%%;*}"
  while [ "${#s}" -gt "$TITLE_MAX" ]; do
    case "$s" in *", "*) s="${s%, *}" ;; *) break ;; esac
  done
  if [ "${#s}" -gt "$TITLE_MAX" ]; then
    s="$(printf '%s' "$s" | cut -c1-"$((TITLE_MAX - 1))" | sed 's/ [^ ]*$//')…"
  fi
  printf '%s\n' "$s"
}

case "$CMD" in
  title)
    shorten "$(subject "${1:?$USAGE}" "${2:?$USAGE}")"
    exit 0
    ;;
  label)
    # The label is created where it is missing, so a fresh clone needs no setup, and
    # neither step fails the caller: the pull request is open by then, and a missing
    # label costs a colour in the list and nothing else.
    PR="${1:?$USAGE}"
    gh label create "$LABEL" --color B60205 --force \
      --description "Waiting for Brain Manager: merging this pull request is the approval" >/dev/null 2>&1 || true
    gh pr edit "$PR" --add-label "$LABEL" >/dev/null 2>&1 || true
    exit 0
    ;;
  body) ;;
  *) printf '%s\n' "$USAGE" >&2; exit 2 ;;
esac

BASE="${1:?$USAGE}"
HEAD="${2:?$USAGE}"
MODE="${3:?$USAGE}"
TOP="$(git rev-parse --show-toplevel)"

# and_list: one item per line in, "a", "a and b" or "a, b and c" out.
and_list() {
  awk 'NF { a[n++] = $0 } END { for (i = 0; i < n; i++) printf "%s%s", (i == 0 ? "" : (i == n - 1 ? " and " : ", ")), a[i] }'
}

# folders: one path per line in, the top folder of each, or the file itself at the root.
folders() {
  awk -F/ 'NF > 1 { print $1 "/" } NF == 1 && $0 != "" { print $0 }' | awk '!seen[$0]++' | paste -sd ',' - | sed 's/,/, /g'
}

# block <title> <lines>: a bold title and a list, at most ten rows, the rest counted.
block() {
  [ -n "$2" ] || return 0
  printf '\n**%s**\n' "$1"
  printf '%s\n' "$2" | head -10 | sed 's/^/- /'
  n="$(count "$2")"
  [ "$n" -le 10 ] || printf -- '- and %s more\n' "$((n - 10))"
}

case "$MODE" in
  gated)
    LINE="**Waiting for Brain Manager**: merging this pull request is the approval."
    GATED="${PR_GATED:-}"
    if [ -n "$GATED" ] && [ -f "$TOP/.github/CODEOWNERS" ]; then
      if [ "$(count "$GATED")" -le 3 ]; then
        LINE="$LINE It touches $(printf '%s\n' "$GATED" | and_list), which .github/CODEOWNERS holds."
      else
        LINE="$LINE It touches $(count "$GATED") paths .github/CODEOWNERS holds, in $(printf '%s\n' "$GATED" | folders)."
      fi
    fi
    ;;
  auto)
    if [ -f "$TOP/.github/workflows/pr-sync-merge.yml" ]; then
      LINE="**Merges by itself**: it touches no path that .github/CODEOWNERS holds."
    else
      LINE="**Ready to merge**: it touches no path that .github/CODEOWNERS holds, so it needs no approval."
    fi
    ;;
  *) printf '%s\n' "$USAGE" >&2; exit 2 ;;
esac
printf '%s\n' "$LINE"
[ -z "${PR_NOTE:-}" ] || printf '\n%s\n' "$PR_NOTE"

# The commit list appears when there is more than one, or when the title shortened the
# only one, so the full subject is always on the page. The catch-up merges git-bundle.sh
# makes before it pushes say nothing about the content and stay out.
COMMITS="$(git log --no-merges --format='%s' "$BASE..$HEAD" 2>/dev/null)"
case "$(count "$COMMITS")" in
  0) ;;
  1) [ "$(shorten "$COMMITS")" = "$COMMITS" ] || block "Commit" "$COMMITS" ;;
  *) block "Commits" "$COMMITS" ;;
esac

CHANGES="$(git diff --name-status --no-renames "$BASE...$HEAD" 2>/dev/null)"
block "New pages" "$(printf '%s\n' "$CHANGES" | awk -F'\t' '$1 == "A" { print $2 }')"
block "Removed pages" "$(printf '%s\n' "$CHANGES" | awk -F'\t' '$1 == "D" { print $2 }')"
EDITED="$(printf '%s\n' "$CHANGES" | awk -F'\t' 'NF > 1 && $1 != "A" && $1 != "D" { print $2 }')"
case "$(count "$EDITED")" in
  0) ;;
  1) printf '\n**Edited**: %s\n' "$EDITED" ;;
  *) printf '\n**Edited**: %s files in %s\n' "$(count "$EDITED")" "$(printf '%s\n' "$EDITED" | folders)" ;;
esac

# A squash or a rebase replaces the approved commits on main with new ones, and brain-lint
# check 33, which reads main's first parent, then reports them as pushed. Where the
# repository allows only merge commits, GitHub offers nothing else and the line is noise,
# so it is printed only while the repository still allows the other two. A failed read
# prints it, because the line is harmless and the squash is not.
if [ "$MODE" = "gated" ]; then
  OTHERS="$(gh repo view ${GH_REPO:+"$GH_REPO"} --json squashMergeAllowed,rebaseMergeAllowed --jq '.squashMergeAllowed or .rebaseMergeAllowed' 2>/dev/null || true)"
  [ "$OTHERS" = "false" ] || printf '\nMerge it with a merge commit: a squash or a rebase puts new commits on main, and brain-lint then reports them as pushed without approval.\n'
fi
exit 0
