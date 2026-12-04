#!/usr/bin/env python3
"""List the posts of one month that an issue can be built from.

    python3 month_posts.py <YYYY-MM> [--root 12-workspace/01-workstreams/content/02-artifacts/posts]

Reads every post file of `{root}/{YYYY-MM}/`, its frontmatter `status`, `date`, `pillar`,
`subtopic` and `format`, its first `# ` heading, and a `url:` line where the file carries one.
Prints the published posts first, then the others with their status, so the issue is built
from what went out and a draft is never quoted as if it had. Exit 2 when the month holds no
published post.
"""
import argparse
import re
import sys
from pathlib import Path

KEYS = ("status", "date", "pillar", "subtopic", "format", "url")


def read(path):
    text = path.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            if k.strip() in KEYS:
                meta[k.strip()] = v.strip().strip('"').strip("'")
    h = re.search(r"^# (.+)$", text, re.M)
    meta["title"] = h.group(1).strip() if h else path.stem
    meta["file"] = path.as_posix()
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("month")
    ap.add_argument("--root", default="12-workspace/01-workstreams/content/02-artifacts/posts")
    a = ap.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}", a.month):
        sys.exit("month must be YYYY-MM")
    folder = Path(a.root) / a.month
    posts = [read(p) for p in sorted(folder.glob("*.md"))] if folder.is_dir() else []
    published = [p for p in posts if p.get("status") == "published"]
    other = [p for p in posts if p.get("status") != "published"]
    print("| Date | Pillar | Subtopic | Format | Title | URL | File |")
    print("|---|---|---|---|---|---|---|")
    for p in published:
        print(f"| {p.get('date', '')} | {p.get('pillar', '')} | {p.get('subtopic', '')} | {p.get('format', '')} | {p['title']} | {p.get('url', '[link to the post]')} | {p['file']} |")
    print(f"\n{len(published)} published in {a.month}.")
    for p in other:
        print(f"not published, left out: {p['file']} (status {p.get('status', 'none')})")
    sys.exit(0 if published else 2)


if __name__ == "__main__":
    main()
