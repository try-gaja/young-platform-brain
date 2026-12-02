#!/usr/bin/env python3
"""The query sensor: one line per question, carrying whether an answer was found.

    log-query.py --question "quanto costa il competitor X" --topic "competitor pricing" --answered none
    log-query.py --question "..." --topic "icp exclusion" --answered partial \
                 --path 01-foundations/02-audience/01-icp/icp.md --gap "no field evidence"
    log-query.py --question "..." --topic "..." --answered full --stdout   # print, write nothing

Why this sensor exists and the file sensor cannot replace it: `telemetry.sh` logs files
OPENED, and a search that finds nothing opens nothing. The one thing worth knowing, what
the brain does NOT hold, is the exact thing every other sensor is blind to.

Writes `.claude/telemetry/queries.jsonl`, git-ignored like all local exhaust. It is the producer
behind capture trigger 5 in `sift` and behind section 3 of the weekly rollup, both of which
were written naming this file before it existed.

Deterministic on purpose: the topic slug is normalised here and the `answered` vocabulary is
validated here, because seven prompt rules that a regex enforces are seven ways to drift.
"""
import argparse, datetime, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = ROOT / ".claude/telemetry" / "queries.jsonl"

ANSWERED = ("full", "partial", "none")
MODES = ("answer", "pre-flight")


def slug(text):
    """A stable topic key. sift counts recurrence on this field, so two spellings of the
    same question have to collapse to one string or the count never reaches its threshold."""
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:60]


def operator():
    f = ROOT / ".operator"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--question", required=True, help="the question as it was asked, verbatim")
    p.add_argument("--topic", required=True, help="short normalised subject, 2 to 4 words")
    p.add_argument("--answered", required=True, choices=ANSWERED,
                   help="full = the brain answered it · partial = thin or decayed · none = nothing found")
    p.add_argument("--mode", default="answer", choices=MODES)
    p.add_argument("--path", action="append", default=[], help="repeatable, the paths that carried the answer")
    p.add_argument("--gap", default="", help="one line, what was missing. Required when answered is not full")
    p.add_argument("--stdout", action="store_true", help="print the line and write nothing")
    a = p.parse_args()

    # A gap unstated is a gap unfindable: the row exists to say what was missing, so an
    # incomplete answer with no reason is refused rather than written half empty.
    if a.answered != "full" and not a.gap.strip():
        print(f"log-query: --gap is required when --answered is {a.answered}", file=sys.stderr)
        return 2

    line = {
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "run": os.environ.get("CLAUDE_CODE_SESSION_ID", "")[:8],
        "op": operator(),
        "mode": a.mode,
        "question": a.question.strip(),
        "topic": slug(a.topic),
        "answered": a.answered,
        "paths": a.path,
        "gap": a.gap.strip(),
        "reviewed": False,
    }
    payload = json.dumps(line, ensure_ascii=False)

    if a.stdout:
        print(payload)
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "a", encoding="utf-8", newline="\n") as f:
        f.write(payload + "\n")
    print(f"query sensor: {line['topic']} , answered {line['answered']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
