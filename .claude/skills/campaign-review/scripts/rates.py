#!/usr/bin/env python3
"""rates.py, the numbers and the verdicts of campaign-review. Standard library only.

    rates.py <sends.csv> [--campaign NAME] [--by segment,signal,angle,touch]
             [--min-accounts 30] [--min-cell 20] [--keep-at 0.02]
             [--max-bounce 0.05] [--max-optout 0.02]

sends.csv holds one row per send, with the columns

    campaign, contact, company, touch, status                        required
    segment, signal, angle, channel, date, reply_date, class         optional

status is sent or bounced. A reply sits on the row of the send it answered, with its
reply_date and the class reply-handler gave it. Four classes carry a rule here: interested
and referral are positive, unsubscribe is an opt-out, out of office and not a reply are not
replies. Every other class (objection, not now, question, not interested, wrong person,
data source, and any class added later) is a reply that is not positive. A reply with no
class is unclassed.

Per contact, inside one campaign:
- reached: at least one send that did not bounce.
- the first reply is the earliest that is not out of office and not a reply. Only it is
  scored: what follows is the conversation.
- positive: the first reply is interested or referral.
- opt-out: any reply classed unsubscribe.

Accounts touched are the distinct companies of the contacts reached, and the headline is
positive replies per account touched. Segment and signal belong to the contact, angle,
touch and channel to the send: a reply counts for the value of the row it sits on, and
the base of a value is every contact reached by a send carrying it.

The verdict, per campaign, is the first rule that holds:
1. stop, more than --max-bounce of the contacts sent bounced: delivery comes first
2. stop, more than --max-optout of the contacts reached opted out
3. keep, too early: fewer accounts touched than --min-accounts
4. keep, positive replies per account touched at or above --keep-at
5. stop, no positive reply from twice --min-accounts accounts or more
6. change, with the layer the replies point at: segment or signal when most replies say no
   (objection, not interested, wrong person, data source, unsubscribe), angle or offer
   otherwise

A cell with fewer contacts reached than --min-cell is marked small: no conclusion is drawn
from it. Exit 0 with markdown tables on stdout, exit 2 when a required column is missing
or no row is left to read.
"""

import argparse
import csv
import sys

REQUIRED = ("campaign", "contact", "company", "touch", "status")
DIMENSIONS = ("segment", "signal", "angle", "touch", "channel")
CONTACT_LEVEL = ("campaign", "segment", "signal")
POSITIVE = {"interested", "referral"}
NOT_SCORED = {"out of office", "not a reply"}
OPT_OUT = "unsubscribe"
SAYS_NO = {"objection", "not interested", "wrong person", "data source", "unsubscribe"}
CLASS_ORDER = ("interested", "referral", "question", "not now", "objection", "not interested",
               "wrong person", "data source", "unsubscribe", "unclassed", "out of office", "not a reply")


def clean(text):
    return (text or "").strip()


def read(path):
    """(header, rows), every key lowered and every value stripped."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        header = [clean(h).lower() for h in (reader.fieldnames or [])]
        rows = [{clean(k).lower(): clean(v) for k, v in row.items() if k} for row in reader]
    return header, rows


def touch_key(value):
    try:
        return (0, float(value), "")
    except ValueError:
        return (1, 0.0, value)


def reply_class(row):
    """The class of the reply on this row, or None when the row holds no reply."""
    if not (row.get("reply_date") or row.get("class")):
        return None
    return row.get("class", "").lower() or "unclassed"


def first_value(rows, column):
    for row in rows:
        if row.get(column):
            return row[column]
    return "/"


def score(rows):
    """One contact of one campaign, read from its sends."""
    replies = []
    for order, row in enumerate(rows):
        kind = reply_class(row)
        if kind is not None:
            replies.append((row.get("reply_date") or "9999", touch_key(row["touch"]), order, kind, row))
    replies.sort(key=lambda item: item[:3])
    scored = [item for item in replies if item[3] not in NOT_SCORED]
    first = scored[0] if scored else None
    shown = first[3] if first else (replies[0][3] if replies else None)
    return {
        "rows": rows,
        "reached": any(row["status"].lower() != "bounced" for row in rows),
        "company": first_value(rows, "company"),
        "campaign": rows[0]["campaign"],
        "segment": first_value(rows, "segment"),
        "signal": first_value(rows, "signal"),
        "first": first[3] if first else None,
        "first_row": first[4] if first else None,
        "opt_out_row": next((item[4] for item in replies if item[3] == OPT_OUT), None),
        "shown": shown,
    }


class Cell:
    def __init__(self):
        self.sent = 0
        self.bounced = 0
        self.reached = 0
        self.accounts = set()
        self.replies = 0
        self.positive = 0
        self.says_no = 0
        self.opt_outs = 0
        self.unclassed = 0


def tally(contacts, dimension):
    """{value: Cell} for one dimension."""
    cells = {}
    for contact in contacts:
        if dimension in CONTACT_LEVEL:
            values = [contact[dimension]]
        else:
            values = []
            for row in contact["rows"]:
                value = row.get(dimension) or "/"
                if value not in values:
                    values.append(value)
        for value in values:
            if dimension in CONTACT_LEVEL:
                carrying = contact["rows"]
            else:
                carrying = [row for row in contact["rows"] if (row.get(dimension) or "/") == value]
            cell = cells.setdefault(value, Cell())
            cell.sent += 1
            if not any(row["status"].lower() != "bounced" for row in carrying):
                cell.bounced += 1
                continue
            cell.reached += 1
            cell.accounts.add(contact["company"].lower())
            row = contact["first_row"]
            if row is not None and (dimension in CONTACT_LEVEL or (row.get(dimension) or "/") == value):
                cell.replies += 1
                cell.positive += contact["first"] in POSITIVE
                cell.says_no += contact["first"] in SAYS_NO
                cell.unclassed += contact["first"] == "unclassed"
            row = contact["opt_out_row"]
            if row is not None and (dimension in CONTACT_LEVEL or (row.get(dimension) or "/") == value):
                cell.opt_outs += 1
    return cells


def pct(part, whole):
    return "/" if not whole else f"{100.0 * part / whole:.1f}% ({part}/{whole})"


def verdict(cell, limits):
    accounts = len(cell.accounts)
    if cell.sent and cell.bounced / cell.sent > limits.max_bounce:
        return "stop", (f"delivery: {pct(cell.bounced, cell.sent)} bounced, fix the list and the "
                        "sending before reading the message")
    if cell.reached and cell.opt_outs / cell.reached > limits.max_optout:
        return "stop", f"opt-outs at {pct(cell.opt_outs, cell.reached)}, above {limits.max_optout:.1%}"
    if accounts < limits.min_accounts:
        return "keep", (f"too early: {accounts} of {limits.min_accounts} accounts touched, "
                        "keep sending unchanged")
    if cell.positive / accounts >= limits.keep_at:
        return "keep", (f"{pct(cell.positive, accounts)} positive per account touched, at or above "
                        f"{limits.keep_at:.1%}")
    if cell.positive == 0 and accounts >= 2 * limits.min_accounts:
        return "stop", f"no positive reply from {accounts} accounts touched"
    if cell.replies and cell.unclassed * 2 >= cell.replies:
        layer = "half the replies are unclassed: class them with reply-handler before reading the layer"
    elif cell.replies >= 3 and cell.says_no * 2 > cell.replies:
        layer = "they answer and say no: test the segment or the signal"
    else:
        layer = "few answer: test the angle or the offer"
    return "change", (f"{pct(cell.positive, accounts)} positive per account touched, under "
                      f"{limits.keep_at:.1%}; {layer}")


def ordered(cells, dimension):
    if dimension == "touch":
        return sorted(cells, key=touch_key)
    return sorted(cells, key=lambda value: (value == "/", value.lower()))


def numbers(cell):
    accounts = len(cell.accounts)
    return [str(accounts), str(cell.reached), str(cell.replies), str(cell.positive),
            pct(cell.positive, accounts), pct(cell.replies, cell.reached), pct(cell.opt_outs, cell.reached)]


def report(contacts, dimensions, limits):
    lines = ["## Campaigns", "",
             "| Campaign | Accounts | Reached | Replies | Positive | Positive per account | Reply rate "
             "| Opt-outs | Bounced | Verdict | Why |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    campaigns = tally(contacts, "campaign")
    for name in ordered(campaigns, "campaign"):
        cell = campaigns[name]
        decision, why = verdict(cell, limits)
        lines.append("| " + " | ".join([name] + numbers(cell) + [pct(cell.bounced, cell.sent), decision, why]) + " |")
    for dimension in dimensions:
        cells = tally(contacts, dimension)
        lines += ["", f"## By {dimension}", "",
                  f"| {dimension.capitalize()} | Accounts | Reached | Replies | Positive | Positive per account "
                  "| Reply rate | Opt-outs | Cell |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for value in ordered(cells, dimension):
            cell = cells[value]
            size = "small" if cell.reached < limits.min_cell else "ok"
            lines.append("| " + " | ".join([value] + numbers(cell) + [size]) + " |")
    counts = {}
    for contact in contacts:
        if contact["shown"] is not None:
            counts[contact["shown"]] = counts.get(contact["shown"], 0) + 1
    lines += ["", "## Classes", "", "| Class | Contacts |", "|---|---|"]
    for kind in CLASS_ORDER + tuple(sorted(k for k in counts if k not in CLASS_ORDER)):
        if kind in counts:
            lines.append(f"| {kind} | {counts[kind]} |")
    lines += ["", (f"Thresholds: min accounts {limits.min_accounts}, min cell {limits.min_cell}, keep at "
                   f"{limits.keep_at:.1%} positive per account touched, max bounce {limits.max_bounce:.1%}, "
                   f"max opt-out {limits.max_optout:.1%}.")]
    unclassed = counts.get("unclassed", 0)
    if unclassed:
        lines.append(f"Unclassed replies: {unclassed}. The positive counts are a floor until reply-handler "
                     "classes them.")
    return "\n".join(lines)


def main(argv):
    parser = argparse.ArgumentParser(description="The numbers and the verdicts of campaign-review.")
    parser.add_argument("sends")
    parser.add_argument("--campaign")
    parser.add_argument("--by", default="segment,signal,angle,touch")
    parser.add_argument("--min-accounts", type=int, default=30)
    parser.add_argument("--min-cell", type=int, default=20)
    parser.add_argument("--keep-at", type=float, default=0.02)
    parser.add_argument("--max-bounce", type=float, default=0.05)
    parser.add_argument("--max-optout", type=float, default=0.02)
    args = parser.parse_args(argv)

    dimensions = [d.strip().lower() for d in args.by.split(",") if d.strip()]
    unknown = [d for d in dimensions if d not in DIMENSIONS]
    if unknown:
        print(f"rates: unknown dimension {', '.join(unknown)}, expected {', '.join(DIMENSIONS)}", file=sys.stderr)
        return 2
    try:
        header, rows = read(args.sends)
    except OSError as error:
        print(f"rates: {error}", file=sys.stderr)
        return 2
    missing = [column for column in REQUIRED if column not in header]
    if missing:
        print(f"rates: missing column {', '.join(missing)}", file=sys.stderr)
        return 2
    if args.campaign:
        rows = [row for row in rows if row["campaign"].lower() == args.campaign.strip().lower()]
    rows = [row for row in rows if row["campaign"] and (row["contact"] or row["company"])]
    if not rows:
        what = f"for campaign {args.campaign}" if args.campaign else "with a campaign and a contact"
        print(f"rates: no row {what}", file=sys.stderr)
        return 2
    groups = {}
    for row in rows:
        groups.setdefault((row["campaign"], (row["contact"] or row["company"]).lower()), []).append(row)
    contacts = [score(group) for group in groups.values()]
    print(report(contacts, dimensions, args))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
