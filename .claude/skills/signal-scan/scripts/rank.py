"""Rank the signals a scan found, account by account. Reads a CSV, never the network.

Columns: account, domain, signal, family, pattern, heat, event_date, url, system, closes.
- heat is the value the signal library gives the row: hot, warm or discovery.
- system is where the signal was read (press, job board, the account's site, the CRM...):
  two signals on one account read in two different systems make a combination.
- closes is yes for an event the buying triggers page lists as closing the window.

A signal is kept only when it carries a YYYY-MM-DD event date inside the window and an
http(s) URL. The rest is dropped and counted by reason, so the report says what it threw away.

Rank: accounts with a closing event last, then combinations before single signals, then the
heat points (hot 3, warm 2, discovery 1), then the newest event date.

Usage: python3 rank.py signals.csv [--today YYYY-MM-DD] [--window DAYS]
Prints the ranked table, the kept signals and the dropped counts as markdown.
"""
import argparse
import csv
import datetime
import sys

HEAT_POINTS = {"hot": 3, "warm": 2, "discovery": 1}
COLUMNS = ("account", "domain", "signal", "family", "pattern", "heat", "event_date", "url", "system", "closes")


def parse_date(value):
    try:
        return datetime.date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"rank.py: missing columns {', '.join(missing)}")
        return [{k: (row.get(k) or "").strip() for k in COLUMNS} for row in reader]


def triage(rows, today, window):
    oldest = today - datetime.timedelta(days=window)
    kept, dropped, seen = [], {"no date": 0, "no URL": 0, "future date": 0, "stale": 0, "duplicate": 0}, set()
    for row in rows:
        when = parse_date(row["event_date"])
        if when is None:
            dropped["no date"] += 1
            continue
        if not row["url"].lower().startswith(("http://", "https://")):
            dropped["no URL"] += 1
            continue
        if when > today:
            dropped["future date"] += 1
            continue
        if when < oldest:
            dropped["stale"] += 1
            continue
        key = (row["domain"].lower() or row["account"].lower(), row["url"])
        if key in seen:
            dropped["duplicate"] += 1
            continue
        seen.add(key)
        row["date"] = when
        row["points"] = HEAT_POINTS.get(row["heat"].lower(), 1)
        row["closing"] = row["closes"].lower() in ("yes", "y", "true", "1")
        kept.append(row)
    return kept, dropped


def rank(kept):
    accounts = {}
    for row in kept:
        key = row["domain"].lower() or row["account"].lower()
        acc = accounts.setdefault(key, {"account": row["account"], "domain": row["domain"], "rows": []})
        acc["rows"].append(row)
    ranked = []
    for acc in accounts.values():
        opening = [r for r in acc["rows"] if not r["closing"]]
        systems = {r["system"].lower() for r in opening if r["system"]}
        acc["closing"] = any(r["closing"] for r in acc["rows"])
        acc["score"] = sum(r["points"] for r in opening)
        acc["newest"] = max(r["date"] for r in acc["rows"])
        if acc["closing"]:
            acc["verdict"] = "window closing"
        elif len(systems) >= 2:
            acc["verdict"] = "combination"
        else:
            acc["verdict"] = "single"
        ranked.append(acc)
    ranked.sort(key=lambda a: (a["closing"], a["verdict"] != "combination", -a["score"],
                               -a["newest"].toordinal(), a["account"].lower()))
    return ranked


def render(ranked, dropped, today, window):
    out = [f"Window: {today - datetime.timedelta(days=window)} to {today}", "",
           "| Rank | Account | Domain | Verdict | Score | Signals | Newest |",
           "|---|---|---|---|---|---|---|"]
    for i, acc in enumerate(ranked, 1):
        out.append(f"| {i} | {acc['account']} | {acc['domain']} | {acc['verdict']} | {acc['score']} | "
                   f"{len(acc['rows'])} | {acc['newest']} |")
    out += ["", "| Account | Event date | Signal | Family | Pattern | Heat | System | Source |",
            "|---|---|---|---|---|---|---|---|"]
    for acc in ranked:
        for r in sorted(acc["rows"], key=lambda r: r["date"], reverse=True):
            label = r["signal"] + (" (closes the window)" if r["closing"] else "")
            out.append(f"| {acc['account']} | {r['date']} | {label} | {r['family']} | {r['pattern']} | "
                       f"{r['heat']} | {r['system']} | {r['url']} |")
    out += ["", "Dropped: " + ", ".join(f"{n} {k}" for k, n in dropped.items() if n) if any(dropped.values())
            else "Dropped: none"]
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv")
    parser.add_argument("--today", default=datetime.date.today().isoformat())
    parser.add_argument("--window", type=int, default=30)
    args = parser.parse_args(argv)
    today = parse_date(args.today)
    if today is None:
        sys.exit("rank.py: --today must be YYYY-MM-DD")
    kept, dropped = triage(load(args.csv), today, args.window)
    print(render(rank(kept), dropped, today, args.window))


if __name__ == "__main__":
    main()
