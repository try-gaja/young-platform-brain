"""First pass over a batch of replies, and the counts once they are classified. Reads a CSV, never the mailbox.

triage: python3 triage.py triage replies.csv [--seen earlier-replies.md ...] [--limit 30]
  Columns: id, from_name, from_email, company, date, subject, body (class may be present and empty).
  First sets the quoted thread apart: `body` keeps their words, `quoted` the thread below them (the
  attribution line, `>` lines, an original-message block), so our own message, its opt-out footer
  included, is never read as theirs. A body that opens on the quote keeps its unquoted lines.
  Adds `quoted`, `auto_class` and `return_date`, and writes the CSV back in place:
  - unsubscribe   an opt-out in any reply wins over every other reading
  - out of office an automatic reply; return_date when it states one as YYYY-MM-DD or DD/MM/YYYY
  - not a reply   a delivery failure or a system notice
  - handled       the id already appears in an earlier replies file
  - empty         left to the reader: data source, referral, wrong person, objection, not now,
                  not interested, interested or question
  Rows past --limit get auto_class `over limit`.

count: python3 triage.py count replies.csv
  Counts the final `class` column (auto_class where class is empty) and prints a markdown table.
"""
import argparse
import csv
import re
import sys

CLASSES = ("interested", "question", "objection", "not interested", "not now", "referral", "wrong person",
           "data source", "out of office", "unsubscribe")
UNSUBSCRIBE = re.compile(
    r"\b(unsubscribe|remove me|take me off|opt[- ]?out|do not (contact|email)|don'?t (contact|email) me|stop emailing|"
    r"cancellami|cancellatemi|toglietemi|rimuovetemi|rimuovermi|non (contattatemi|scrivetemi|contattarmi|scrivermi) piu'?)\b",
    re.I)
OUT_OF_OFFICE = re.compile(
    r"\b(out of (the )?office|automatic reply|auto[- ]?reply|on (annual |parental )?leave|on holiday|on vacation|"
    r"away until|fuori ufficio|risposta automatica|in ferie|assente fino|rientro il|saro' di ritorno)\b", re.I)
NOT_A_REPLY = re.compile(
    r"\b(undeliverable|delivery (status notification|has failed|failure)|mail delivery (failed|subsystem)|"
    r"mailer-daemon|address not found|recipient address rejected|messaggio non recapitato|impossibile recapitare)\b", re.I)
ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
EURO = re.compile(r"\b(\d{1,2})/(\d{1,2})/(20\d\d)\b")
COLUMNS = ("id", "from_name", "from_email", "company", "date", "subject", "body")
ATTRIBUTION = re.compile(
    r"^[ \t]*(On\b[^\n]{0,200}(\n[^\n]{0,200})?\bwrote:|Il\b[^\n]{0,200}(\n[^\n]{0,200})?\bha scritto:|"
    r"-{2,} ?(Original Message|Messaggio originale|Forwarded message|Messaggio inoltrato) ?-{2,}|"
    r"(From|Da): [^\n]+\n[ \t]*(Sent|Date|Inviato|Data): )", re.I | re.M)
QUOTED_LINE = re.compile(r"^[ \t]*>[^\n]*\n?", re.M)


def split_quoted(body):
    """Their words and the quoted thread below them. Nothing of theirs is dropped: with no text above
    the attribution the body stays whole, and only its `>` lines are set apart."""
    body = body or ""
    cut = ATTRIBUTION.search(body)
    own, tail = body, ""
    if cut and body[:cut.start()].strip():
        own, tail = body[:cut.start()], body[cut.start():]
    quoted = "".join(QUOTED_LINE.findall(own)) + tail
    return QUOTED_LINE.sub("", own).strip(), quoted.strip()


def return_date(text):
    found = ISO.search(text)
    if found:
        return "-".join(found.groups())
    found = EURO.search(text)
    if found:
        day, month, year = found.groups()
        return f"{year}-{int(month):02d}-{int(day):02d}"
    return ""


def seen_ids(paths):
    ids = set()
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            ids.update(i.rstrip(".;:") for i in re.findall(r"\bid:\s*([^\s,|)]+)", handle.read()))
    return ids


def read(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"triage.py: missing columns {', '.join(missing)}")
        return list(reader), list(reader.fieldnames)


def write(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def triage(args):
    rows, fields = read(args.csv)
    for extra in ("quoted", "class", "auto_class", "return_date"):
        if extra not in fields:
            fields.append(extra)
    seen = seen_ids(args.seen)
    for number, row in enumerate(rows):
        own, quoted = split_quoted(row.get("body", ""))
        row["body"], row["quoted"] = own, quoted or row.get("quoted") or ""
        text = f"{row.get('subject', '')}\n{own}"
        row.setdefault("class", "")
        row["return_date"] = ""
        if number >= args.limit:
            row["auto_class"] = "over limit"
        elif row["id"] and row["id"] in seen:
            row["auto_class"] = "handled"
        elif NOT_A_REPLY.search(text):
            row["auto_class"] = "not a reply"
        elif UNSUBSCRIBE.search(text):
            row["auto_class"] = "unsubscribe"
        elif OUT_OF_OFFICE.search(text):
            row["auto_class"] = "out of office"
            row["return_date"] = return_date(text)
        else:
            row["auto_class"] = ""
        if row["auto_class"] in CLASSES:
            row["class"] = row["auto_class"]
    write(args.csv, rows, fields)
    counts = {}
    for row in rows:
        key = row["auto_class"] or "to read"
        counts[key] = counts.get(key, 0) + 1
    print(", ".join(f"{n} {k}" for k, n in counts.items()))


def count(args):
    rows, _ = read(args.csv)
    counts = {name: 0 for name in CLASSES}
    other = {}
    for row in rows:
        key = (row.get("class") or row.get("auto_class") or "unclassified").strip()
        if key in counts:
            counts[key] += 1
        else:
            other[key] = other.get(key, 0) + 1
    print("| Class | Replies |\n|---|---|")
    for name, n in list(counts.items()) + list(other.items()):
        print(f"| {name} | {n} |")
    print(f"| total | {len(rows)} |")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("triage")
    t.add_argument("csv")
    t.add_argument("--seen", nargs="*", default=[])
    t.add_argument("--limit", type=int, default=30)
    c = sub.add_parser("count")
    c.add_argument("csv")
    args = parser.parse_args()
    {"triage": triage, "count": count}[args.cmd](args)


if __name__ == "__main__":
    main()
