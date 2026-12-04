#!/usr/bin/env python3
"""Stop 5 of account-tiering: each account placed on the matrix, from one CSV and the page's cuts.

    python3 tiering.py --accounts accounts.csv --cuts cuts.json --today 2026-11-22 \
        [--previous <last tiering file>] [--payload payload.json]

Fit is high when the score reaches the cut, engagement is high when its stage is one of
the stages the page calls high, or when the fallback reading says `high`. The two
readings give the cell, the cell gives the tier. A killed or outside account and an
account with no score carry no tier and are listed apart with their route.

Prints the report body in markdown: who moved tier since the previous file, the table,
then the accounts left untiered. With --payload, writes the changed tiers as JSON for sync.

The column shapes are in schemas/inputs.md beside this folder. Standard library only.
Exit 0 on success, 2 on an input it cannot read, with the line named.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import re
import sys

COLUMNS = ("domain", "name", "verdict", "fit_score", "fit_state", "engagement", "engagement_basis")
GATED = ("kill", "outside")


def fail(message):
    print(f"tiering.py: {message}", file=sys.stderr)
    sys.exit(2)


def read_accounts(path):
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                fail(f"{path} lacks the columns {', '.join(missing)}")
            rows = []
            for n, row in enumerate(reader, start=2):
                row = {k: (v or "").strip() for k, v in row.items()}
                if not row["domain"]:
                    fail(f"{path}:{n} has no domain")
                score = row["fit_score"]
                if score and not re.fullmatch(r"\d{1,3}", score):
                    fail(f"{path}:{n} fit_score `{score}` is not a number from 0 to 100")
                rows.append(row)
            return rows
    except OSError as error:
        fail(f"{path} unreadable, {error}")


def load_cuts(path):
    try:
        cuts = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        fail(f"{path} unreadable, {error}")
    for key in ("fit_high_min", "engagement_high", "tiers", "order"):
        if key not in cuts:
            fail(f"{path} lacks `{key}`")
    for cell in ("high/high", "low/high", "high/low", "low/low"):
        if cell not in cuts["tiers"]:
            fail(f"{path} lacks the cell `{cell}` in `tiers`")
    return cuts


def previous_table(path):
    if not path:
        return None, {}
    p = pathlib.Path(path)
    if not p.exists():
        fail(f"previous file {path} does not exist")
    date = re.search(r"(\d{4}-\d{2}-\d{2})", p.name)
    lines = p.read_text(encoding="utf-8").splitlines()
    rows, header, inside = {}, None, False
    for line in lines:
        if line.startswith("## "):
            inside = line.strip() == "## Accounts"
            header = None
            continue
        if not inside or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if set(cells[0]) <= set("-: "):
            continue
        row = dict(zip(header, cells))
        if row.get("domain"):
            rows[row["domain"]] = row
    return (date.group(1) if date else p.name), rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--accounts", required=True)
    parser.add_argument("--cuts", required=True)
    parser.add_argument("--today", required=True)
    parser.add_argument("--previous")
    parser.add_argument("--payload")
    args = parser.parse_args()
    try:
        dt.date.fromisoformat(args.today)
    except ValueError:
        fail(f"--today `{args.today}` is not YYYY-MM-DD")

    cuts = load_cuts(args.cuts)
    high_stages = {s.lower() for s in cuts["engagement_high"]}
    rank = {tier: i for i, tier in enumerate(cuts["order"])}
    prev_date, prev = previous_table(args.previous)

    tiered, untiered = [], []
    for row in read_accounts(args.accounts):
        verdict = row["verdict"].lower()
        if verdict in GATED:
            untiered.append((row, f"verdict `{verdict}`, the gate carries no tier", "none"))
            continue
        if not row["fit_score"]:
            untiered.append((row, "no fit score", "icp-qualifier"))
            continue
        score = int(row["fit_score"])
        fit = "high" if score >= cuts["fit_high_min"] else "low"
        reading = row["engagement"].lower()
        engagement = "high" if reading in high_stages or reading == "high" else "low"
        tier = cuts["tiers"][f"{fit}/{engagement}"]
        tiered.append({"row": row, "score": score, "fit": fit, "engagement": engagement, "tier": tier})

    tiered.sort(key=lambda t: (rank.get(t["tier"], 99), -t["score"], t["row"]["name"].lower()))

    moves, payload = [], []
    for t in tiered:
        domain = t["row"]["domain"]
        before = prev.get(domain)
        if before is None or not before.get("tier"):
            was, what = "/", "new"
        else:
            was = before["tier"]
            if was == t["tier"]:
                continue
            changed = [axis for axis in ("fit", "engagement") if before.get(axis, "") != t[axis]]
            what = " and ".join(changed) or "the cut"
        moves.append((t, was, what))
        payload.append({"domain": domain, "name": t["row"]["name"],
                        "tier_before": None if was == "/" else was, "tier_now": t["tier"]})

    out = [f"## Moved since {prev_date}" if prev_date else "## Moved", ""]
    if not prev_date:
        out.append("No previous run: every account is new, and the next run is read against this one.")
    elif not moves:
        out.append("No account changed tier.")
    else:
        out.append("| Account | Domain | Before | Now | What moved |")
        out.append("|---|---|---|---|---|")
        for t, was, what in moves:
            out.append(f"| {t['row']['name']} | {t['row']['domain']} | {was} | {t['tier']} | {what} |")
    out += ["", "## Accounts", ""]
    out.append("| # | Account | Domain | Fit score | Fit | Engagement reading | Basis | Engagement | Tier |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for i, t in enumerate(tiered, start=1):
        r = t["row"]
        score = f"{t['score']}" + (" provisional" if r["fit_state"].lower() == "provisional" else "")
        cells = [str(i), r["name"], r["domain"], score, t["fit"], r["engagement"] or "/",
                 r["engagement_basis"] or "none", t["engagement"], t["tier"]]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", "## Not tiered", ""]
    if not untiered:
        out.append("Every account in scope carries a tier.")
    else:
        out.append("| Account | Domain | Reason | Route |")
        out.append("|---|---|---|---|")
        for r, reason, route in untiered:
            out.append(f"| {r['name']} | {r['domain']} | {reason} | {route} |")
    counts = {tier: sum(1 for t in tiered if t["tier"] == tier) for tier in cuts["order"]}
    out += ["", ", ".join(f"{tier}: {n}" for tier, n in counts.items())
            + f". Not tiered: {len(untiered)}. Fit cut at {cuts['fit_high_min']}."]
    print("\n".join(out))

    if args.payload:
        pathlib.Path(args.payload).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
