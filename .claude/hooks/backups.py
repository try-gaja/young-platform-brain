#!/usr/bin/env python3
"""The other half of file-backup.sh.

`file-backup.sh` copies a file before every write, which is the recover leg of the
transaction model. Without this script there is no way to USE those copies: a pile of
timestamped files in a git-ignored folder is not a rollback, it is a pile.

    .claude/hooks/backups.py list [path-fragment]     what exists, newest first
    .claude/hooks/backups.py restore <backup-file>    put a copy back, backing up the current one first
    .claude/hooks/backups.py rotate [--days N]        drop copies older than N days (default 90)
    .claude/hooks/backups.py rotate --days 90 --dry   show what would go, touch nothing

Rotation exists because a folder with no expiry grows forever: a few days of work
leave dozens of copies behind. 90 days matches the window already declared for
`11-code/{workflow}/runs/` in 11-code/CLAUDE.md, so the repo has one retention number
instead of two.

Restore is never silent: the file being replaced is itself backed up first, so an
undo of an undo is always possible.
"""
import argparse, datetime, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
BACKUPS = ROOT / ".claude/telemetry" / "backups"
STAMP = re.compile(r"^(?P<name>.+)\.(?P<time>\d{6})$")


def entries():
    """(when, original-name, path), newest first."""
    out = []
    if not BACKUPS.exists():
        return out
    for day in BACKUPS.iterdir():
        if not day.is_dir():
            continue
        try:
            d = datetime.date.fromisoformat(day.name)
        except ValueError:
            continue
        for f in day.iterdir():
            m = STAMP.match(f.name)
            if not m:
                continue
            t = m.group("time")
            when = datetime.datetime.combine(
                d, datetime.time(int(t[0:2]), int(t[2:4]), int(t[4:6])))
            out.append((when, m.group("name"), f))
    return sorted(out, key=lambda r: r[0], reverse=True)


def cmd_list(args):
    rows = entries()
    if args.fragment:
        rows = [r for r in rows if args.fragment in r[1]]
    if not rows:
        print("no backups match." if args.fragment else "no backups.")
        return 0
    print(f"{len(rows)} backup(s), newest first\n")
    for when, name, path in rows:
        print(f"  {when:%Y-%m-%d %H:%M:%S}  {name:<28} {path.relative_to(ROOT)}")
    print("\nrestore with: .claude/hooks/backups.py restore <path>")
    return 0


def cmd_restore(args):
    src = pathlib.Path(args.backup)
    if not src.is_absolute():
        src = ROOT / src
    if not src.is_file():
        print(f"no such backup: {args.backup}", file=sys.stderr)
        return 66

    m = STAMP.match(src.name)
    if not m:
        print(f"not a backup filename: {src.name}", file=sys.stderr)
        return 65
    name = m.group("name")

    # The backup only carries the basename, so the destination is ambiguous when the
    # same filename exists in several folders. Asking is correct: guessing would put
    # a rule file's content over a template with the same name.
    # macOS matches case-insensitively, so rglob("MEMORY.md") also returns every
    # memory.md. Comparing p.name is a tautology (pathlib echoes the pattern), so the
    # real on-disk spelling has to come from the parent directory listing.
    def real_name(q):
        try:
            return any(c.name == name for c in q.parent.iterdir())
        except OSError:
            return False

    matches = [p for p in ROOT.rglob(name)
               if p.is_file() and real_name(p)
               and ".git" not in p.parts and ".claude/telemetry" not in p.parts]
    if args.to:
        dest = ROOT / args.to
    elif len(matches) == 1:
        dest = matches[0]
    else:
        print(f"{len(matches)} files are called {name}. Name the target with --to:", file=sys.stderr)
        for p in matches:
            print(f"  --to {p.relative_to(ROOT)}", file=sys.stderr)
        return 65

    if dest.exists():
        undo = BACKUPS / datetime.date.today().isoformat()
        undo.mkdir(parents=True, exist_ok=True)
        keep = undo / f"{dest.name}.{datetime.datetime.now():%H%M%S}"
        shutil.copy2(dest, keep)
        print(f"current version kept at {keep.relative_to(ROOT)}")

    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    print(f"restored {src.relative_to(ROOT)} -> {dest.relative_to(ROOT)}")
    return 0


def cmd_rotate(args):
    cutoff = datetime.datetime.now() - datetime.timedelta(days=args.days)
    doomed = [(w, n, p) for w, n, p in entries() if w < cutoff]
    if not doomed:
        print(f"nothing older than {args.days} days.")
        return 0
    total = sum(p.stat().st_size for _, _, p in doomed)
    verb = "would drop" if args.dry else "dropped"
    for _, _, p in doomed:
        if not args.dry:
            p.unlink()
    if not args.dry:
        for day in BACKUPS.iterdir():
            if day.is_dir() and not any(day.iterdir()):
                day.rmdir()
    print(f"{verb} {len(doomed)} copies, {total/1024:.0f} KB, older than {args.days} days.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list"); p.add_argument("fragment", nargs="?"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("restore"); p.add_argument("backup"); p.add_argument("--to")
    p.set_defaults(fn=cmd_restore)
    p = sub.add_parser("rotate"); p.add_argument("--days", type=int, default=90)
    p.add_argument("--dry", action="store_true"); p.set_defaults(fn=cmd_rotate)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
