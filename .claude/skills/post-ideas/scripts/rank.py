#!/usr/bin/env python3
"""Rank collected posts by engagement and print the table the operator reads.

The table carries the numbers, the author and the URL, never the post's words: the URL is the
pointer, and what the post argues is written in our words at the next stop.

    python3 rank.py <posts.csv|posts.json> [--days 90] [--top 10] [--today YYYY-MM-DD]

Input: one row per post with `url`, `author`, `date` (YYYY-MM-DD), `reactions`, `comments`,
`reposts` and `text` (the post or its opening). A CSV with that header, or a JSON list of
objects with those keys. Rows with the same URL count once.

Score = reactions + 2 x comments + 3 x reposts: a comment and a repost cost the reader more
than a reaction. A row with any count missing is never estimated: it keeps no score, is marked
[UNAVAILABLE] and sorts after every scored row. Rows older than --days before --today drop.
"""
import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

FIELDS = ("reactions", "comments", "reposts")


def load(path):
    p = Path(path)
    if p.suffix.lower() == ".json":
        rows = json.loads(p.read_text(encoding="utf-8"))
    else:
        with p.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    return [{k.strip().lower(): (v.strip() if isinstance(v, str) else v) for k, v in r.items()} for r in rows]


def count(value):
    if value is None or value == "":
        return None
    s = str(value).strip().lower().replace(",", "")
    scale = {"k": 1000, "m": 1000000}.get(s[-1:], 1)
    try:
        return int(round(float(s[:-1] if scale > 1 else s) * scale))
    except ValueError:
        return None


def rank(rows, days, today):
    seen, out = set(), []
    for r in rows:
        url = (r.get("url") or "").strip()
        if not url or url in seen:
            continue
        seen.add(url)
        try:
            day = dt.date.fromisoformat(str(r.get("date", ""))[:10])
        except ValueError:
            day = None
        if day and (today - day).days > days:
            continue
        counts = {k: count(r.get(k)) for k in FIELDS}
        score = None if None in counts.values() else counts["reactions"] + 2 * counts["comments"] + 3 * counts["reposts"]
        out.append({"url": url, "author": r.get("author", ""), "date": day.isoformat() if day else "", "score": score, **counts})
    out.sort(key=lambda x: (x["score"] is None, -(x["score"] or 0),
                            -(dt.date.fromisoformat(x["date"]).toordinal() if x["date"] else 0)))
    return out


def cell(v):
    return "[UNAVAILABLE]" if v is None else str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("posts")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--today", default=dt.date.today().isoformat())
    a = ap.parse_args()
    ranked = rank(load(a.posts), a.days, dt.date.fromisoformat(a.today))
    if not ranked:
        print(f"STOP: nothing collected, no post with a URL inside the last {a.days} days")
        sys.exit(2)
    print("| # | Score | Reactions | Comments | Reposts | Date | Author | URL |")
    print("|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(ranked[: a.top], 1):
        print(f"| {i} | {cell(r['score'])} | {cell(r['reactions'])} | {cell(r['comments'])} | {cell(r['reposts'])} | {r['date']} | {r['author']} | {r['url']} |")
    print(f"\n{len(ranked)} posts in the window, {sum(r['score'] is None for r in ranked)} without readable counts, top {min(a.top, len(ranked))} shown. Score = reactions + 2 x comments + 3 x reposts.")


if __name__ == "__main__":
    main()
