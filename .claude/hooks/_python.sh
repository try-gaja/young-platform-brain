# _python.sh , resolve a working Python 3 into $PY. SOURCED, never executed.
#
# Why this exists. Every hook and one PreToolUse script call `python3` by that
# exact name. On Windows that name is a Microsoft Store alias that prints
# "Python was not found" and exits, and it sits on PATH ahead of a real
# install. On such a machine the constitutional gate, input-scan and
# file-protection are all dead while the session looks healthy. A gate that fails
# silently is worse than no gate, because the repo still reports itself as
# protected.
#
# It resolves a single command WORD, never a word plus arguments, so callers can write
# "$PY" quoted. Candidates in order: $BRAIN_PYTHON (an operator override for a
# non-standard install), python3, python, py. Each one has to actually RUN and report
# major version 3, which is what rejects the Store alias: the alias fails the probe and
# the loop moves on instead of picking it.
#
# It does NOT decide what happens when nothing resolves. That belongs to the caller,
# because the answer differs: a GATE fails closed and exits 2, a SENSOR fails open and
# exits 0, and both say so on stderr. Encoding one policy here would give every hook
# the wrong one half the time. $PY is empty when nothing resolved, so the caller's
# one-line guard is visible at the call site.

brain_probe() {
    "$1" -c 'import sys; raise SystemExit(0 if sys.version_info[0] == 3 else 1)' \
        >/dev/null 2>&1
}

brain_resolve_python() {
    local name dir cand oldifs
    # An explicit override wins and may be a full path or a bare name.
    if [ -n "${BRAIN_PYTHON:-}" ] && brain_probe "${BRAIN_PYTHON}"; then
        printf '%s\n' "${BRAIN_PYTHON}"
        return 0
    fi
    # EVERY PATH entry for each name, never only the first match. `command -v` returns
    # the first hit and stops, which on Windows is the Store alias shadowing a real
    # install further down the list. A `command -v` form reports no interpreter while
    # a working one sits two entries away, which is exactly the Store-alias machine,
    # so the naive form fixes nothing there.
    for name in python3 python py; do
        oldifs="$IFS"; IFS=:
        for dir in $PATH; do
            IFS="$oldifs"
            [ -n "$dir" ] || dir="."
            for cand in "$dir/$name" "$dir/$name.exe"; do
                [ -x "$cand" ] || continue
                if brain_probe "$cand"; then
                    printf '%s\n' "$cand"
                    return 0
                fi
            done
            IFS=:
        done
        IFS="$oldifs"
    done
    return 1
}

PY="$(brain_resolve_python || true)"

# One message, one shape, so a reader who has never seen this file knows what to do.
brain_python_missing() {
    printf '%s\n' \
      "No working Python 3 found. Tried \$BRAIN_PYTHON, python3, python, py." \
      "This repo's hooks are Python. Install Python 3 and put it on PATH, or export" \
      "BRAIN_PYTHON=/full/path/to/python3 in the shell that runs Claude Code." \
      "On Windows, disable the Microsoft Store aliases for python.exe and python3.exe" \
      "(Settings, App execution aliases), because they shadow a real install." >&2
}
