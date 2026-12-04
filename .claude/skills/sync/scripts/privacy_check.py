#!/usr/bin/env python3
"""Refuse a personal contact on a page: a private email or a private phone. Run by the sync entity variant before a
contact page is written, on the page as it will read after the write.

    python3 privacy_check.py <page.md> [<page.md> ...]      # - reads the page from standard input

Exit 0 when nothing is found. Exit 1 with one line per finding, `path:line: personal email <value>` or
`path:line: private phone <value>`, so the value can be removed before the write. Exit 2 when a file cannot be read.

It flags a PERSONAL contact only. A work email, on the company's own domain, and a company phone are the base a contact
page needs, and they are never flagged.

- An email is personal when its domain belongs to a private mail provider: PRIVATE_MAIL below, plus every country
  domain of the PRIVATE_FAMILIES (hotmail.it, yahoo.co.uk, outlook.com). Any other domain is read as a work email.
- A phone is a run of 8 to 15 digits, opened or not by + or 00, with spaces, dots, dashes or brackets between the
  digits. A date (2026-12-02, 15.07.2026), a year range, a time, an id glued to a word or a colon (crm:123456789,
  urn:li:member:12345678, call_84213), a run that goes on into letters (a UUID), an email and anything inside a link
  are not phones. A bare id of 8 digits or more is read as a phone: write it with its prefix, crm:123456789.
- A phone is the company's when the words right before it on its line are a company label: company, switchboard,
  office, main line, reception, headquarters or HQ, optionally followed by phone, line, number or tel, then a colon,
  a table bar or emphasis (`Switchboard: +39 02 1234 5678`, `| Company phone | +44 20 7946 0958 |`). Every other phone
  is private: a mobile on a person's page carries no company label, and a company number written without its label
  is refused until the label is written.
"""
import re
import sys

PRIVATE_MAIL = {"gmail.com", "googlemail.com", "icloud.com", "me.com", "mac.com", "aol.com", "msn.com", "ymail.com",
                "libero.it", "virgilio.it", "tiscali.it", "alice.it", "tin.it", "inwind.it", "email.it", "fastwebnet.it",
                "proton.me", "protonmail.com", "gmx.com", "gmx.net", "gmx.de", "web.de", "mail.com", "yandex.com",
                "orange.fr", "free.fr", "laposte.net", "wanadoo.fr"}
PRIVATE_FAMILIES = ("hotmail", "outlook", "live", "yahoo")
EMAIL = re.compile(r"[\w.+-]+@((?:[\w-]+\.)+[A-Za-z]{2,})")
MASKS = [re.compile(p) for p in (
    r"\[\[[^\]]*\]\]",                                   # a wiki-link
    r"(?:https?://|www\.)[^\s)]+",                       # a URL, bare or inside a markdown link
    r"(?i)\btel:",                                       # a tel: link keeps its number in the scan
    r"[\w.+-]+@(?:[\w-]+\.)+[A-Za-z]{2,}",               # an email, read on its own
    r"\b(?:19|20)\d{2}\s?[-/]\s?(?:19|20)\d{2}\b",       # a year range
    r"\b\d{4}-\d{2}(?:-\d{2})?\b",                       # a date
    r"\b\d{1,2}[./]\d{1,2}[./](?:19|20)\d{2}\b",         # a date written day first
    r"\b\d{1,2}:\d{2}(?::\d{2})?\b",                     # a time
)]
PHONE = re.compile(r"(?:(?<![\w+])\+|(?<![\w(])\(|(?<![\w:/#=@.+-]))\d[\d ().-]*\d(?![\w@]|-[A-Za-z])")
COMPANY_LABEL = re.compile(r"(?:company|switchboard|office|main line|reception|headquarters|hq)(?:'s)?"
                           r"(?:\s+(?:phone|line|number|tel\.?))?[\s:|*_=()-]*$", re.I)


def private_mail(domain) -> bool:
    d = domain.lower()
    if d in PRIVATE_MAIL:
        return True
    first, _, rest = d.partition(".")
    return first in PRIVATE_FAMILIES and all(len(part) <= 3 for part in rest.split("."))


def mask(line) -> str:
    """The line with every span that is not a phone overwritten, offsets kept, so a run cannot cross it."""
    for pattern in MASKS:
        line = pattern.sub(lambda m: "~" * len(m.group(0)), line)
    return line


def findings(text) -> list:
    """(line number, kind, value) for each personal email and each private phone in the text."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        for m in EMAIL.finditer(line):
            if private_mail(m.group(1)):
                found.append((number, "personal email", m.group(0)))
        masked = mask(line)
        for m in PHONE.finditer(masked):
            digits = re.sub(r"\D", "", m.group(0))
            if not 8 <= len(digits) <= 15:
                continue
            if COMPANY_LABEL.search(masked[:m.start()]):
                continue
            found.append((number, "private phone", line[m.start():m.end()]))
    return found


def main(argv=None) -> int:
    paths = sys.argv[1:] if argv is None else argv
    if not paths:
        print(__doc__.strip().split("\n\n")[1], file=sys.stderr)
        return 2
    total = 0
    for path in paths:
        try:
            if path == "-":
                text = sys.stdin.read()
            else:
                with open(path, encoding="utf-8") as f:
                    text = f.read()
        except OSError as e:
            print(f"privacy_check: {e}", file=sys.stderr)
            return 2
        for number, kind, value in findings(text):
            print(f"{path}:{number}: {kind} {value}")
            total += 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
