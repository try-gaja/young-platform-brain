#!/usr/bin/env python3
"""Report the deterministic half of a drain: how many rows the log carries and
whether it is over the cap it declares in its own header.

Deterministic work is code, not prompt discipline (CLAUDE.md constitutional 9).
A run reads this before stop 4 rather than counting rows by eye.

WHAT THIS DOES NOT DO, stated here rather than left as a surprise.
It does not check that a row has its full case in 04-memory/archive/mistakes/.
The archive is keyed by dated narrative headings while the compact row leads with
the meta-rule in bold, so a string match between the two reports covered rows as
uncovered, and a check that is wrong most of the time is ignored within a week,
which is worse than no check. Archive coverage is read by the run at stop 0 of the
mistakes variant, and it is named here so nobody assumes the script covers it.

Usage: python3 .claude/skills/distil/scripts/log-state.py [MEMORY.md path]
Exit 0 always: this reports, it never gates. The verdicts are the operator's.
"""
import re
import sys
import pathlib

DEFAULT = "12-workspace/04-memory/MEMORY.md"


def read_table(text):
    m = re.search(r"^## Mistakes log[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return [], None
    rows = [
        line for line in m.group(1).splitlines()
        if line.startswith("| ") and not line.startswith("| ---")
        and not line.startswith("| Meta-rule")
    ]
    cap = re.search(r"Mistakes log (\d+)", text)
    return rows, int(cap.group(1)) if cap else None


def main():
    path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    if not path.exists():
        print(f"no log at {path}")
        return 0
    rows, cap = read_table(path.read_text(encoding="utf-8"))
    print(f"rows: {len(rows)}")
    print(f"cap:  {cap if cap else 'not declared in the header'}")
    if cap is None:
        print("the header declares no cap, so nothing here can say whether a drain is owed")
    elif len(rows) > cap:
        print(f"OVER CAP by {len(rows) - cap}. A drain is owed.")
    else:
        print(f"under cap by {cap - len(rows)}. STOP: under cap unless the operator asked for a read.")
    print("\narchive coverage is NOT checked here, see the module docstring. Read it at stop 0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
