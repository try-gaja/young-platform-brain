#!/usr/bin/env python3
"""Who talked, how much, and where the longest stretches were, from a labelled transcript.

Runs at stop 1 of `call-review`. Counting words per speaker is arithmetic, so it is
done here and never estimated by reading. A transcript whose lines carry no speaker
label prints that fact and no numbers: the review then says the talk share was not
computed, which is different from a share nobody looked at.

    python3 .claude/skills/call-review/scripts/talk-share.py <transcript> [--ours "Name" ...]

Accepted line shapes, with or without a timestamp, which may be h:mm:ss or mm:ss:

    [00:14:05] Sara Verdi: text        00:14:05 Sara Verdi: text
    Sara Verdi (14:05): text           Sara Verdi: text

A line with no label continues the turn above it. `--ours` names the speakers on our
side, so the share of our side against theirs is printed too. Exit 0 always; exit 2
only when the file cannot be read.
"""
import argparse
import pathlib
import re
import sys

TS = r"(?:\d{1,2}:)?\d{1,2}:\d{2}"
SHAPES = [
    re.compile(r"^\s*[\[(]?(?P<ts>" + TS + r")[\])]?\s*[-|]?\s*(?P<sp>[^:\[\]()]{1,40}?)\s*:\s*(?P<tx>.*)$"),
    re.compile(r"^\s*(?P<sp>[^:\[\]()]{1,40}?)\s*[\[(](?P<ts>" + TS + r")[\])]\s*:?\s*(?P<tx>.*)$"),
    re.compile(r"^\s*(?P<sp>[A-Z][\w.' -]{0,39}?)\s*:\s*(?P<tx>.+)$"),
]


def parse(lines):
    turns, labelled, content = [], 0, 0
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        content += 1
        for shape in SHAPES:
            m = shape.match(line)
            if m and m.group("sp").strip() and not m.group("sp").strip()[0].isdigit():
                labelled += 1
                ts = m.groupdict().get("ts")
                turns.append([m.group("sp").strip(), ts, m.group("tx").strip()])
                break
        else:
            if turns:
                turns[-1][2] += " " + line
    return turns, labelled, content


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("--ours", action="append", default=[])
    args = ap.parse_args()
    try:
        lines = pathlib.Path(args.transcript).read_text(encoding="utf-8").splitlines()
    except OSError as e:
        print(f"cannot read {args.transcript}: {e}", file=sys.stderr)
        sys.exit(2)
    turns, labelled, content = parse(lines)
    if not content or labelled / content < 0.5:
        print(f"no speaker labels: {labelled} of {content} lines carry one. Talk share not computed.")
        return
    words, questions, stretch = {}, {}, {}
    merged = []
    for sp, ts, tx in turns:
        n = len(tx.split())
        words[sp] = words.get(sp, 0) + n
        questions[sp] = questions.get(sp, 0) + tx.count("?")
        if merged and merged[-1][0] == sp:
            merged[-1][2] += n
        else:
            merged.append([sp, ts, n])
    for sp, ts, n in merged:
        if n > stretch.get(sp, (0, None))[0]:
            stretch[sp] = (n, ts)
    total = sum(words.values()) or 1
    print("| Speaker | Words | Share | Questions | Longest stretch |")
    print("|---|---|---|---|---|")
    for sp in sorted(words, key=words.get, reverse=True):
        n, ts = stretch[sp]
        at = f" from {ts}" if ts else ""
        print(f"| {sp} | {words[sp]} | {round(100 * words[sp] / total)}% | {questions[sp]} | {n} words{at} |")
    if args.ours:
        ours = sum(w for sp, w in words.items() if sp in args.ours)
        print(f"\nOur side: {round(100 * ours / total)}% of {total} words; theirs {round(100 * (total - ours) / total)}%.")
    if not any(ts for _, ts, _ in turns):
        print("\nNo timestamps in the transcript: moments are placed by turn, not by time.")


if __name__ == "__main__":
    main()
