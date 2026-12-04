#!/usr/bin/env python3
"""forecast.py, the arithmetic of forecast. Standard library only.

    forecast.py <deals.csv> --start YYYY-MM-DD --end YYYY-MM-DD
                --commit "<category>[,<category>]" --best "<category>[,<category>]"
                [--prob "<category>=<0..1>,..."] [--today YYYY-MM-DD]
                [--quiet-days 21] [--previous <earlier forecast .md>]

deals.csv carries deal, account, owner, stage, category, value, close_date,
last_activity, next_step, prior_close_date. value is a plain number; dates are
YYYY-MM-DD; next_step is the date of the next event booked with the deal's people,
empty when none is booked. An export that names the columns forecast_category and
amount is read as category and value.

Only the deals the period holds are counted: a close date between --start and --end,
or a close date already passed, which is overdue. The rest are left out and counted
on the last line, so an export of the whole pipeline gives the period's forecast.

Commit sums the --commit categories. Best case is commit plus the --best categories.
Pipeline sums every deal in the file. Weighted needs --prob for every category in
the file and prints / otherwise, because a probability nobody wrote is not invented.

The slip flags are the deterministic ones: overdue (close date passed), no next step
(nothing booked), next step after close, pushed (close date later than the
prior one or than the previous forecast), quiet (no activity for --quiet-days).

--previous reads the `## Deals` table of the earlier forecast file and prints what
changed: deals new, gone, and category, value or close date moved.
"""

import argparse
import csv
import datetime
import re
import sys


def as_date(value):
    try:
        return datetime.date.fromisoformat((value or "").strip()[:10])
    except ValueError:
        return None


def as_number(value):
    try:
        return float(re.sub(r"[\s,]", "", value or "") or 0)
    except ValueError:
        return 0.0


def money(value):
    return f"{value:,.0f}"


def names(text):
    return [n.strip().lower() for n in (text or "").split(",") if n.strip()]


def read_previous(path):
    """The rows of the `## Deals` table of an earlier forecast file, by deal name."""
    rows, header, inside = {}, None, False
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("## "):
                inside = line.strip() == "## Deals"
                header = None
                continue
            if not inside or not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if header is None:
                header = [c.lower() for c in cells]
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            row = dict(zip(header, cells))
            if row.get("deal"):
                rows[row["deal"]] = row
    return rows


def main(argv):
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("deals")
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--best", default="")
    parser.add_argument("--prob", default="")
    parser.add_argument("--today", default=datetime.date.today().isoformat())
    parser.add_argument("--quiet-days", type=int, default=21)
    parser.add_argument("--previous")
    args = parser.parse_args(argv)

    today, start, end = as_date(args.today), as_date(args.start), as_date(args.end)
    commit_set, best_set = set(names(args.commit)), set(names(args.best))
    prob = {}
    for pair in names(args.prob):
        key, _, value = pair.partition("=")
        prob[key.strip()] = as_number(value)
    previous = read_previous(args.previous) if args.previous else {}

    aliases = {"forecast_category": "category", "amount": "value"}
    with open(args.deals, newline="", encoding="utf-8") as handle:
        rows = [{aliases.get(k.strip().lower(), k.strip().lower()): (v or "").strip() for k, v in r.items() if k}
                for r in csv.DictReader(handle)]
    deals, outside = [], 0
    for row in rows:
        close = as_date(row.get("close_date"))
        if close and (start <= close <= end or close < today):
            deals.append(row)
        else:
            outside += 1

    totals, weighted_ok = {}, all(d.get("category", "").lower() in prob for d in deals) and bool(prob)
    for deal in deals:
        value, category = as_number(deal.get("value")), deal.get("category", "").lower()
        for owner in (deal.get("owner") or "/", "Total"):
            t = totals.setdefault(owner, {"commit": 0.0, "best": 0.0, "pipeline": 0.0, "weighted": 0.0, "deals": 0})
            t["pipeline"] += value
            t["deals"] += 1
            if category in commit_set:
                t["commit"] += value
                t["best"] += value
            elif category in best_set:
                t["best"] += value
            t["weighted"] += value * prob.get(category, 0)

    print(f"## Totals\n\nPeriod {start.isoformat()}, {end.isoformat()}, read on {today.isoformat()}. "
          f"Commit = {', '.join(sorted(commit_set))}. Best case adds {', '.join(sorted(best_set)) or '/'}.\n")
    print("| Owner | Deals | Commit | Best case | Pipeline | Weighted |")
    print("|---|---|---|---|---|---|")
    for owner in sorted(o for o in totals if o != "Total") + ["Total"]:
        t = totals.get(owner)
        if not t:
            continue
        weighted = money(t["weighted"]) if weighted_ok else "/"
        label = f"**{owner}**" if owner == "Total" else owner
        print(f"| {label} | {t['deals']} | {money(t['commit'])} | {money(t['best'])} | {money(t['pipeline'])} | {weighted} |")

    print("\n## Deals\n")
    print("| Deal | Owner | Stage | Category | Value | Close | Next step | Flags |")
    print("|---|---|---|---|---|---|---|---|")
    flagged = 0
    for deal in sorted(deals, key=lambda d: (d.get("close_date", ""), -as_number(d.get("value")))):
        close, nxt = as_date(deal.get("close_date")), as_date(deal.get("next_step"))
        flags = []
        if close and close < today:
            flags.append("overdue")
        if not nxt:
            flags.append("no next step")
        elif close and nxt > close:
            flags.append("next step after close")
        prior = as_date(deal.get("prior_close_date")) or as_date(previous.get(deal.get("deal", ""), {}).get("close"))
        if close and prior and close > prior:
            flags.append(f"pushed from {prior.isoformat()}")
        last = as_date(deal.get("last_activity"))
        if last and (today - last).days > args.quiet_days:
            flags.append(f"quiet {(today - last).days}d")
        flagged += bool(flags)
        print(f"| {deal.get('deal', '')} | {deal.get('owner', '') or '/'} | {deal.get('stage', '')} | {deal.get('category', '') or 'uncategorised'} | "
              f"{money(as_number(deal.get('value')))} | {deal.get('close_date', '') or '/'} | {deal.get('next_step', '') or '/'} | {', '.join(flags) or '/'} |")
    print(f"\n{flagged} of {len(deals)} deals carry at least one slip flag.")
    if outside:
        print(f"{outside} deals of the file close after the period or carry no close date, left out.")

    if args.previous:
        print(f"\n## Changed since {args.previous.rsplit('/', 1)[-1]}\n")
        current = {d.get("deal", ""): d for d in deals}
        lines = []
        for name in sorted(set(current) - set(previous)):
            lines.append(f"- new: {name}, {current[name].get('category', '') or 'uncategorised'}, {money(as_number(current[name].get('value')))}")
        for name in sorted(set(previous) - set(current)):
            lines.append(f"- gone: {name}, was {previous[name].get('category', '')}, {previous[name].get('value', '')}")
        for name in sorted(set(current) & set(previous)):
            now, then = current[name], previous[name]
            if now.get("category", "").lower() != then.get("category", "").lower():
                lines.append(f"- {name}: category {then.get('category', '')} to {now.get('category', '')}")
            if abs(as_number(now.get("value")) - as_number(then.get("value"))) >= 1:
                lines.append(f"- {name}: value {then.get('value', '')} to {money(as_number(now.get('value')))}")
            if (now.get("close_date") or "") != (then.get("close") or ""):
                lines.append(f"- {name}: close {then.get('close', '')} to {now.get('close_date', '')}")
        print("\n".join(lines) if lines else "Nothing moved.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
