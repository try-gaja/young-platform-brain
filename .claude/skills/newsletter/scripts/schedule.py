#!/usr/bin/env python3
"""Turn the day offsets of a sequence into send dates.

    python3 schedule.py --start YYYY-MM-DD [--days 0,2,5,9,14]

Day 0 is the day the reader took the giveaway or entered the stage. A send that falls on a
Saturday or a Sunday moves to the Monday after, and the offsets after it keep their gaps from
the moved day, so two emails never land on the same day.
"""
import argparse
import datetime as dt


def schedule(start, offsets):
    out, shift, last = [], 0, None
    for n, off in enumerate(offsets, 1):
        day = start + dt.timedelta(days=off + shift)
        while day.weekday() >= 5 or (last and day <= last):
            day += dt.timedelta(days=1)
            shift += 1
        out.append((n, off, day))
        last = day
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--days", default="0,2,5,9,14")
    a = ap.parse_args()
    offsets = [int(x) for x in a.days.split(",") if x.strip()]
    print("| Email | Offset | Send date | Weekday |")
    print("|---|---|---|---|")
    for n, off, day in schedule(dt.date.fromisoformat(a.start), offsets):
        print(f"| {n} | day {off} | {day.isoformat()} | {day.strftime('%A')} |")


if __name__ == "__main__":
    main()
