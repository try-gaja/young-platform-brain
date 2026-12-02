#!/usr/bin/env python3
"""Check that the ideas copy no run of words from the posts they came from.

    python3 overlap.py <posts.csv|posts.json> <ideas-file>

Every run of six words in a post's `text` is compared, lowercased and stripped of
punctuation, with the ideas text. A shared run is printed with the post's URL and the exit
code is 1: the idea or the hook that carries it is rewritten before the operator sees it.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rank import load  # noqa: E402

N = 6


def words(text):
    return re.findall(r"[\w']+", str(text).lower())


def runs(ws):
    return {" ".join(ws[i:i + N]) for i in range(len(ws) - N + 1)}


def main():
    posts, ideas = load(sys.argv[1]), Path(sys.argv[2]).read_text(encoding="utf-8")
    target = " ".join(words(ideas))
    hits = []
    for p in posts:
        for run in runs(words(p.get("text", ""))):
            if run in target:
                hits.append((p.get("url", ""), run))
    for url, run in hits:
        print(f"copied: \"{run}\" from {url}")
    print(f"{len(hits)} copied run(s) of {N} words" if hits else f"clean: no run of {N} words shared with any post")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
