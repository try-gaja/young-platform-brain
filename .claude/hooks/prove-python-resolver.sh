#!/usr/bin/env bash
# prove-python-resolver.sh , the interpreter resolution is measured, never asserted.
#
# Sibling of prove-gates.py and prove-input-scan.py. It builds a sandbox PATH holding
# real coreutils and a fake `python3` that behaves like the Microsoft Store alias,
# printing an error and exiting 9009, then checks the four cases that matter.
#
# Case 1 is the one a `command -v` resolver fails: `command -v` returns the first
# match and stops, so a broken python3 ahead of a working one reports no interpreter
# at all. That is exactly the Store-alias machine, so the naive form fixes nothing.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
PASS=0; FAIL=0
D="$(mktemp -d)"; trap 'rm -rf "$D"' EXIT
mkdir -p "$D/bin" "$D/alias"
# Wrappers, never symlinks: Git Bash on Windows turns `ln -s` into a copy when the
# symlink privilege is missing, and a copied bash.exe cannot find its dll, so every
# case died with 127 before any hook ran (2026-09-15). A one-line sh wrapper that
# execs the real binary by absolute path holds on every OS.
for t in bash sh cat dirname pwd env printf date mkdir; do
    src="$(command -v "$t" 2>/dev/null)" || continue
    printf '#!/bin/sh\nexec %s "$@"\n' "$src" > "$D/bin/$t"
    chmod +x "$D/bin/$t"
done
for n in python3 python py; do
    printf '#!/bin/sh\necho "Python was not found" >&2\nexit 9009\n' > "$D/alias/$n"
    chmod +x "$D/alias/$n"
done
REAL="$(command -v python3)"

check() { # name  want_exit  env-prefixed command...
    local name="$1" want="$2"; shift 2
    local got; echo '{"tool_input":{"file_path":"CLAUDE.md"}}' | "$@" >/dev/null 2>&1
    got=$?
    if [ "$got" = "$want" ]; then PASS=$((PASS+1)); printf '  [PASS] %-58s exit=%s\n' "$name" "$got"
    else FAIL=$((FAIL+1)); printf '  [FAIL] %-58s want=%s got=%s\n' "$name" "$want" "$got"; fi
}

echo "python interpreter resolution"
check "alias shadows a real python3: the gate still runs and blocks" 2 \
      env PATH="$D/alias:$D/bin:$(dirname "$REAL")" bash .claude/hooks/constitutional-gate.sh
check "no working python anywhere: the GATE fails closed" 2 \
      env PATH="$D/alias:$D/bin" bash .claude/hooks/constitutional-gate.sh
check "no working python anywhere: a SENSOR fails open" 0 \
      env PATH="$D/alias:$D/bin" bash .claude/hooks/telemetry.sh
check "BRAIN_PYTHON reaches an interpreter the PATH cannot" 2 \
      env PATH="$D/alias:$D/bin" BRAIN_PYTHON="$REAL" bash .claude/hooks/constitutional-gate.sh
check "input-scan wrapper refuses the write when it cannot run" 2 \
      env PATH="$D/alias:$D/bin" bash .claude/hooks/input-scan.sh

echo
if [ "$FAIL" = 0 ]; then echo "RESULT: $PASS/$((PASS+FAIL)) , every hook resolves its interpreter or says why"; exit 0
else echo "RESULT: $FAIL of $((PASS+FAIL)) FAILED"; exit 1; fi
