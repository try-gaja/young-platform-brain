"""Check a campaign strategy file before it is shown: every section present, a sequence outline
whose day offsets climb, and no message copy anywhere, because the messages are outreach's.

Usage: python3 check.py <campaign file>
Exit 0 and "check: clean", or exit 2 with one finding per line.
"""
import re
import sys

SECTIONS = ("Angle", "Offer", "Signals to trigger on", "Who we write to", "Channels",
            "Sequence outline", "What converted before", "How it is read", "Next")
COPY = [
    (re.compile(r"^\s*>?\s*(subject|oggetto)\s*:", re.I), "a subject line"),
    (re.compile(r"^\s*>?\s*(hi|hello|hey|dear|ciao|gentile|buongiorno)\b[^|]*,\s*$", re.I), "a greeting"),
    (re.compile(r"\{\{\s*first[_ ]?name\s*\}\}", re.I), "a merge field"),
    (re.compile(r"^\s*(best|cheers|regards|a presto|cordiali saluti)\s*,?\s*$", re.I), "a sign-off"),
]
DASH = re.compile("[—–]")


def sections(text):
    return {m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}


def outline_days(text):
    block = re.search(r"^##\s+Sequence outline\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not block:
        return None
    rows = [r for r in block.group(1).splitlines() if r.strip().startswith("|")]
    if len(rows) < 3:
        return []
    header = [c.strip().lower() for c in rows[0].strip().strip("|").split("|")]
    if "day" not in header:
        return []
    col = header.index("day")
    days = []
    for row in rows[2:]:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        found = re.search(r"\d+", cells[col]) if col < len(cells) else None
        days.append(int(found.group()) if found else None)
    return days


def check(text):
    findings = []
    have = sections(text)
    for name in SECTIONS:
        if name not in have:
            findings.append(f"missing section: ## {name}")
    days = outline_days(text)
    if days is not None:
        if len(days) < 2:
            findings.append("sequence outline: fewer than two touches, or no Day column")
        elif None in days:
            findings.append("sequence outline: a touch with no day offset")
        elif days != sorted(days):
            findings.append(f"sequence outline: day offsets do not climb: {days}")
    for number, line in enumerate(text.splitlines(), 1):
        for pattern, what in COPY:
            if pattern.search(line):
                findings.append(f"line {number}: {what}, message copy belongs to outreach")
        if DASH.search(line):
            findings.append(f"line {number}: an em-dash or en-dash")
    return findings


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: check.py <campaign file>")
    findings = check(open(sys.argv[1], encoding="utf-8").read())
    if findings:
        print("\n".join(findings))
        sys.exit(2)
    print("check: clean")


if __name__ == "__main__":
    main()
