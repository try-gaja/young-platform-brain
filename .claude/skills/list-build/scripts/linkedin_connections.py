#!/usr/bin/env python3
"""Read LinkedIn's Connections.csv and match each company by its name, since the file carries no domain.

    python3 linkedin_connections.py <archive.zip | Connections.csv> [--entities 03-entities/org] [--known <name,domain.csv> ...]
    python3 linkedin_connections.py <archive.zip | Connections.csv> --people "<company name>"

The file comes from the data archive LinkedIn sends by email, dropped in 09-sources/raw/ and read in place: a zip is
opened and its Connections.csv read, nothing is extracted or written. LinkedIn opens the file on a few lines of notes
before the header (First Name, Last Name, URL, Email Address, Company, Position, Connected On): everything above the
first line whose cells name First Name and Company is skipped.

The Email Address column is never read into the output. It is the address the member signed up to LinkedIn with,
most often a private one, and a work email reaches a contact page from the mailbox or the CRM.

A company is matched by its NAME. The key is the name with accents and punctuation dropped, in lower case, `&` read
as `and`, a leading `the` and every legal form at the end stripped (`Acme S.p.A.`, `ACME SRL` and `Acme, Inc.` are all
`acme`). It is compared with the keys of known `name,domain` pairs: the pages of 03-entities/org/ (--entities, the
title and the `domain:` anchor) and any CSV with a name and a domain column (--known: the CRM's companies, the
Enrichment provider's answers written as the name it returned). One domain for the key: matched. Two: `ambiguous
name`. None: `no domain by name`. A row with no company is `no company`, a placeholder such as Self-employed is
`not a company`. Every row left out is counted by its reason, in rows.

Output: JSON on stdout, `companies` (matched, with their domain and number of connections), `unmatched`, `ambiguous`,
and `out`. --people prints the connections at one company, name, position, profile URL and the day connected.
Exit 0 on success, 2 when the file cannot be read or holds no header.
"""
import argparse
import collections
import csv
import datetime
import io
import json
import os
import re
import sys
import unicodedata
import zipfile

LEGAL_FORMS = {"inc", "incorporated", "llc", "llp", "lp", "ltd", "limited", "plc", "corp", "corporation", "co", "company",
               "gmbh", "mbh", "ag", "kg", "ug", "sa", "sas", "sasu", "sarl", "srl", "srls", "spa", "snc", "sl", "slu",
               "bv", "nv", "oy", "ab", "as", "aps", "pty", "pte", "se", "sca"}
PLACEHOLDERS = {"self employed", "selfemployed", "freelance", "freelancer", "independent", "independent consultant",
                "stealth", "stealth startup", "stealth mode", "retired", "student", "unemployed", "confidential",
                "open to work", "looking for new opportunities", "na", "none"}
OUT_REASONS = ("no company", "not a company", "ambiguous name", "no domain by name")


def norm_company(name) -> str:
    """The match key of a company name. Never empty when the name holds a letter or a digit."""
    text = unicodedata.normalize("NFKD", name or "")
    text = "".join(c for c in text if not unicodedata.combining(c)).lower().replace("&", " and ")
    text = re.sub(r"[.'’]", "", text)
    tokens = [t for t in re.split(r"[^a-z0-9]+", text) if t]
    if len(tokens) > 1 and tokens[0] == "the":
        tokens = tokens[1:]
    stripped = False
    while len(tokens) > 1:
        tail = len(tokens)
        while tail > 1 and len(tokens[tail - 1]) == 1:
            tail -= 1
        letters = "".join(tokens[tail:])
        if tail < len(tokens) and letters in LEGAL_FORMS:   # "S. p. A." read as three tokens
            tokens, stripped = tokens[:tail], True
        elif tokens[-1] in LEGAL_FORMS or (stripped and tokens[-1] == "and"):
            tokens, stripped = tokens[:-1], True
        else:
            break
    return " ".join(tokens)


def norm_domain(value) -> str:
    d = (value or "").strip().lower()
    d = re.sub(r"^[a-z][a-z0-9+.-]*://", "", d).split("/")[0].split(":")[0]
    return d[4:] if d.startswith("www.") else d


def read_text(path) -> str:
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if os.path.basename(n).lower() == "connections.csv"]
            if not names:
                raise ValueError(f"{path}: no Connections.csv in the archive")
            return z.read(sorted(names, key=len)[0]).decode("utf-8-sig")
    with open(path, encoding="utf-8-sig", newline="") as f:
        return f.read()


def read_rows(path) -> list:
    """The rows under the real header, whatever notes LinkedIn wrote above it."""
    lines = read_text(path).splitlines()
    for i, line in enumerate(lines):
        cells = {c.strip().lower() for c in next(csv.reader([line]), [])}
        if {"first name", "company"} <= cells:
            break
    else:
        raise ValueError(f"{path}: no header line naming First Name and Company")
    reader = csv.DictReader(io.StringIO("\n".join(lines[i:])))
    out = []
    for row in reader:
        cell = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
        out.append({"first": cell.get("first name", ""), "last": cell.get("last name", ""), "url": cell.get("url", ""),
                    "company": cell.get("company", ""), "position": cell.get("position", ""),
                    "connected_on": iso_day(cell.get("connected on", ""))})
    return out


def iso_day(value) -> str:
    for fmt in ("%d %b %Y", "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return value


def group(rows) -> tuple:
    """Companies by key, each with its most frequent spelling, the first met on a tie, and its rows, and the rows set
    aside by reason."""
    companies, out = {}, collections.Counter()
    for row in rows:
        key = norm_company(row["company"])
        if not key:
            out["no company"] += 1
        elif key in PLACEHOLDERS or key.replace(" ", "") in PLACEHOLDERS:
            out["not a company"] += 1
        else:
            entry = companies.setdefault(key, {"spellings": collections.Counter(), "rows": []})
            entry["spellings"][row["company"]] += 1
            entry["rows"].append(row)
    for entry in companies.values():
        entry["name"] = max(entry["spellings"].items(), key=lambda kv: kv[1])[0]   # a tie keeps the first met
    return companies, out


def known_from_csv(path) -> list:
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        cols = {(h or "").strip().lower(): h for h in reader.fieldnames or []}
        name = cols.get("name") or cols.get("company") or cols.get("company name")
        domain = cols.get("domain") or cols.get("website")
        if not name or not domain:
            raise ValueError(f"{path}: needs a name and a domain column")
        return [(r[name], r[domain]) for r in reader if (r.get(name) or "").strip() and (r.get(domain) or "").strip()]


def known_from_entities(folder) -> list:
    """The title and the `domain:` anchor of every page in 03-entities/org/, the template and placeholders left out."""
    pairs = []
    for slug in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        page = os.path.join(folder, slug, f"{slug}.md")
        if slug.startswith("_") or not os.path.isfile(page):
            continue
        with open(page, encoding="utf-8") as f:
            text = f.read()
        title = re.search(r"^# (.+)$", text, re.M)
        domain = re.search(r"^\s*domain:\s*(\S+)", text, re.M)
        if title and domain and not domain.group(1).startswith(("<", "/")):
            pairs.append((title.group(1).strip(), domain.group(1)))
    return pairs


def match(companies, out, known) -> dict:
    domains = collections.defaultdict(set)
    for name, domain in known:
        key, d = norm_company(name), norm_domain(domain)
        if key and d:
            domains[key].add(d)
    result = {"companies": [], "unmatched": [], "ambiguous": [], "out": collections.Counter(out)}
    for key in sorted(companies):
        entry, found = companies[key], sorted(domains.get(key, ()))
        base = {"name": entry["name"], "key": key, "connections": len(entry["rows"])}
        if len(found) == 1:
            result["companies"].append({**base, "domain": found[0]})
        elif found:
            result["ambiguous"].append({**base, "domains": found})
            result["out"]["ambiguous name"] += len(entry["rows"])
        else:
            result["unmatched"].append(base)
            result["out"]["no domain by name"] += len(entry["rows"])
    result["out"] = {r: result["out"][r] for r in OUT_REASONS}
    return result


def people(companies, name) -> list:
    entry = companies.get(norm_company(name))
    if not entry:
        return []
    return [{"name": f"{r['first']} {r['last']}".strip(), "position": r["position"], "company": r["company"],
             "linkedin": r["url"], "connected_on": r["connected_on"]} for r in entry["rows"]]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source")
    ap.add_argument("--entities", action="append", default=[])
    ap.add_argument("--known", action="append", default=[])
    ap.add_argument("--people")
    a = ap.parse_args(argv)
    try:
        rows = read_rows(a.source)
        companies, out = group(rows)
        if a.people is not None:
            print(json.dumps(people(companies, a.people), ensure_ascii=False, indent=1))
            return 0
        known = [p for d in a.entities for p in known_from_entities(d)] + [p for k in a.known for p in known_from_csv(k)]
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        print(f"linkedin_connections: {e}", file=sys.stderr)
        return 2
    result = match(companies, out, known)
    print(json.dumps({"source": a.source, "rows": len(rows), **result}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
