#!/usr/bin/env python3
"""charter.py, the dates and the check of a customer charter. Standard library only.

    charter.py dates --start YYYY-MM-DD (--months N | --end YYYY-MM-DD) [--notice DAYS]
                     [<milestone>=<offset> ...]
    charter.py check <charter.md>

dates prints the end of the term, start plus N months minus one day unless --end gives
it, the notice deadline, the end minus the notice days, and each milestone of the ramp
counted from the start: +Nwd working days, Saturday and Sunday skipped, or +Nd calendar
days. A 12-month term from 2026-12-15 ends 2027-12-14.

check reads the charter the way churn-prevent and renewal-radar read it and prints one
finding per line with exit 2, or "check: clean" with exit 0:
- the sections Terms, Scope, Success criteria, Stakeholders, Ramp, Commitments and
  special terms, Definition of done
- under Terms the lines Start, End, Notice, Value, Owner, Executive sponsor
- Start a date; End a date, or "not stated" and where it was looked for; Notice
  "N days before the end", with the deadline after "by" when written, or "not stated";
  Value a number, then per year, per month or one-off
- every date a real YYYY-MM-DD, End after Start, the notice deadline equal to the end
  minus the notice days
- at least one success criterion
- no em-dash and no en-dash
"""

import calendar
import datetime
import re
import sys

SECTIONS = ("Terms", "Scope", "Success criteria", "Stakeholders", "Ramp",
            "Commitments and special terms", "Definition of done")
TERMS = ("Start", "End", "Notice", "Value", "Owner", "Executive sponsor")
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
NOTICE = re.compile(r"^(\d+) days before the end(?:, by (\d{4}-\d{2}-\d{2}))?\.?$")
VALUE = re.compile(r"^\d[\d.,\s]*\s+(per year|per month|one-off)\b")
DASH = re.compile("[\u2014\u2013]")


def as_date(text):
    try:
        return datetime.date.fromisoformat(text.strip())
    except (ValueError, AttributeError):
        return None


def add_months(day, months):
    month = day.month - 1 + months
    year, month = day.year + month // 12, month % 12 + 1
    return datetime.date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def add_working_days(day, count):
    while count > 0:
        day += datetime.timedelta(days=1)
        if day.weekday() < 5:
            count -= 1
    return day


def offset(start, text):
    match = re.fullmatch(r"\+(\d+)(wd|d)", text.strip())
    if not match:
        return None
    count, unit = int(match.group(1)), match.group(2)
    return add_working_days(start, count) if unit == "wd" else start + datetime.timedelta(days=count)


def dates(argv):
    options, milestones = {}, []
    it = iter(argv)
    for token in it:
        if token in ("--start", "--months", "--end", "--notice"):
            options[token[2:]] = next(it, "")
        elif "=" in token:
            milestones.append(token.split("=", 1))
        else:
            print(f"charter: unknown argument {token}", file=sys.stderr)
            return 2
    start = as_date(options.get("start", ""))
    if start is None:
        print("charter: --start YYYY-MM-DD is required", file=sys.stderr)
        return 2
    if "end" in options:
        end = as_date(options["end"])
    elif options.get("months", "").isdigit():
        end = add_months(start, int(options["months"])) - datetime.timedelta(days=1)
    else:
        end = None
    print(f"start: {start.isoformat()}")
    print(f"end: {end.isoformat() if end else 'not stated'}")
    notice = options.get("notice", "")
    if notice.isdigit() and end:
        print(f"notice deadline: {(end - datetime.timedelta(days=int(notice))).isoformat()}, {notice} days before the end")
    elif notice.isdigit():
        print("notice deadline: /, no end date")
    for name, text in milestones:
        day = offset(start, text)
        if day is None:
            print(f"charter: offset {text} for {name} is not +Nwd or +Nd", file=sys.stderr)
            return 2
        print(f"{name}: {day.isoformat()}")
    return 0


def sections(text):
    """{heading: body} for every ## heading."""
    found, current = {}, None
    for line in text.splitlines():
        heading = re.match(r"^##\s+(.+?)\s*$", line)
        if heading:
            current = heading.group(1)
            found[current] = []
        elif current is not None:
            found[current].append(line)
    return found


def terms(lines):
    """{label: value} from the bullets of Terms, `- Label: value`."""
    found = {}
    for line in lines:
        match = re.match(r"^\s*[-*]\s+([^:]+):\s*(.*?)\s*$", line)
        if match:
            found[match.group(1).strip()] = match.group(2)
    return found


def check(text):
    findings = []
    body = sections(text)
    for name in SECTIONS:
        if name not in body:
            findings.append(f"missing section: ## {name}")
    given = terms(body.get("Terms", []))
    for label in TERMS:
        if label not in given:
            findings.append(f"Terms: missing line - {label}:")
    start = as_date(given.get("Start", ""))
    if "Start" in given and start is None:
        findings.append(f"Terms: Start is not a date: {given['Start']}")
    end_text = given.get("End", "")
    end = as_date(end_text)
    if "End" in given and end is None and not end_text.startswith("not stated"):
        findings.append(f"Terms: End is neither a date nor 'not stated': {end_text}")
    if start and end and end <= start:
        findings.append(f"Terms: End {end} is not after Start {start}")
    notice_text = given.get("Notice", "")
    match = NOTICE.match(notice_text)
    if "Notice" in given and not match and not notice_text.startswith("not stated"):
        findings.append(f"Terms: Notice is not 'N days before the end': {notice_text}")
    if match and match.group(2):
        deadline = as_date(match.group(2))
        if end and deadline != end - datetime.timedelta(days=int(match.group(1))):
            findings.append(f"Terms: notice deadline {match.group(2)} is not End minus {match.group(1)} days")
    if "Value" in given and not VALUE.match(given["Value"]):
        findings.append(f"Terms: Value is not a number then per year, per month or one-off: {given['Value']}")
    criteria = [line for line in body.get("Success criteria", [])
                if re.match(r"^\s*([-*]|\d+\.)\s+\S", line)
                or (line.startswith("|") and not re.match(r"^\|[\s|:-]+\|?\s*$", line))]
    rows = [line for line in criteria if not line.startswith("|")] + \
        [line for line in criteria if line.startswith("|")][1:]
    if "Success criteria" in body and not rows:
        findings.append("Success criteria: no criterion written")
    for number, line in enumerate(text.splitlines(), 1):
        for value in DATE.findall(line):
            if as_date(value) is None and value != "YYYY-MM-DD":
                findings.append(f"line {number}: {value} is not a real date")
        if DASH.search(line):
            findings.append(f"line {number}: an em-dash or en-dash")
    return findings


def main(argv):
    if argv[:1] == ["dates"]:
        return dates(argv[1:])
    if argv[:1] == ["check"] and len(argv) == 2:
        try:
            text = open(argv[1], encoding="utf-8").read()
        except OSError as error:
            print(f"charter: {error}", file=sys.stderr)
            return 2
        findings = check(text)
        print("\n".join(findings) if findings else "check: clean")
        return 2 if findings else 0
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
