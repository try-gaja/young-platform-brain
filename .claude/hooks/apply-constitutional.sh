#!/usr/bin/env bash
# Apply an approved constitutional change.
#
# The agent cannot Write or Edit CLAUDE.md or .claude/rules/: constitutional-gate.sh
# denies those tool calls outright. This script is the sanctioned way in, and it
# exists so an approved change still gets a diff, a backup and a lint run instead
# of a raw overwrite.
#
#   .claude/hooks/apply-constitutional.sh <proposal>          confirm each change at the terminal
#   .claude/hooks/apply-constitutional.sh <proposal> --yes     approval already given by a merged pull request
#
# The interactive form reads from /dev/tty on purpose, so a piped "y" cannot
# answer for a human. --yes is the honest alternative: it does not pretend a
# confirmation happened, it records that the approval was the merge of the pull request.
#
# The proposal carries one or more blocks in this shape:
#
#   <!-- APPLY: relative/path/to/file.md -->
#   ```markdown
#   ...the complete new text of that file...
#   ```
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PROPOSAL="${1:-}"
ASSUME_YES=""
[ "${2:-}" = "--yes" ] && ASSUME_YES="1"

if [ -z "$PROPOSAL" ]; then
    echo "usage: $0 <proposal-file> [--yes]" >&2
    exit 64
fi
[ -f "$PROPOSAL" ] || PROPOSAL="$ROOT/$PROPOSAL"
if [ ! -f "$PROPOSAL" ]; then
    echo "no such proposal: ${1}" >&2
    exit 66
fi

# A template with X's, because GNU mktemp refuses a bare prefix and BSD mktemp accepts
# both. One form that runs on macOS and on Linux.
RUNNER="$(mktemp "${TMPDIR:-/tmp}/apply-constitutional.XXXXXX")"
trap 'rm -f "$RUNNER"' EXIT
cat > "$RUNNER" << 'PYEOF'
import difflib, os, pathlib, re, shutil, subprocess, sys, time

root = pathlib.Path(os.environ["ROOT"]).resolve()
proposal = pathlib.Path(os.environ["PROPOSAL"]).resolve()
assume_yes = bool(os.environ.get("ASSUME_YES"))
text = proposal.read_text(encoding="utf-8")
try:
    shown = proposal.relative_to(root).as_posix()
except ValueError:
    shown = str(proposal)

# The outer fence must be LONGER than any fence inside the file it carries, so the
# closer is matched by backreference instead of by a hardcoded three backticks.
# With a hardcoded ```, a target that contains its own code fence is truncated at
# that fence and the script writes the stump over the rule file.
blocks = re.findall(
    r"<!--\s*APPLY:\s*(\S+?)\s*-->\s*\n(`{3,})[a-z]*\n(.*?)\n\2",
    text, re.S)
if not blocks:
    print("no APPLY blocks found in the proposal. Nothing to do.")
    raise SystemExit(1)


def confirm(question):
    if assume_yes:
        print(f"{question} yes (approved by the merged pull request)")
        return True
    try:
        with open("/dev/tty") as tty:
            print(question, end=" ", flush=True)
            return tty.readline().strip().lower() == "y"
    except OSError:
        print("\nno terminal available. Re-run with --yes if the approval "
              "was given by a merged pull request.", file=sys.stderr)
        raise SystemExit(65)


print(f"{len(blocks)} change(s) proposed in {shown}\n")
applied = []
reconciled = []

for rel, _fence, new in blocks:
    target = root / rel
    old = target.read_text(encoding="utf-8") if target.exists() else ""
    if not new.endswith("\n"):
        new += "\n"

    if old == new:
        # The file already carries the proposed text. That is not "nothing to do":
        # it is what an out-of-band edit looks like once it has been approved, and
        # without a way through here the baseline can never be re-recorded and
        # `constitutional-intact` reports the file forever. Confirming touches no
        # content, it authorises the hash.
        print("=" * 70)
        print(f"TARGET: {rel}")
        print("=" * 70)
        print("Already current: the text on disk matches the proposal, so there is")
        print("no diff to apply. This is the path for a change that reached the file")
        print("outside this script and is being regularised after the fact.")
        print("Confirming re-records the baseline hash and changes no content.\n")
        if confirm(f"reconcile the baseline to {rel} as it stands? [y/N]"):
            reconciled.append(rel)
            print(f"reconciled: {rel}\n")
        else:
            print("skipped.\n")
        continue

    print("=" * 70)
    print(f"TARGET: {rel}")
    print("=" * 70)
    sys.stdout.writelines(difflib.unified_diff(
        old.splitlines(keepends=True), new.splitlines(keepends=True),
        fromfile=f"a/{rel}", tofile=f"b/{rel}"))
    print()

    if not confirm(f"apply this change to {rel}? [y/N]"):
        print("skipped.\n")
        continue

    if target.exists():
        backup = root / ".claude/telemetry" / "backups" / time.strftime("%Y-%m-%d")
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backup / f"{target.name}.{time.strftime('%H%M%S')}")

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new, encoding="utf-8")
    applied.append(rel)
    print(f"applied: {rel}\n")

if not applied and not reconciled:
    print("nothing applied.")
    raise SystemExit(0)

if applied:
    print(f"applied {len(applied)} change(s): {', '.join(applied)}")
if reconciled:
    print(f"reconciled {len(reconciled)} baseline hash(es): {', '.join(reconciled)}")
lint = root / ".claude" / "skills" / "brain-lint" / "scripts" / "lint.py"

# Re-record the constitutional tier. This script is the ONLY writer of that baseline,
# which is what lets `constitutional-intact` read a mismatch as "edited outside this
# script" rather than as "somebody forgot to re-record".
if lint.exists():
    subprocess.run([sys.executable, str(lint), "--write-constitutional-baseline"],
                   cwd=root, check=False)

if lint.exists():
    print("\nrunning brain-lint:")
    subprocess.run([sys.executable, str(lint)], cwd=root)
print("\nRemember: mark the proposal [APPLIED] and write the log line.")
PYEOF

. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# CLI: fails LOUD. Nothing is applied and the operator sees why.
[ -n "$PY" ] || { brain_python_missing; exit 1; }

ROOT="$ROOT" PROPOSAL="$PROPOSAL" ASSUME_YES="$ASSUME_YES" "$PY" "$RUNNER"
