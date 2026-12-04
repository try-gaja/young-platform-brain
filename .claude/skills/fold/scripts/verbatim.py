#!/usr/bin/env python3
"""The extractive check of fold: every line of the folded surface was already in it.

    verbatim.py <path>                    the file on disk against its last commit, git HEAD
    verbatim.py <path> --before <file>    the file on disk against a saved copy of the original
    verbatim.py <path> --allow <archive>  a line naming that archive may be new: the cross-link

Prints each line of the folded file that the original does not hold, with its line number,
and exits 1 when there is one. A blank line, the empty-section marker `_(empty)_` and the
frontmatter `last-reviewed:` line are allowed to be new: the first two are the only shape a
fold adds, the third is the date of the fold itself. With --allow, a line containing that text
is new by right: the one cross-link to the archive the shed rows moved to. Exit 0 means
nothing was paraphrased.
"""
import argparse
import pathlib
import subprocess
import sys

ALLOWED = {"", "_(empty)_"}


def original(path, before):
    if before:
        return pathlib.Path(before).read_text(encoding="utf-8")
    p = pathlib.Path(path).resolve()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=p.parent,
                         capture_output=True, text=True, check=True).stdout.strip()
    rel = p.relative_to(pathlib.Path(top).resolve()).as_posix()
    return subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=top,
                          capture_output=True, text=True, check=True).stdout


def new_lines(before_text, after_text, allow=()):
    """The lines of after_text, numbered, that before_text does not hold verbatim."""
    seen = set(before_text.splitlines())
    out = []
    for n, line in enumerate(after_text.splitlines(), 1):
        if line in seen or line.strip() in ALLOWED or line.startswith("last-reviewed:"):
            continue
        if any(a in line for a in allow):
            continue
        out.append((n, line))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--before", help="a saved copy of the original, instead of git HEAD")
    ap.add_argument("--allow", action="append", default=[],
                    help="repeatable: a line containing this text may be new, the cross-link to the archive")
    a = ap.parse_args(argv)
    after = pathlib.Path(a.path).read_text(encoding="utf-8")
    try:
        before = original(a.path, a.before)
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError) as e:
        print(f"verbatim: no original to compare against: {e}", file=sys.stderr)
        return 2
    bad = new_lines(before, after, a.allow)
    for n, line in bad:
        print(f"{a.path}:{n}: not in the original: {line}")
    b, f = len(before.splitlines()), len(after.splitlines())
    print(f"verbatim: {b} lines in, {f} lines out, {len(bad)} new line(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
