#!/usr/bin/env python3
"""Stops 2 and 3 of positioning-review: the calls read into quotes, and the quotes counted.

    python3 calls.py extract --root 09-sources/call-summaries --since 2026-08-24 \
        [--types prospect,client] [--limit 60]
    python3 calls.py tally --tags tags.csv

extract: every call summary dated on or after --since, newest first, of the types named.
Per call it prints the date, the type, the organisation, the pitch verdict and stake when
the summary carries them, then every line holding a quotation from the sections that say
how the buyer reacted: pitch response, market read, product, offer and price reactions,
objections, what was not understood, what they asked. Nothing is judged here.

tally: reads the tags the run wrote, one row per quote placed against a claim, and counts
per claim and per tag the DISTINCT organisations, never the calls: one buyer saying it
twice is one organisation. A claim heard from one organisation is marked `one`.

The tags columns are in schemas/review-format.md beside this folder. Standard library only.
Exit 0 on success, 2 on an input it cannot read, with the path named.
"""
import argparse
import csv
import datetime as dt
import pathlib
import re
import sys
from collections import defaultdict

SECTIONS = ("pitch response", "market read", "product reaction", "offer reaction",
            "price tension", "objection", "not understood", "what they asked",
            "did the value land")
TAGS = ("resonates", "flat", "confuses", "contradicts")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
NAME = re.compile(r"(\d{4}-\d{2}-\d{2})-([a-z]+)-(.+)\.md$")
QUOTE = re.compile(r"\"[^\"]{4,}\"|“[^”]{4,}”")


def fail(message):
    print(f"calls.py: {message}", file=sys.stderr)
    sys.exit(2)


def frontmatter(text):
    m = FRONT.match(text)
    fields = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith(" "):
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip().strip("\"'")
    return fields


def extract(args):
    root = pathlib.Path(args.root)
    if not root.is_dir():
        fail(f"{root} is not a folder")
    try:
        since = dt.date.fromisoformat(args.since)
    except ValueError:
        fail(f"--since `{args.since}` is not YYYY-MM-DD")
    types = {t.strip() for t in args.types.split(",") if t.strip()}
    calls = []
    for path in root.rglob("*.md"):
        m = NAME.search(path.name)
        if not m:
            continue
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        kind = fm.get("type", m.group(2))
        if types and kind not in types:
            continue
        try:
            when = dt.date.fromisoformat(fm.get("date", m.group(1))[:10])
        except ValueError:
            when = dt.date.fromisoformat(m.group(1))
        if when < since:
            continue
        calls.append((when, kind, fm, path, text))
    calls.sort(key=lambda c: c[0], reverse=True)
    skipped = max(0, len(calls) - args.limit)
    calls = calls[:args.limit]

    out = [f"# Calls since {since.isoformat()}: {len(calls)} read, {skipped} older beyond the limit", ""]
    orgs = set()
    for when, kind, fm, path, text in calls:
        org = fm.get("account") or NAME.search(path.name).group(3)
        orgs.add(org)
        verdict = fm.get("pitch-verdict", "/")
        stake = fm.get("pitch-stake", "/")
        out.append(f"## {when.isoformat()} · {kind} · {org} · verdict {verdict} · stake {stake}")
        out.append(f"source: {path.as_posix()}")
        section, quotes = None, []
        for line in FRONT.sub("", text).splitlines():
            if line.startswith("#"):
                title = line.lstrip("#").strip().lower()
                section = next((s for s in SECTIONS if s in title), None)
                continue
            if section and QUOTE.search(line):
                quotes.append(f"- [{section}] {line.strip().lstrip('-* ').strip()}")
        out += quotes or ["- no quotation in the reaction sections"]
        out.append("")
    out.append(f"Organisations: {len(orgs)}.")
    print("\n".join(out))


def tally(args):
    try:
        with open(args.tags, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            need = ("claim", "org", "call", "tag", "quote")
            missing = [c for c in need if c not in (reader.fieldnames or [])]
            if missing:
                fail(f"{args.tags} lacks the columns {', '.join(missing)}")
            rows = [{k: (v or "").strip() for k, v in r.items()} for r in reader]
    except OSError as error:
        fail(f"{args.tags} unreadable, {error}")
    counts = defaultdict(lambda: defaultdict(set))
    calls = defaultdict(set)
    for n, r in enumerate(rows, start=2):
        if r["tag"] not in TAGS:
            fail(f"{args.tags}:{n} tag `{r['tag']}`, expected one of {', '.join(TAGS)}")
        counts[r["claim"]][r["tag"]].add(r["org"].lower())
        calls[r["claim"]].add(r["call"])
    out = ["| Claim | Resonates | Flat | Confuses | Contradicts | Calls | Heard from |",
           "|---|---|---|---|---|---|---|"]
    def weight(claim):
        c = counts[claim]
        return (-len(c["resonates"]), len(c["flat"]) + len(c["confuses"]) + len(c["contradicts"]), claim)
    for claim in sorted(counts, key=weight):
        c = counts[claim]
        heard = set().union(*c.values())
        cells = [claim] + [str(len(c[t])) for t in TAGS] + [str(len(calls[claim])),
                 "one" if len(heard) == 1 else f"{len(heard)} organisations"]
        out.append("| " + " | ".join(cells) + " |")
    print("\n".join(out))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    e = sub.add_parser("extract")
    e.add_argument("--root", required=True)
    e.add_argument("--since", required=True)
    e.add_argument("--types", default="prospect,client")
    e.add_argument("--limit", type=int, default=60)
    t = sub.add_parser("tally")
    t.add_argument("--tags", required=True)
    args = parser.parse_args()
    extract(args) if args.command == "extract" else tally(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
