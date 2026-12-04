#!/usr/bin/env python3
"""Stop 4 of engagement-tracker: the arithmetic, from two CSV files and the page's rules.

    python3 engagement.py --accounts accounts.csv --touches touches.csv \
        --window 90 --today 2026-11-22 [--scoring scoring.json] \
        [--previous <last engagement file>] [--payload payload.json]

With --scoring the run is `scored`: points per outcome, caps per person and outcome,
the people summed into the account, the stage by lower bound, the override the page
declares. Without it the run is `ranked`: touches from their side, then the date of
the last one, and no stage at all.

Prints the report body in markdown: who moved since the previous file, then the table.
With --payload, writes the changed stages as JSON for sync, scored mode only.

The column shapes are in schemas/scoring.md beside this folder. Standard library only.
Exit 0 on success, 2 on an input it cannot read, with the line named.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import re
import sys
from collections import defaultdict

ACCOUNT_COLUMNS = ("domain", "name", "open_deal")
TOUCH_COLUMNS = ("domain", "person", "channel", "outcome", "direction", "date", "source")


def fail(message):
    print(f"engagement.py: {message}", file=sys.stderr)
    sys.exit(2)


def read_csv(path, columns):
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            missing = [c for c in columns if c not in (reader.fieldnames or [])]
            if missing:
                fail(f"{path} lacks the columns {', '.join(missing)}")
            return [(n, {k: (v or "").strip() for k, v in row.items()})
                    for n, row in enumerate(reader, start=2)]
    except OSError as error:
        fail(f"{path} unreadable, {error}")


def parse_date(value, where):
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        fail(f"{where}: date `{value}` is not YYYY-MM-DD")


def yes(value):
    return value.lower() in ("yes", "y", "true", "1")


def load_scoring(path):
    try:
        rules = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        fail(f"{path} unreadable, {error}")
    stages = sorted(rules.get("stages", []), key=lambda s: s["min"])
    if not stages:
        fail(f"{path} declares no stage with a lower bound")
    points = {}
    for row in rules.get("outcomes", []):
        key = (row["channel"].lower(), row["outcome"].lower())
        points[key] = (row["points"], row.get("cap"))
    return stages, points, rules.get("override")


def previous_table(path):
    """Domain to (stage, their touches) from the `## Accounts` table of an earlier run."""
    if not path:
        return None, {}
    p = pathlib.Path(path)
    if not p.exists():
        fail(f"previous file {path} does not exist")
    date = re.search(r"(\d{4}-\d{2}-\d{2})", p.name)
    lines = p.read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == "## Accounts")
    except StopIteration:
        return (date.group(1) if date else p.name), {}
    header, rows = None, {}
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set(cells[0]) <= set("-: "):
            continue
        row = dict(zip(header, cells))
        domain = row.get("domain", "")
        if domain:
            theirs = row.get("their touches", "")
            rows[domain] = (row.get("stage", ""), int(theirs) if theirs.isdigit() else None)
    return (date.group(1) if date else p.name), rows


def compute(args):
    today = parse_date(args.today, "--today")
    since = today - dt.timedelta(days=args.window)
    accounts = {}
    for n, row in read_csv(args.accounts, ACCOUNT_COLUMNS):
        if not row["domain"]:
            fail(f"{args.accounts}:{n} has no domain")
        accounts[row["domain"].lower()] = {
            "name": row["name"] or row["domain"], "open_deal": yes(row["open_deal"]),
            "touches": [], "ahead": []}
    outside = 0
    for n, row in read_csv(args.touches, TOUCH_COLUMNS):
        when = parse_date(row["date"], f"{args.touches}:{n}")
        if row["direction"] not in ("in", "out"):
            fail(f"{args.touches}:{n} direction is `{row['direction']}`, expected in or out")
        account = accounts.get(row["domain"].lower())
        if account is None:
            outside += 1
            continue
        row["when"] = when
        if when > today:
            account["ahead"].append(row)
        elif when > since:
            account["touches"].append(row)
    return today, accounts, outside


def score_account(account, points, override):
    capped = defaultdict(int)
    total, unscored = 0, 0
    for t in account["touches"]:
        if t["direction"] != "in":
            continue  # our own action is never scored, only what they did
        key = (t["channel"].lower(), t["outcome"].lower())
        if key not in points:
            unscored += 1
            continue
        value, cap = points[key]
        bucket = (t["person"].lower(), key)
        if cap is not None and capped[bucket] >= cap:
            continue
        capped[bucket] += 1
        total += value
    forced = False
    if override:
        wanted = override.get("outcome", "").lower()
        pool = account["touches"] + account["ahead"]
        has_meeting = any(t["outcome"].lower() == wanted for t in pool)
        needs_deal = override.get("open_deal", True)
        forced = has_meeting and (account["open_deal"] or not needs_deal)
    return total, unscored, forced


def stage_for(score, stages):
    current = stages[0]["name"]
    for stage in stages:
        if score >= stage["min"]:
            current = stage["name"]
    return current


def by_channel(touches):
    counts = defaultdict(lambda: [0, 0])
    for t in touches:
        counts[t["channel"].lower()][0 if t["direction"] == "in" else 1] += 1
    return " · ".join(f"{c} {i}/{o}" for c, (i, o) in sorted(counts.items())) or "/"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--accounts", required=True)
    parser.add_argument("--touches", required=True)
    parser.add_argument("--window", required=True, type=int)
    parser.add_argument("--today", required=True)
    parser.add_argument("--scoring")
    parser.add_argument("--previous")
    parser.add_argument("--payload")
    args = parser.parse_args()
    if args.payload and not args.scoring:
        fail("--payload needs --scoring: a ranked run assigns no stage to write")

    today, accounts, outside = compute(args)
    scored = bool(args.scoring)
    stages, points, override = load_scoring(args.scoring) if scored else ([], {}, None)
    order = [s["name"] for s in stages]
    if override and override.get("stage") and override["stage"] not in order:
        order.append(override["stage"])
    prev_date, prev = previous_table(args.previous)

    rows = []
    for domain, a in accounts.items():
        theirs = [t for t in a["touches"] if t["direction"] == "in"]
        ours = [t for t in a["touches"] if t["direction"] == "out"]
        last_in = max((t["when"] for t in theirs), default=None)
        people = len({t["person"].lower() for t in theirs if t["person"]})
        row = {"domain": domain, "name": a["name"], "theirs": len(theirs), "ours": len(ours),
               "last_in": last_in, "people": people, "channels": by_channel(a["touches"]),
               "booked": any(True for _ in a["ahead"])}
        if scored:
            total, unscored, forced = score_account(a, points, override)
            row["score"], row["unscored"] = total, unscored
            row["stage"] = override["stage"] if forced else stage_for(total, stages)
        rows.append(row)

    if scored:
        rank = {name: i for i, name in enumerate(order)}
        rows.sort(key=lambda r: (-rank.get(r["stage"], -1), -r["score"], r["name"].lower()))
    else:
        rows.sort(key=lambda r: (-r["theirs"], -(r["last_in"].toordinal() if r["last_in"] else 0),
                                 -r["ours"], r["name"].lower()))

    moves, payload = [], []
    for r in rows:
        before = prev.get(r["domain"])
        if scored:
            now = r["stage"]
            if before is None or not before[0]:
                was, move = "/", "new"
            else:
                was = before[0]
                delta = rank.get(now, -1) - rank.get(was, -1)
                move = "up" if delta > 0 else "down" if delta < 0 else ""
            if move:
                moves.append((r, was, now, move))
            if move and was != now:
                payload.append({"domain": r["domain"], "name": r["name"],
                                "stage_before": None if was == "/" else was, "stage_now": now})
        else:
            if before is None or before[1] is None:
                was, move = "/", "new"
            else:
                was = str(before[1])
                move = "up" if r["theirs"] > before[1] else "down" if r["theirs"] < before[1] else ""
            if move:
                moves.append((r, was, str(r["theirs"]), move))

    out = []
    label = "stage" if scored else "their touches"
    if prev_date:
        out.append(f"## Moved since {prev_date}")
    else:
        out.append("## Moved")
    out.append("")
    if not prev_date:
        out.append("No previous run: every account is new, and the next run is read against this one.")
    elif not moves:
        out.append("Nothing moved.")
    else:
        out.append(f"| Account | Domain | Before, {label} | Now, {label} | Move |")
        out.append("|---|---|---|---|---|")
        for r, was, now, move in sorted(moves, key=lambda m: ("up", "down", "new").index(m[3])):
            out.append(f"| {r['name']} | {r['domain']} | {was} | {now} | {move} |")
    out.append("")
    out.append("## Accounts")
    out.append("")
    if scored:
        out.append("| # | Account | Domain | People | Their touches | Our touches | By channel, theirs/ours | Last from them | Score | Unscored touches | Stage |")
        out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    else:
        out.append("| # | Account | Domain | People | Their touches | Our touches | By channel, theirs/ours | Last from them | Meeting booked |")
        out.append("|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, start=1):
        last = r["last_in"].isoformat() if r["last_in"] else "/"
        cells = [str(i), r["name"], r["domain"], str(r["people"]), str(r["theirs"]),
                 str(r["ours"]), r["channels"], last]
        if scored:
            cells += [str(r["score"]), str(r["unscored"]), r["stage"]]
        else:
            cells += ["yes" if r["booked"] else "no"]
        out.append("| " + " | ".join(cells) + " |")
    out.append("")
    out.append(f"Window: {(today - dt.timedelta(days=args.window)).isoformat()} to {today.isoformat()}, "
               f"{len(rows)} accounts, {outside} touches on a domain outside the scope.")
    print("\n".join(out))

    if args.payload:
        pathlib.Path(args.payload).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
