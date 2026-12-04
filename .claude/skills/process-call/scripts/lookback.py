#!/usr/bin/env python3
"""Who have we already written about this counterpart?

Runs at stop 1 of `process-call`, ALWAYS, before the run decides anything about
the thread. It exists because a run can rebuild a thread from a transcript while
the previous summary already sits on disk under an obvious slug, with nothing to
detect it. The instruction to search was already in the skill; what made it
skippable was that "first contact" could be asserted INSTEAD of searching.

So the contract is inverted here: first contact is an OUTPUT of this script, never
an input to it. Zero hits is a result and it gets reported, because "nobody has
talked to them before" and "nobody looked" are different states and a reader has to
be able to tell them apart.

The same class of failure has a second axis: two chats can process the SAME meeting
minutes apart and file it twice. Neither sees the other, and the counterpart lookback
cannot catch it because a duplicate of THIS call is not a prior call with this
counterpart. So the script takes the call date too, and a summary already sitting on
that date and naming this call is a STOP.

Two calls a day with the same account is ordinary, so the run passes its own source
id as well: a same-day file whose `source:` names another id is another call, reported
and never blocking. A file with no `source:`, or a run with no `--source`, keeps the
safe side and stops.

    python3 .claude/skills/process-call/scripts/lookback.py acme "Jane Doe"
    python3 .claude/skills/process-call/scripts/lookback.py --date 2026-01-15 --source notetaker:01ABC acme "Jane Doe"

Prints a block ready to paste into `## Provenance`. Exit 0 on the counterpart lookback,
which reports and never blocks, because zero hits is a legitimate result. Exit 2 when
`--date` finds a summary already written for this call, because that is never
legitimate: the existing file is read and extended, never written a second time.
"""
import datetime
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[4]
ARCHIVE = ROOT / "09-sources" / "call-summaries"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def summaries() -> list:
    return sorted(p for p in ARCHIVE.rglob("*.md") if p.name != "index.md")


def field(text: str, key: str) -> str:
    if not text.startswith("---"):
        return ""
    head = text.split("---", 2)[1]
    m = re.search(rf"^{key}:\s*(.*)$", head, re.M)
    return m.group(1).strip() if m else ""


def search(terms: list) -> tuple:
    files = summaries()
    hits = {}
    for p in files:
        text = p.read_text(encoding="utf-8", errors="ignore")
        slug = norm(re.sub(r"^\d{4}-\d{2}-\d{2}-\w+?-", "", p.stem))
        account = norm(field(text, "account"))
        parts = norm(field(text, "participants"))
        body = norm(text)
        for raw in terms:
            t = norm(raw)
            if not t:
                continue
            where = None
            if t in slug or (account and t in account):
                where = "slug"
            elif t in parts:
                where = "participants"
            elif t in body:
                where = "body"
            if where:
                prev = hits.get(p)
                rank = {"slug": 0, "participants": 1, "body": 2}
                if prev is None or rank[where] < rank[prev[0]]:
                    hits[p] = (where, raw)
                break
    return hits, len(files)


def same_source(given: str, filed: str) -> bool:
    """True unless both ids are known and differ. An unknown side counts as the same call."""
    a, b = norm(given).replace(" ", ""), norm(filed).replace(" ", "")
    if not a or not b:
        return True
    return a in b or b in a


def same_day(date: str, terms: list, source: str = "") -> tuple:
    """Summaries already written on this call date, split into (this call, other calls).

    A hit on the day alone is not a duplicate: two calls a day is the ordinary shape of a
    founder's calendar, and a gate reading only the date refuses the second call of a day
    because the first has been filed. So the day's files are split on the terms
    the run already carries, the account slug and the counterpart, read off the filename
    and the `account:` field: one that names a term is THIS call and stops the run, the
    others are reported and never block. With no terms, every file of the day counts as
    this call, which is the old gate and the safe side. A file that names a term but whose
    `source:` differs from the run's `--source` is a second call with the same counterpart,
    and it goes with the others.
    """
    month = date[:7]
    folder = ARCHIVE / month
    if not folder.is_dir():
        return [], []
    keys = [norm(t) for t in terms if norm(t)]
    same, other = [], []
    for p in sorted(folder.glob(f"{date}-*.md")):
        text = p.read_text(encoding="utf-8", errors="ignore")
        haystack = norm(p.stem)
        account = field(text, "account")
        if account:
            haystack += " " + norm(account)
        named = not keys or any(k in haystack for k in keys)
        if named and same_source(source, field(text, "source")):
            same.append(p)
        else:
            other.append(p)
    return same, other


def main() -> int:
    argv = sys.argv[1:]
    date = ""
    if "--date" in argv:
        i = argv.index("--date")
        date = argv[i + 1] if i + 1 < len(argv) else ""
        argv = argv[:i] + argv[i + 2:]
    source = ""
    if "--source" in argv:
        i = argv.index("--source")
        source = argv[i + 1] if i + 1 < len(argv) else ""
        argv = argv[:i] + argv[i + 2:]
    if date:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            print(f"lookback: --date wants YYYY-MM-DD, got {date!r}")
            return 2
        clash, others = same_day(date, [a for a in argv if a.strip()], source)
        if clash:
            print(f"STOP: {len(clash)} summary already written for {date} naming this call. "
                  f"This call has been processed. Open it, extend it, and never write a second file:")
            for c in clash:
                print(f"  - [[{c.relative_to(ROOT).as_posix()}]]")
            print("  Two files for one call breaks constitutional 1 and 5. "
                  "If the existing one is wrong, correct it in place or delete it on the operator's ruling.")
            return 2
        note = ""
        if others:
            note = (f" {len(others)} other call{'s' if len(others) > 1 else ''} filed that day, none of them this one: "
                    + ", ".join(f"[[{o.relative_to(ROOT).as_posix()}]]" for o in others) + ".")
        print(f"- Same-day check on {date}: **no summary exists for this call.** Safe to write.{note}")
    terms = [a for a in argv if a.strip()]
    if not terms:
        print("lookback: pass at least one term, normally the account slug")
        return 0
    today = datetime.date.today().isoformat()
    if not ARCHIVE.is_dir():
        print(f"lookback: no archive at {ARCHIVE.relative_to(ROOT)}, reporting zero")
        return 0
    hits, total = search(terms)
    label = ", ".join(f'"{t}"' for t in terms)
    if not hits:
        print(f"- Lookback over {total} summaries for {label} on {today}: **0 hits**. "
              f"FIRST CONTACT on the record, and this line is the evidence for it rather "
              f"than an assumption.")
        return 0
    rank = {"slug": 0, "participants": 1, "body": 2}
    ordered = sorted(hits, key=lambda p: (rank[hits[p][0]], p.name), reverse=False)
    ordered = sorted(ordered, key=lambda p: rank[hits[p][0]])
    strong = [p for p in ordered if hits[p][0] != "body"]
    weak = [p for p in ordered if hits[p][0] == "body"]
    strong.sort(key=lambda p: p.name, reverse=True)
    weak.sort(key=lambda p: p.name, reverse=True)
    print(f"- Lookback over {total} summaries for {label} on {today}: "
          f"**{len(strong)} on the slug or the participants**, {len(weak)} mentioned in "
          f"the body of another call. Read the most recent before writing the thread.")
    for p in strong:
        where, term = hits[p]
        print(f"  - [[{p.relative_to(ROOT).as_posix()}]] , {where} ({term})")
    if weak:
        shown = weak[:3]
        for p in shown:
            print(f"  - mentioned in [[{p.relative_to(ROOT).as_posix()}]]")
        if len(weak) > len(shown):
            print(f"  - plus {len(weak) - len(shown)} more calls mentioning it in passing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
