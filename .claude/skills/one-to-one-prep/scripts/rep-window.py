#!/usr/bin/env python3
"""The window of a 1:1 and what one rep's records say inside it.

Runs at stop 1 of `one-to-one-prep`. Three things here are arithmetic or file
selection, so they are done by code and never by reading: the window between the
last 1:1 and this one, the call reviews of the rep that fall inside it, and the
rep's deals sorted into open, moved, won, lost and silent from a CRM export.

    python3 .claude/skills/one-to-one-prep/scripts/rep-window.py --rep sara-verdi \
        [--date 2026-11-23] [--days 14] [--owner "Sara Verdi"] \
        [--deals export.csv] [--won "Closed won"] [--lost "Closed lost"] [--col stage="Deal Stage"]

The window runs from the day after the last `{date}-one-to-one-{rep}.md` on the desk
to `--date`; with no earlier 1:1 it is the `--days` before `--date`, and the output
says which. `--won` and `--lost` take the stage names the deal record page gives;
without them a stage containing "won" or "lost" is read as closed, and the output
says that rule was used. Exit 2 when a prep for this rep and this date already exists.
"""
import argparse
import csv
import datetime as dt
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
DESK = ROOT / "12-workspace" / "01-workstreams" / "gtm" / "03-pipeline"
COLUMNS = {
    "name": ("deal", "deal name", "name", "title"),
    "owner": ("owner", "deal owner", "owner name"),
    "stage": ("stage", "deal stage", "pipeline stage"),
    "amount": ("amount", "value", "deal value"),
    "close": ("close date", "closed at", "expected close date", "close_date"),
    "activity": ("last activity", "last activity date", "last contacted", "last_activity"),
    "moved": ("stage changed", "stage changed at", "last stage change", "stage updated", "stage_changed_at"),
    "lost_reason": ("lost reason",),
    "contacts": ("contacts", "number of contacts", "contact count"),
}


def day(value):
    m = re.search(r"\d{4}-\d{2}-\d{2}", value or "")
    return dt.date.fromisoformat(m.group(0)) if m else None


def owner_name(rep):
    page = ROOT / "03-entities" / "people" / "team" / f"{rep}.md"
    if page.exists():
        m = re.search(r"^# (.+)$", page.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1).strip()
    return rep.replace("-", " ").title()


def window(rep, when, days):
    if (DESK / f"{when}-one-to-one-{rep}.md").exists():
        print(f"exists: {(DESK / f'{when}-one-to-one-{rep}.md').relative_to(ROOT)}")
        sys.exit(2)
    earlier = sorted(d for d in (day(p.name) for p in DESK.glob(f"*-one-to-one-{rep}.md")) if d and d < when)
    if earlier:
        start = earlier[-1] + dt.timedelta(days=1)
        print(f"Window: {start} to {when}, since the 1:1 of {earlier[-1]} "
              f"(12-workspace/01-workstreams/gtm/03-pipeline/{earlier[-1]}-one-to-one-{rep}.md).")
    else:
        start = when - dt.timedelta(days=days)
        print(f"Window: {start} to {when}, the default {days} days: no earlier 1:1 with this rep on the desk.")
    return start


def reviews(owner, start, end):
    found = []
    for p in sorted(DESK.glob("*/call-review-*.md")):
        d = day(p.name)
        if d and start <= d <= end and re.search(rf"^Seller:\s*{re.escape(owner)}\b", p.read_text(encoding="utf-8"), re.M):
            found.append(p.relative_to(ROOT).as_posix())
    print(f"\nCall reviews of {owner} in the window: {len(found)}")
    for f in found:
        print(f"- {f}")


def deals(path, owner, start, end, won, lost, overrides):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig", newline="")))
    if not rows:
        print(f"\n{path}: no rows.")
        return
    headers = {h.strip().lower(): h for h in rows[0].keys()}
    col = {k: next((headers[a] for a in names if a in headers), None) for k, names in COLUMNS.items()}
    col.update({k: v for k, v in overrides.items()})
    missing = [k for k in ("name", "owner", "stage") if not col.get(k)]
    if missing:
        print(f"\n{path}: no column for {', '.join(missing)}; pass --col {missing[0]}=<header>.")
        return
    rule = "the stage names given as --won and --lost" if (won or lost) else 'the default rule, a stage containing "won" or "lost"'
    get = lambda r, k: (r.get(col[k]) or "").strip() if col.get(k) else ""
    mine = [r for r in rows if get(r, "owner").lower() == owner.lower()]

    def state(r):
        s = get(r, "stage")
        if (won and s == won) or (not won and re.search(r"won", s, re.I)):
            return "won"
        if (lost and s == lost) or (not lost and re.search(r"lost", s, re.I)):
            return "lost"
        return "open"

    def inside(r, k):
        d = day(get(r, k))
        return bool(d and start <= d <= end)

    print(f"\nDeals of {owner} in {path}: {len(mine)} of {len(rows)} rows. Closed deals read by {rule}.")
    print("Columns read: " + ", ".join(f"{k}={v}" for k, v in col.items() if v))
    groups = {
        "Open": [r for r in mine if state(r) == "open"],
        "Moved in the window": [r for r in mine if state(r) == "open" and inside(r, "moved")],
        "Won in the window": [r for r in mine if state(r) == "won" and (inside(r, "close") or inside(r, "moved"))],
        "Lost in the window": [r for r in mine if state(r) == "lost" and (inside(r, "close") or inside(r, "moved"))],
        "Open with no activity in the window": [r for r in mine if state(r) == "open" and col.get("activity")
                                                and not (day(get(r, "activity")) and day(get(r, "activity")) >= start)],
        "Open with one contact": [r for r in mine if state(r) == "open" and get(r, "contacts") == "1"],
        "Open with a close date already past": [r for r in mine if state(r) == "open" and day(get(r, "close"))
                                                and day(get(r, "close")) < end],
    }
    if not col.get("moved"):
        print('No stage-change column: "Moved in the window" cannot be read from this export.')
    for title, items in groups.items():
        print(f"\n{title}: {len(items)}")
        for r in items:
            extra = [f"{k} {get(r, k)}" for k in ("stage", "amount", "close", "activity", "lost_reason") if get(r, k)]
            print(f"- {get(r, 'name')}: " + ", ".join(extra))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rep", required=True)
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--owner")
    ap.add_argument("--deals")
    ap.add_argument("--won")
    ap.add_argument("--lost")
    ap.add_argument("--col", action="append", default=[])
    a = ap.parse_args()
    when = dt.date.fromisoformat(a.date)
    owner = a.owner or owner_name(a.rep)
    start = window(a.rep, when, a.days)
    reviews(owner, start, when)
    if a.deals:
        overrides = dict(c.split("=", 1) for c in a.col)
        deals(a.deals, owner, start, when, a.won, a.lost, overrides)
    else:
        print("\nNo CRM export given: the deals are read from the CRM, or the prep says the CRM was not read.")


if __name__ == "__main__":
    main()
