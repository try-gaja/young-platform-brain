#!/usr/bin/env python3
"""day.py, the deterministic half of daily-brief. Standard library only.

    dates                               today, its weekday token, fri-last, the window
    todos   <remaining-todos.md>        the P0 rows with their age, and every open row
                                        whose text names a date on or before today
    signals <entities dir> --since D    the [signal] rows dated D or later
    deals   <deals.csv> <events.csv>    the open deals due today or tomorrow, stalled,
                                        or past their close date

Every subcommand takes [--today YYYY-MM-DD], default the system date.

The window starts on the previous working day: Monday reads from Friday, so the
weekend is never skipped. fri-last is a Friday whose date plus seven days falls in
the next month.

A todo line is `- [ ] [tag] **Title**: context , YYYY-MM-DD`: the last date is the
day it was captured, any other date in the line is a due date. A P0 older than 14
days is flagged.

deals.csv carries deal, owner, stage, value, close_date, last_activity, contacts
(emails split by ;). events.csv carries contact, date. A deal is due when an event
with its people falls today or tomorrow, stalled when none is booked from today on
and its last activity is older than --quiet-days (default 14).
"""

import csv
import datetime
import pathlib
import re
import sys

DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
ROW = re.compile(r"^- (\d{4}-\d{2}-\d{2}) \[signal\] (.*)$")


def as_date(text):
    try:
        return datetime.date.fromisoformat((text or "").strip()[:10])
    except ValueError:
        return None


def option(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def previous_working_day(day):
    back = {0: 3, 6: 2}.get(day.weekday(), 1)
    return day - datetime.timedelta(days=back)


def cmd_dates(today):
    token = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"][today.weekday()]
    fri_last = today.weekday() == 4 and (today + datetime.timedelta(days=7)).month != today.month
    print(f"today: {today.isoformat()}")
    print(f"weekday: {token}")
    print(f"fri-last: {'yes' if fri_last else 'no'}")
    print(f"yesterday: {(today - datetime.timedelta(days=1)).isoformat()}")
    print(f"window-from: {previous_working_day(today).isoformat()}")
    return 0


def cmd_todos(path, today):
    section, rows = "", []
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = line[3:].split(",")[0].strip()
            continue
        if not line.startswith("- [ ]"):
            continue
        dates = DATE.findall(line)
        captured = as_date(dates[-1]) if dates else None
        due = [as_date(d) for d in dates[:-1] if as_date(d) and as_date(d) <= today]
        title = re.search(r"\*\*(.+?)\*\*", line)
        tag = re.search(r"\[([a-z]+)\]", line)
        age = (today - captured).days if captured else None
        if section.upper() == "P0" or due:
            flag = "P0 past 14 days" if section.upper() == "P0" and age is not None and age > 14 else ""
            rows.append((section, tag.group(1) if tag else "/", title.group(1) if title else line[6:80],
                         min(due).isoformat() if due else "/", age, flag))
    print(f"## Todos due, {len(rows)}\n")
    if not rows:
        print("None: no P0 open and no row names a date on or before today.")
        return 0
    print("| Priority | Tag | Todo | Due | Age (days) | Flag |")
    print("|---|---|---|---|---|---|")
    for section, tag, title, due, age, flag in sorted(rows, key=lambda r: (r[0], r[3])):
        print(f"| {section} | {tag} | {title} | {due} | {age if age is not None else '/'} | {flag or '/'} |")
    return 0


def cmd_signals(root, since):
    rows = []
    for path in sorted(pathlib.Path(root).glob("**/*.md")):
        if "_TEMPLATE" in path.parts:
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            match = ROW.match(line.strip())
            if match and as_date(match.group(1)) and as_date(match.group(1)) >= since:
                subject = path.parent.name if path.name == "history.md" else path.stem
                text = match.group(2)
                src = text.split("| src:")[1].split("|")[0].strip() if "| src:" in text else "/"
                rows.append((match.group(1), subject, text.split(" | ")[0][:160], src))
    print(f"## Signals since {since.isoformat()}, {len(rows)}\n")
    if not rows:
        print("None.")
        return 0
    print("| Date | Subject | Signal | Source |")
    print("|---|---|---|---|")
    for row in sorted(rows, reverse=True):
        print("| " + " | ".join(row) + " |")
    return 0


def cmd_deals(deals_path, events_path, today, quiet):
    with open(events_path, newline="", encoding="utf-8") as handle:
        events = [r for r in csv.DictReader(handle)]
    booked = {}
    for row in events:
        day = as_date(row.get("date"))
        if day and day >= today:
            key = (row.get("contact") or "").strip().lower()
            booked[key] = min(day, booked.get(key, day))
    with open(deals_path, newline="", encoding="utf-8") as handle:
        deals = [r for r in csv.DictReader(handle)]
    rows = []
    for deal in deals:
        contacts = [c.strip().lower() for c in (deal.get("contacts") or "").split(";") if c.strip()]
        nxt = min((booked[c] for c in contacts if c in booked), default=None)
        last, close = as_date(deal.get("last_activity")), as_date(deal.get("close_date"))
        reasons = []
        if nxt and (nxt - today).days <= 1:
            reasons.append(f"due {nxt.isoformat()}")
        if not nxt and last and (today - last).days > quiet:
            reasons.append(f"stalled, nothing booked, quiet {(today - last).days}d")
        if close and close < today:
            reasons.append(f"close date {close.isoformat()} passed")
        if reasons:
            rows.append((deal.get("deal", ""), deal.get("owner", "") or "/", deal.get("stage", ""),
                         deal.get("value", "") or "/", "; ".join(reasons)))
    print(f"## Deals to move today, {len(rows)}\n")
    if not rows:
        print("None: no deal is due, stalled or past its close date.")
        return 0
    print("| Deal | Owner | Stage | Value | Why |")
    print("|---|---|---|---|---|")
    for row in rows:
        print("| " + " | ".join(row) + " |")
    return 0


def main(argv):
    today = as_date(option(argv, "--today")) or datetime.date.today()
    if argv[:1] == ["dates"]:
        return cmd_dates(today)
    if argv[:1] == ["todos"] and len(argv) >= 2:
        return cmd_todos(argv[1], today)
    if argv[:1] == ["signals"] and len(argv) >= 2:
        since = as_date(option(argv, "--since")) or previous_working_day(today)
        return cmd_signals(argv[1], since)
    if argv[:1] == ["deals"] and len(argv) >= 3:
        return cmd_deals(argv[1], argv[2], today, int(option(argv, "--quiet-days", "14")))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
