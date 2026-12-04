#!/usr/bin/env python3
"""Stop 2 of icp-builder: what the won deals share, counted, inside a slice or across all of them.

    python3 cohort.py --deals deals.csv --since 2025-11-22 [--where field=value ...] [--clusters]

Reads one row per closed deal and prints a markdown brief: how many deals, how many in
the slice, and per field the values with their won and lost counts and the win rate;
then the median cycle and value of won and lost. With --clusters it also prints the
five most frequent combinations of industry, headcount and country among the won deals,
the material for candidate segments when the operator named none.

A slice under five won deals is flagged `small`: every criterion read from it is a
hypothesis with its count. The columns are in schemas/deals.md beside this folder.
Standard library only. Exit 0 on success, 2 on an input it cannot read, with the line named.
"""
import argparse
import csv
import datetime as dt
import statistics
import sys
from collections import Counter

COLUMNS = ("deal_id", "company", "domain", "outcome", "industry", "headcount", "country",
           "funding_stage", "value", "created", "closed", "signer_role", "source")
FIELDS = ("industry", "headcount", "country", "funding_stage", "signer_role", "source")
SMALL = 5


def fail(message):
    print(f"cohort.py: {message}", file=sys.stderr)
    sys.exit(2)


def day(value, where):
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        fail(f"{where}: date `{value}` is not YYYY-MM-DD")


def read(path, since):
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                fail(f"{path} lacks the columns {', '.join(missing)}")
            rows = []
            for n, row in enumerate(reader, start=2):
                row = {k: (v or "").strip() for k, v in row.items()}
                if row["outcome"].lower() not in ("won", "lost"):
                    fail(f"{path}:{n} outcome `{row['outcome']}`, expected won or lost")
                row["outcome"] = row["outcome"].lower()
                row["_closed"] = day(row["closed"], f"{path}:{n}")
                row["_created"] = day(row["created"], f"{path}:{n}") if row["created"] else None
                if row["value"]:
                    try:
                        row["_value"] = float(row["value"])
                    except ValueError:
                        fail(f"{path}:{n} value `{row['value']}` is not a number")
                else:
                    row["_value"] = None
                if row["_closed"] >= since:
                    rows.append(row)
            return rows
    except OSError as error:
        fail(f"{path} unreadable, {error}")


def median(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def fmt(value, unit=""):
    if value is None:
        return "/"
    return f"{value:,.0f}{unit}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--deals", required=True)
    parser.add_argument("--since", required=True)
    parser.add_argument("--where", action="append", default=[])
    parser.add_argument("--clusters", action="store_true")
    args = parser.parse_args()

    since = day(args.since, "--since")
    rows = read(args.deals, since)
    filters = []
    for item in args.where:
        if "=" not in item:
            fail(f"--where `{item}` is not field=value")
        field, value = item.split("=", 1)
        if field not in COLUMNS:
            fail(f"--where field `{field}` is not a column")
        filters.append((field, value.strip()))
    slice_rows = [r for r in rows if all(r[f].lower() == v.lower() for f, v in filters)]

    won = [r for r in slice_rows if r["outcome"] == "won"]
    lost = [r for r in slice_rows if r["outcome"] == "lost"]
    all_won = sum(1 for r in rows if r["outcome"] == "won")
    out = ["## Cohort", ""]
    out.append(f"Deals closed since {since.isoformat()}: {len(rows)}, {all_won} won and {len(rows) - all_won} lost.")
    label = ", ".join(f"{f} = {v}" for f, v in filters) or "every closed deal"
    size = " `small`: every criterion read from it is a hypothesis with its count." if len(won) < SMALL else ""
    out.append(f"Slice, {label}: {len(slice_rows)} deals, {len(won)} won and {len(lost)} lost.{size}")

    for field in FIELDS:
        counts_won = Counter(r[field] or "/" for r in won)
        counts_lost = Counter(r[field] or "/" for r in lost)
        if not counts_won and not counts_lost:
            continue
        out += ["", f"### {field}", "", "| Value | Won | Lost | Win rate |", "|---|---|---|---|"]
        for value in sorted(set(counts_won) | set(counts_lost),
                            key=lambda v: (-counts_won[v], -counts_lost[v], v)):
            w, l = counts_won[value], counts_lost[value]
            rate = f"{100 * w / (w + l):.0f}%" if (w + l) else "/"
            out.append(f"| {value} | {w} | {l} | {rate} |")

    def cycle(group):
        return median([(r["_closed"] - r["_created"]).days for r in group if r["_created"]])

    out += ["", "### Cycle and value", "", "| | Deals | Median cycle, days | Median value |", "|---|---|---|---|"]
    out.append(f"| won | {len(won)} | {fmt(cycle(won))} | {fmt(median([r['_value'] for r in won]))} |")
    out.append(f"| lost | {len(lost)} | {fmt(cycle(lost))} | {fmt(median([r['_value'] for r in lost]))} |")

    if args.clusters:
        combos = Counter((r["industry"] or "/", r["headcount"] or "/", r["country"] or "/")
                         for r in rows if r["outcome"] == "won")
        out += ["", "### Clusters of won deals", "", "| Industry | Headcount | Country | Won |", "|---|---|---|---|"]
        for (industry, headcount, country), n in combos.most_common(5):
            out.append(f"| {industry} | {headcount} | {country} | {n} |")

    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
