"""Sort the people checked into movers, moves to check, promotions, no change and not found. Reads a CSV, never the network.

Columns: name, linkedin, source, old_company, old_domain, old_title, new_company, new_domain, new_title,
start_date, source_url, tool, and confirmed_by when a second source was read (optional).
- source says why the person is watched: champion, closed-won or customer.
- source_url is the page the new employer was read on; confirmed_by a second source that shows it.
- moved      the new domain differs from the old one, or the company name differs when a domain is missing,
             AND the new employer is named and read on the person's own profile (source_url is their
             linkedin) or shown by a second source (confirmed_by)
- to check   the same difference with neither, or a domain that changed under the same company name:
             a different domain alone never marks a move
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
OPTIONAL = ("confirmed_by",)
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


def same_url(a, b):
    key = lambda v: re.sub(r"^([a-z]+://)?(www\.)?", "", (v or "").strip().lower()).rstrip("/")
    return bool(key(a)) and key(a) == key(b)


def is_url(value):
    return (value or "").strip().lower().startswith(("http://", "https://"))


def same_name(row):
    return bool(company(row["old_company"])) and company(row["old_company"]) == company(row["new_company"])


def confirmed(row):
    """A named new employer, read on the person's own profile or shown by a second source."""
    if not row["new_company"].strip():
        return False
    on_profile = same_url(row["source_url"], row["linkedin"])
    second = is_url(row["confirmed_by"]) and not same_url(row["confirmed_by"], row["source_url"])
    return on_profile or second


def what_confirms(row):
    if same_name(row):
        return "only the domain changed, the company name did not"
    if not row["new_company"].strip():
        return "no employer named, only a domain"
    return "the employer on the profile, or a second source"


def classify(row):
    if not (row["new_company"].strip() or row["new_domain"].strip()):
        return "not found"
    old_d, new_d = domain(row["old_domain"]), domain(row["new_domain"])
    if old_d and new_d:
        changed = old_d != new_d
    else:
        changed = company(row["old_company"]) != company(row["new_company"])
    if changed:
        return "moved" if confirmed(row) and not same_name(row) else "to check"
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
        rows = [{k: (r.get(k) or "") for k in COLUMNS + OPTIONAL} for r in reader]
    groups = {"moved": [], "to check": [], "promoted": [], "same": [], "not found": []}
    for row in rows:
        groups[classify(row)].append(row)
    print("Checked: " + ", ".join(f"{len(v)} {k}" for k, v in groups.items()) + f", {len(rows)} in all")
    heads = {
        "moved": ("| Person | Watched as | Was at | Now at | Domain | Title | Since | Source | Flags |",
                  lambda r: [r["name"], r["source"], r["old_company"], r["new_company"], domain(r["new_domain"]),
                             r["new_title"], r["start_date"], r["source_url"], flags(r, since)]),
        "to check": ("| Person | Watched as | Was at | Now at, as read | Domain | Source | What would confirm it |",
                     lambda r: [r["name"], r["source"], r["old_company"], r["new_company"] or "/",
                                domain(r["new_domain"]) or "/", r["source_url"] or "/", what_confirms(r)]),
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
