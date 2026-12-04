#!/usr/bin/env python3
"""renewals.py, the dates and the counts of renewal-radar. Standard library only.

    renewals.py <customers.csv> [--days 90] [--today YYYY-MM-DD]
                [--signals <signals.csv>] [--quiet-days 45]

customers.csv carries customer (the slug), name, owner, value, end_date,
notice_days, last_touch. value is a plain number, dates are YYYY-MM-DD, notice_days
is empty when the contract states none.

signals.csv carries customer, signal, date, source, decisive (yes when the
churn-signals page names the signal as decisive). Silence past --quiet-days is
counted as one more signal, computed here from last_touch.

Risk is high with two signals or more, or one decisive; watch with one; clear with
none. Without --signals the risk column prints /, because no reading is not a
clean reading.

A contract whose end date is before --today is listed in its own group, past end
date, no renewal recorded: a renewal recorded carries the new end date, so a past
one in the base is an account at risk, never a row to skip.
"""

import argparse
import csv
import datetime
import re
import sys


def as_date(text):
    try:
        return datetime.date.fromisoformat((text or "").strip()[:10])
    except ValueError:
        return None


def as_number(text):
    try:
        return float(re.sub(r"[\s,]", "", text or "") or 0)
    except ValueError:
        return 0.0


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(handle)]


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("customers")
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--today", default=datetime.date.today().isoformat())
    parser.add_argument("--signals")
    parser.add_argument("--quiet-days", type=int, default=45)
    args = parser.parse_args(argv)

    today = as_date(args.today)
    horizon = today + datetime.timedelta(days=args.days)
    signals = {}
    if args.signals:
        for row in read(args.signals):
            signals.setdefault(row.get("customer", ""), []).append(row)

    inside, past, unknown, value_high = [], [], [], 0.0
    for row in read(args.customers):
        end = as_date(row.get("end_date"))
        if not end:
            unknown.append(row)
            continue
        if end < today:
            past.append((end, row))
            continue
        if end > horizon:
            continue
        notice = row.get("notice_days", "")
        notice_by = end - datetime.timedelta(days=int(notice)) if notice.isdigit() else None
        last = as_date(row.get("last_touch"))
        quiet = (today - last).days if last else None
        found = signals.get(row.get("customer", ""), [])
        count = len(found) + (1 if quiet is not None and quiet > args.quiet_days else 0)
        decisive = any(s.get("decisive", "").lower() in ("yes", "true", "1") for s in found)
        if not args.signals:
            risk = "/"
        elif count >= 2 or decisive:
            risk = "high"
        elif count == 1:
            risk = "watch"
        else:
            risk = "clear"
        if risk == "high":
            value_high += as_number(row.get("value"))
        inside.append((end, row, (end - today).days, notice_by, quiet, count, risk))

    print(f"## Renewals in the window, {today.isoformat()} plus {args.days} days ({horizon.isoformat()})\n")
    if inside:
        print("| Customer | Owner | Value | Ends | Days left | Notice by | Last touch (days) | Signals | Risk |")
        print("|---|---|---|---|---|---|---|---|---|")
        for end, row, left, notice_by, quiet, count, risk in sorted(inside, key=lambda r: r[0]):
            notice_cell = "/"
            if notice_by:
                notice_cell = notice_by.isoformat() + (" (passed)" if notice_by < today else "")
            print(f"| {row.get('name') or row.get('customer')} | {row.get('owner') or '/'} | {as_number(row.get('value')):,.0f} | "
                  f"{end.isoformat()} | {left} | {notice_cell} | {quiet if quiet is not None else '/'} | {count if args.signals else '/'} | {risk} |")
    else:
        print("No renewal ends in the window.")
    total = sum(as_number(r[1].get("value")) for r in inside)
    print(f"\n{len(inside)} renewals, {total:,.0f} in value" + (f", {value_high:,.0f} at high risk." if args.signals else "."))
    if past:
        print("\n## Past end date, no renewal recorded\n")
        print("| Customer | Owner | Value | Ended | Days past | Last touch (days) |")
        print("|---|---|---|---|---|---|")
        for end, row in sorted(past, key=lambda r: r[0]):
            last = as_date(row.get("last_touch"))
            print(f"| {row.get('name') or row.get('customer')} | {row.get('owner') or '/'} | {as_number(row.get('value')):,.0f} | "
                  f"{end.isoformat()} | {(today - end).days} | {(today - last).days if last else '/'} |")
        print(f"\n{len(past)} past their end date, {sum(as_number(r[1].get('value')) for r in past):,.0f} in value.")
    if unknown:
        print("\n## End date unknown\n")
        print("| Customer | Owner | Value |")
        print("|---|---|---|")
        for row in unknown:
            print(f"| {row.get('name') or row.get('customer')} | {row.get('owner') or '/'} | {as_number(row.get('value')):,.0f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
