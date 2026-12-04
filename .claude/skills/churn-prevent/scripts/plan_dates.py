#!/usr/bin/env python3
"""plan_dates.py, the dates of a save plan. Standard library only.

    plan_dates.py [--today YYYY-MM-DD] [--end YYYY-MM-DD] [--notice DAYS]
                  [--last-touch YYYY-MM-DD] <action>=<offset> [<action>=<offset> ...]

An offset is one of:
    +Nwd       N working days from today, Saturday and Sunday skipped
    +Nd        N calendar days from today
    notice-N   N days before the notice deadline (end minus notice days)
    end-N      N days before the contract end

A date that falls before today prints as today with the flag `late`: the action is
still owed, now. An offset that needs an end date with none given prints `/`.
"""

import datetime
import re
import sys


def as_date(text):
    try:
        return datetime.date.fromisoformat((text or "").strip()[:10])
    except ValueError:
        return None


def add_working_days(day, count):
    while count > 0:
        day += datetime.timedelta(days=1)
        if day.weekday() < 5:
            count -= 1
    return day


def left(day, today):
    gap = (day - today).days
    return f", {gap} days left" if gap >= 0 else f", passed {-gap} days ago"


def option(argv, name):
    if name in argv:
        i = argv.index(name)
        value = argv[i + 1]
        del argv[i:i + 2]
        return value
    return None


def main(argv):
    argv = list(argv)
    today = as_date(option(argv, "--today")) or datetime.date.today()
    end = as_date(option(argv, "--end"))
    notice = option(argv, "--notice")
    last = as_date(option(argv, "--last-touch"))
    deadline = end - datetime.timedelta(days=int(notice)) if end and notice and notice.isdigit() else end
    print(f"today: {today.isoformat()}")
    print(f"contract end: {end.isoformat() if end else '/'}" + (left(end, today) if end else ""))
    print(f"notice deadline: {deadline.isoformat() if deadline else '/'}" + (left(deadline, today) if deadline else ""))
    if last:
        print(f"last touch: {last.isoformat()}, {(today - last).days} days ago")
    if not argv:
        return 0
    print("\n| Action | Due | Flag |\n|---|---|---|")
    for spec in argv:
        name, _, offset = spec.partition("=")
        due, flag = None, ""
        match = re.fullmatch(r"\+(\d+)(wd|d)", offset)
        if match:
            n = int(match.group(1))
            due = add_working_days(today, n) if match.group(2) == "wd" else today + datetime.timedelta(days=n)
        else:
            match = re.fullmatch(r"(notice|end)-(\d+)", offset)
            anchor = (deadline if match.group(1) == "notice" else end) if match else None
            if match and anchor:
                due = anchor - datetime.timedelta(days=int(match.group(2)))
            elif not match:
                print(f"| {name} | / | offset not understood: {offset} |")
                continue
        if due and due < today:
            due, flag = today, "late"
        print(f"| {name} | {due.isoformat() if due else '/'} | {flag or ('/' if due else 'no end date')} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
