#!/usr/bin/env bash
# apply-merged-proposals.sh , the merge on GitHub IS the approval.
#
# NOT a hook. It sits beside apply-constitutional.sh, which it calls and never replaces.
#
# WHY IT EXISTS. A constitutional change needs a human to approve the exact text, and
# without this script it needs that human three times: once on the diff in chat, once
# merging the pull request that carried the proposal, and once answering the prompt of
# apply-constitutional.sh. Two of the three are the same answer. The approval lives on
# GitHub: a proposal whose pull request a CODE OWNER merged has been approved on its
# exact text, and nothing should ask again.
#
# WHAT IT DOES NOT REPLACE. apply-constitutional.sh stays the ONLY writer of a
# constitutional file and of `.claude/constitutional-baseline.txt`. The backup, the
# baseline re-record and the lint run are the parts that were never redundant, and they
# still happen. What is removed is a question already answered.
#
# THE TEXT COMES FROM THE REMOTE. The proposal is read from `origin/main`, the version
# the code owner actually merged, and never from the local file, which anything could
# have edited after the merge. A local copy that differs is reported and refused rather
# than applied.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

DRY=""
[ "${1:-}" = "--dry-run" ] && DRY="1"

command -v gh >/dev/null 2>&1 || { echo "gh is not installed, nothing to check." >&2; exit 0; }
git remote get-url origin >/dev/null 2>&1 || { echo "no origin remote, nothing to check." >&2; exit 0; }

git fetch -q origin main 2>/dev/null || true

FOUND=0
for proposal in 08-inbox/policy/*.md; do
    [ -e "$proposal" ] || continue
    grep -q "<!--[[:space:]]*APPLY:" "$proposal" || continue
    grep -qE "\[PROPOSED\]|\[APPROVED\]" "$proposal" || continue

    stem="$(basename "$proposal" .md)"
    branch="inbox/policy-${stem}"
    signal=""

    # TWO approval signals, and both mean the same thing: a code owner said yes on
    # `main`. Two are needed because one of them cannot always exist. A proposal that
    # travelled in its own pull request is approved by that pull request being MERGED.
    # A proposal that reached `main` inside an ordinary commit has no pull request to
    # merge and can never get one, because a branch carrying a file already identical
    # on `main` has no diff to propose.
    state="$(gh pr view "$branch" --json state -q .state 2>/dev/null || true)"
    if [ "$state" = "MERGED" ]; then
        signal="its pull request on $branch is merged"
    elif git cat-file -e "origin/main:$proposal" 2>/dev/null \
         && git show "origin/main:$proposal" | grep -q "\[APPROVED\]"; then
        signal="it carries [APPROVED] on origin/main"
    else
        continue
    fi

    if ! git cat-file -e "origin/main:$proposal" 2>/dev/null; then
        echo "SKIP $proposal: its pull request is merged but the file is not on origin/main." >&2
        continue
    fi
    if ! git show "origin/main:$proposal" | cmp -s - "$proposal"; then
        echo "REFUSED $proposal: the local copy differs from the merged one on origin/main." >&2
        echo "        The merged text is what was approved. Reconcile before applying:" >&2
        echo "        git diff origin/main -- $proposal" >&2
        continue
    fi

    FOUND=$((FOUND + 1))
    echo "APPROVED: $proposal"
    echo "  signal: $signal"
    if [ -n "$DRY" ]; then
        echo "  --dry-run, not applying."
        continue
    fi

    .claude/hooks/apply-constitutional.sh "$proposal" --yes

    # Lifecycle, per 08-inbox/CLAUDE.md: an applied proposal is marked and archived in
    # the same write that applies it, so the queue only ever holds what is still waiting.
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# CLI: fails LOUD. Nothing is applied and the operator sees why.
[ -n "$PY" ] || { brain_python_missing; exit 1; }

    "$PY" - "$proposal" <<'PYEOF'
import re, sys, pathlib, datetime
p = pathlib.Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
today = datetime.date.today().isoformat()
note = (f"**[APPLIED]** {today}, approved by a code owner merging the pull request on "
        f"`inbox/policy-{p.stem}` or by marking it [APPROVED] on main, applied through "
        f"[[.claude/hooks/apply-constitutional.sh]] by "
        f"[[.claude/hooks/apply-merged-proposals.sh]]. The merge IS the approval."
        f"\n\nOriginally filed as: ")
t = re.sub(r"\*\*\[(?:PROPOSED|APPROVED)\]\*\*\s*", note, t, count=1)
dest = pathlib.Path("08-inbox/archive/policy") / p.name
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(t, encoding="utf-8")
p.unlink()
print(f"  marked [APPLIED] and archived to {dest}")
PYEOF
done

# THE OTHER QUEUES, and a policy proposal with no APPLY block. The merge-is-approval
# rule holds for every queue. The same two signals say yes, but no script can write a
# skill, a knowledge page or a folder move, so nothing here touches a file: it lists
# each approved proposal as TO APPLY, and a session applies the change, marks it
# [APPLIED] and archives it in the same bundle. Writing [APPROVED] into the file was
# considered and dropped: a write into a live proposal routes through inbox-pr.sh and
# would ask for the approval a second time.
TOAPPLY=0
for proposal in 08-inbox/knowledge/*.md 08-inbox/skills/*.md 08-inbox/policy/*.md 08-inbox/structural/*.md; do
    [ -e "$proposal" ] || continue
    case "$(basename "$proposal")" in README.md|index.md) continue ;; esac
    grep -q "<!--[[:space:]]*APPLY:" "$proposal" && continue
    grep -qE "\[PROPOSED\]|\[APPROVED\]" "$proposal" || continue

    queue="$(printf '%s' "$proposal" | cut -d/ -f2)"
    stem="$(basename "$proposal" .md)"
    signal=""
    state="$(gh pr view "inbox/${queue}-${stem}" --json state -q .state 2>/dev/null || true)"
    if [ "$state" = "MERGED" ]; then
        signal="its pull request on inbox/${queue}-${stem} is merged"
    elif git cat-file -e "origin/main:$proposal" 2>/dev/null \
         && git show "origin/main:$proposal" | grep -q "\[APPROVED\]"; then
        signal="it carries [APPROVED] on origin/main"
    else
        continue
    fi

    TOAPPLY=$((TOAPPLY + 1))
    echo "TO APPLY: $proposal"
    echo "  signal: $signal"
    target="$(grep -o 'target · [^·]*' "$proposal" | head -1 || true)"
    [ -n "$target" ] && echo "  $target"
    echo "  no script applies this one: a session applies the change, marks it [APPLIED] and archives it"
done

if [ "$FOUND" -eq 0 ] && [ "$TOAPPLY" -eq 0 ]; then
    echo "No approved proposal is waiting to be applied."
    echo "A proposal is approved by merging its pull request, or by marking it [APPROVED] on main."
fi
