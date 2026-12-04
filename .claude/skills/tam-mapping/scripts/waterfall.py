"""Merge what each provider returned into one TAM: dedupe by domain, fill each field from the first
provider that has it, place each company on the broad criteria, and count. Reads files, never the network.

Usage: python3 waterfall.py --criteria criteria.json --raw DIR --order p1 p2 ... --out tam.csv
                            [--crm crm-domains.txt] [--price p1=0.01 ...]

--raw DIR    one CSV per provider, named {provider}.csv, with any of the columns
             domain, name, industry, employees, revenue, country, region, city, founded, linkedin_url, description
--order      the providers in waterfall order: for each field the first non-empty value wins
--crm        one domain per line, the companies the CRM already holds
--price      price per company, for the cost actually spent (companies each provider returned)

criteria.json, written by the run from the ICP and the exclusion rules:
  {"industries": [...], "employees": [min, max], "countries": [...],
   "core": {"industries": [...], "employees": [min, max], "countries": [...]},
   "segments": [{"name": "...", "employees": [min, max]}],
   "exclude": {"domains": [...], "keywords": [...]}}
  The top level is the broad range (the acceptable range), `core` the sweet spot. An empty list or a
  missing key means the criterion does not filter.

Writes the CSV and prints the summary in markdown: companies kept and dropped by reason, counts by
segment, size band and country, the coverage of every field, and what each provider contributed.
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, OrderedDict

FIELDS = ("domain", "name", "industry", "employees", "revenue", "country", "region", "city", "founded",
          "linkedin_url", "description")
OUT = FIELDS + ("employee_band", "segment", "icp_fit", "fit_reason", "in_crm", "sources")
BANDS = ((1, 10), (11, 50), (51, 200), (201, 500), (501, 1000), (1001, 5000), (5001, None))


def norm_domain(value):
    value = (value or "").strip().lower()
    value = re.sub(r"^[a-z]+://", "", value).split("/")[0].split("?")[0]
    return value[4:] if value.startswith("www.") else value


def number(value):
    digits = re.sub(r"[^\d]", "", str(value or ""))
    return int(digits) if digits else None


def band(employees):
    if employees is None:
        return ""
    for low, high in BANDS:
        if high is None or employees <= high:
            return f"{low}+" if high is None else f"{low}-{high}"
    return ""


def low(values):
    return [v.strip().lower() for v in (values or []) if v.strip()]


def matches(row, crit):
    """Return (ok, reasons) of a row against one level of criteria."""
    reasons, ok = [], True
    industries = low(crit.get("industries"))
    if industries:
        hit = any(i in (row["industry"] or "").lower() for i in industries)
        ok &= hit
        if hit:
            reasons.append("industry")
    rng = crit.get("employees") or []
    if len(rng) == 2:
        emp = number(row["employees"])
        hit = emp is not None and (rng[0] is None or emp >= rng[0]) and (rng[1] is None or emp <= rng[1])
        ok &= hit
        if hit:
            reasons.append("size")
    countries = low(crit.get("countries"))
    if countries:
        hit = (row["country"] or "").strip().lower() in countries
        ok &= hit
        if hit:
            reasons.append("geography")
    return ok, reasons


def read_provider(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [{k: (r.get(k) or "").strip() for k in FIELDS} for r in csv.DictReader(handle)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--criteria", required=True)
    parser.add_argument("--raw", required=True)
    parser.add_argument("--order", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--crm")
    parser.add_argument("--price", nargs="*", default=[])
    args = parser.parse_args()

    crit = json.load(open(args.criteria, encoding="utf-8"))
    crm = set()
    if args.crm and os.path.exists(args.crm):
        crm = {norm_domain(l) for l in open(args.crm, encoding="utf-8") if l.strip()}
    prices = {k: float(v) for k, _, v in (p.partition("=") for p in args.price)}

    merged, dropped, returned = OrderedDict(), Counter(), Counter()
    for provider in args.order:
        path = os.path.join(args.raw, f"{provider}.csv")
        if not os.path.exists(path):
            continue
        for row in read_provider(path):
            returned[provider] += 1
            key = norm_domain(row["domain"])
            if not key:
                dropped["no domain"] += 1
                continue
            target = merged.setdefault(key, {"domain": key, "sources": OrderedDict()})
            for field in FIELDS[1:]:
                if not target.get(field) and row[field]:
                    target[field] = row[field]
                    target["sources"][field] = provider
    duplicates = sum(returned.values()) - dropped["no domain"] - len(merged)

    excl = crit.get("exclude") or {}
    excl_domains = {norm_domain(d) for d in excl.get("domains", [])}
    excl_words = low(excl.get("keywords"))
    kept = []
    for key, row in merged.items():
        row = {f: row.get(f, "") for f in FIELDS} | {"sources": row["sources"]}
        text = f"{row['name']} {row['industry']} {row['description']}".lower()
        if key in excl_domains or any(w in text for w in excl_words):
            dropped["excluded"] += 1
            continue
        broad_ok, _ = matches(row, crit)
        if not broad_ok:
            dropped["outside the broad criteria"] += 1
            continue
        core_ok, reasons = matches(row, crit.get("core") or {})
        emp = number(row["employees"])
        row["employee_band"] = band(emp)
        row["segment"] = next((s["name"] for s in crit.get("segments", [])
                               if emp is not None and len(s.get("employees", [])) == 2
                               and (s["employees"][0] is None or emp >= s["employees"][0])
                               and (s["employees"][1] is None or emp <= s["employees"][1])), "")
        row["icp_fit"] = "core" if core_ok and crit.get("core") else "adjacent"
        row["fit_reason"] = ("sweet spot on " + ", ".join(reasons)) if row["icp_fit"] == "core" else \
            "inside the broad range" + (f", sweet spot on {', '.join(reasons)}" if reasons else "")
        row["in_crm"] = "yes" if key in crm else "no"
        row["sources"] = "; ".join(f"{f}={p}" for f, p in row["sources"].items())
        kept.append(row)

    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUT)
        writer.writeheader()
        writer.writerows({k: r.get(k, "") for k in OUT} for r in kept)

    total = len(kept)
    print(f"Companies: {total} kept. Returned {sum(returned.values())}, {duplicates} duplicate domains merged"
          + "".join(f", {n} {k}" for k, n in dropped.items() if n) + ".")

    def table(title, counter, order=None):
        print(f"\n### By {title}\n\n| {title[0].upper() + title[1:]} | Companies |\n|---|---|")
        key = order or (lambda kv: (-kv[1], kv[0]))
        for name, n in sorted(counter.items(), key=key):
            print(f"| {name or 'unknown'} | {n} |")

    table("segment", Counter(r["segment"] for r in kept))
    table("size band", Counter(r["employee_band"] for r in kept),
          order=lambda kv: number(kv[0].split("-")[0].rstrip("+")) or 10 ** 9)
    table("country", Counter(r["country"] for r in kept))
    table("ICP fit", Counter(r["icp_fit"] for r in kept))
    print(f"\nAlready in the CRM: {sum(r['in_crm'] == 'yes' for r in kept)} of {total}.")
    print("\n### Field coverage\n\n| Field | Filled | Share |\n|---|---|---|")
    for field in FIELDS:
        filled = sum(1 for r in kept if r.get(field))
        print(f"| {field} | {filled} | {filled / total:.0%} |" if total else f"| {field} | 0 | 0% |")
    print("\n### Providers\n\n| Provider | Returned | Fields filled | Cost |\n|---|---|---|---|")
    filled_by = Counter(p.split("=")[1] for r in kept for p in r["sources"].split("; ") if "=" in p)
    for provider in args.order:
        cost = f"{returned[provider] * prices[provider]:,.2f}" if provider in prices else "not given"
        print(f"| {provider} | {returned[provider]} | {filled_by[provider]} | {cost} |")


if __name__ == "__main__":
    sys.exit(main())
