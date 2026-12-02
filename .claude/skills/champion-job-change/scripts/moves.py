"""Sort the people checked into movers, promotions, no change and not found. Reads a CSV, never the network.

Columns: name, linkedin, source, old_company, old_domain, old_title, new_company, new_domain, new_title,
start_date, source_url, tool.
- source says why the person is watched: champion, closed-won or customer.
- moved      the new domain differs from the old one, or the company name differs when a domain is missing
- promoted   same company, a different title
- same       same company, same title or no title read
- not found  no current company read
A move whose start date is before --since is kept and marked `before window`. A move with no source_url
is marked `unsourced`, and the report never presents it as a fact.

Usage: python3 moves.py job-changes.csv [--since YYYY-MM-DD]
Prints the counts and one markdown table per group.
"""
import argparse
import csv
import datetime
import re
import sys

COLUMNS = ("name", "linkedin", "source", "old_company", "old_domain", "old_title", "new_company", "new_domain",
           "new_title", "start_date", "source_url", "tool")
LEGAL = re.compile(r"\b(s\.?p\.?a|s\.?r\.?l|inc|ltd|llc|gmbh|sas|sa|bv|ag|plc|limited|group)\b\.?", re.I)


def domain(value):
    value = (value or "").strip().lower()
    value = re.sub(r"^[a-z]+://", "", value)
    value = value.split("/")[0]
    return value[4:] if value.startswith("www.") else value


def company(value):
    value = LEGAL.sub("", (value or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def title(value):
    return re.sub(r"\s+", " ", (value or "").strip().lower())


def classify(row):
    if not (row["new_company"].strip() or row["new_domain"].strip()):
        return "not found"
    old_d, new_d = domain(row["old_domain"]), domain(row["new_domain"])
    if old_d and new_d:
        moved = old_d != new_d
    else:
        moved = company(row["old_company"]) != company(row["new_company"])
    if moved:
        return "moved"
    if row["new_title"].strip() and title(row["new_title"]) != title(row["old_title"]):
        return "promoted"
    return "same"


def flags(row, since):
    out = []
    try:
        start = datetime.date.fromisoformat(row["start_date"].strip())
    except ValueError:
        start = None
    if since and start and start < since:
        out.append("before window")
    if not row["source_url"].strip().lower().startswith(("http://", "https://")):
        out.append("unsourced")
    return ", ".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv")
    parser.add_argument("--since", default="")
    args = parser.parse_args()
    since = datetime.date.fromisoformat(args.since) if args.since else None
    with open(args.csv, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"moves.py: missing columns {', '.join(missing)}")
        rows = [{k: (r.get(k) or "") for k in COLUMNS} for r in reader]
    groups = {"moved": [], "promoted": [], "same": [], "not found": []}
    for row in rows:
        groups[classify(row)].append(row)
    print("Checked: " + ", ".join(f"{len(v)} {k}" for k, v in groups.items()) + f", {len(rows)} in all")
    heads = {
        "moved": ("| Person | Watched as | Was at | Now at | Domain | Title | Since | Source | Flags |",
                  lambda r: [r["name"], r["source"], r["old_company"], r["new_company"], domain(r["new_domain"]),
                             r["new_title"], r["start_date"], r["source_url"], flags(r, since)]),
        "promoted": ("| Person | Watched as | At | Was | Now | Since | Source | Flags |",
                     lambda r: [r["name"], r["source"], r["old_company"], r["old_title"], r["new_title"],
                                r["start_date"], r["source_url"], flags(r, since)]),
        "same": ("| Person | Watched as | At |", lambda r: [r["name"], r["source"], r["old_company"]]),
        "not found": ("| Person | Watched as | Was at |", lambda r: [r["name"], r["source"], r["old_company"]]),
    }
    for name, (head, cells) in heads.items():
        print(f"\n### {name.capitalize()}\n")
        if not groups[name]:
            print("none")
            continue
        print(head)
        print("|" + "|".join("---" for _ in head.strip("|").split("|")) + "|")
        for row in groups[name]:
            print("| " + " | ".join(cells(row)) + " |")


if __name__ == "__main__":
    main()
