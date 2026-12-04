#!/usr/bin/env python3
"""hygiene.py, the deterministic half of crm-hygiene. Standard library only.

    fields      completeness and validity of a batch against the mapped fields
    activities  the meetings and received emails no CRM activity records
    nextstep    the open deals with no future event booked with their people

fields:     hygiene.py fields <records.csv> <fields.json>
            records.csv has the columns object, id, name and one column per slug.
            fields.json is a list of {"object", "field", "slug", "rule", "writer",
            "options"}: rule is text, url, linkedin, email, date, number or option;
            writer is enrichment, person, skill or computed. A computed field is
            never counted: the CRM fills it and nobody writes it.
activities: hygiene.py activities <events.csv> <logged.csv> [--today YYYY-MM-DD]
            both carry contact, date (YYYY-MM-DD), kind; events.csv adds subject
            and source. Only events up to today count, a booked one has not
            happened. An event is logged when the same contact has an activity
            of the same kind within one day of it.
nextstep:   hygiene.py nextstep <deals.csv> <events.csv> [--today YYYY-MM-DD]
            deals.csv carries deal, stage, contacts (emails split by ;) and open
            (yes or no); events.csv as above.

Every value `/` counts as complete: looked, and nothing there.
"""

import csv
import datetime
import json
import re
import sys

RULES = {
    "url": re.compile(r"^(https?://)?[\w.-]+\.[a-z]{2,}(/\S*)?$", re.I),
    "linkedin": re.compile(r"^(https?://)?([\w-]+\.)?linkedin\.com/\S+$", re.I),
    "email": re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.I),
}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(handle)]


def to_date(value):
    try:
        return datetime.date.fromisoformat(value[:10])
    except ValueError:
        return None


def broken(value, spec):
    """The rule a filled value breaks, or None when it holds."""
    rule = spec.get("rule", "text")
    if rule in RULES:
        return None if RULES[rule].match(value) else rule
    if rule == "date":
        return None if to_date(value) else "date"
    if rule == "number":
        try:
            float(re.sub(r"[\s,]", "", value))
            return None
        except ValueError:
            return "number"
    if rule == "option":
        allowed = {o.lower() for o in spec.get("options", [])}
        parts = [p.strip().lower() for p in value.split(";") if p.strip()]
        return None if allowed and all(p in allowed for p in parts) else "option"
    return None


def cmd_fields(records_path, fields_path):
    records = read_csv(records_path)
    with open(fields_path, encoding="utf-8") as handle:
        specs = [s for s in json.load(handle) if s.get("writer") != "computed"]
    print("## Completeness\n")
    print("| Object | Field | Slug | Records | Filled | / | Empty | Invalid | Complete |")
    print("|---|---|---|---|---|---|---|---|---|")
    gaps = {}
    for spec in specs:
        rows = [r for r in records if r.get("object", "").lower() == spec["object"].lower()]
        filled = looked = empty = invalid = 0
        for row in rows:
            value = row.get(spec["slug"], "")
            key = (row.get("object", ""), row.get("name") or row.get("id", ""))
            if value == "/":
                looked += 1
            elif not value:
                empty += 1
                gaps.setdefault(key, {"empty": [], "invalid": []})["empty"].append(spec["field"])
            elif broken(value, spec):
                invalid += 1
                gaps.setdefault(key, {"empty": [], "invalid": []})["invalid"].append(
                    f"{spec['field']} ({broken(value, spec)}: {value})")
            else:
                filled += 1
        share = f"{round(100 * (filled + looked) / len(rows))}%" if rows else "/"
        print(f"| {spec['object']} | {spec['field']} | {spec['slug']} | {len(rows)} | {filled} | {looked} | {empty} | {invalid} | {share} |")
    print("\n## Records with gaps\n")
    if not gaps:
        print("None: every mapped field is filled and valid.")
        return 0
    print("| Object | Record | Empty | Invalid |")
    print("|---|---|---|---|")
    for (obj, name), gap in sorted(gaps.items()):
        print(f"| {obj} | {name} | {', '.join(gap['empty']) or '/'} | {'; '.join(gap['invalid']) or '/'} |")
    return 0


def cmd_activities(events_path, logged_path, today):
    logged = read_csv(logged_path)
    events = [r for r in read_csv(events_path) if (to_date(r.get("date", "")) or today) <= today]
    index = {}
    for row in logged:
        day = to_date(row.get("date", ""))
        if day:
            index.setdefault((row.get("contact", "").lower(), row.get("kind", "").lower()), []).append(day)
    missing = []
    for row in events:
        day = to_date(row.get("date", ""))
        days = index.get((row.get("contact", "").lower(), row.get("kind", "").lower()), [])
        if day and not any(abs((day - d).days) <= 1 for d in days):
            missing.append(row)
    print(f"\n## Activities not logged: {len(missing)} of {len(events)}\n")
    if missing:
        print("| Contact | Date | Kind | Subject | Source |")
        print("|---|---|---|---|---|")
        for row in sorted(missing, key=lambda r: (r.get("date", ""), r.get("contact", ""))):
            print(f"| {row.get('contact', '')} | {row.get('date', '')} | {row.get('kind', '')} | {row.get('subject', '')} | {row.get('source', '')} |")
    return 0


def cmd_nextstep(deals_path, events_path, today):
    deals, events = read_csv(deals_path), read_csv(events_path)
    booked = {}
    for row in events:
        day = to_date(row.get("date", ""))
        if day and day >= today:
            contact = row.get("contact", "").lower()
            booked[contact] = min(day, booked.get(contact, day))
    print(f"\n## Open deals with no next step booked, as of {today.isoformat()}\n")
    rows = []
    for deal in deals:
        if deal.get("open", "yes").lower() not in ("yes", "true", "1"):
            continue
        contacts = [c.strip().lower() for c in deal.get("contacts", "").split(";") if c.strip()]
        if not any(c in booked for c in contacts):
            rows.append(deal)
    if not rows:
        print("None: every open deal has an event booked with one of its people.")
        return 0
    print("| Deal | Stage | Contacts |")
    print("|---|---|---|")
    for deal in rows:
        print(f"| {deal.get('deal', '')} | {deal.get('stage', '')} | {deal.get('contacts', '') or '/'} |")
    return 0


def main(argv):
    if len(argv) >= 3 and argv[0] == "fields":
        return cmd_fields(argv[1], argv[2])
    today = datetime.date.today()
    if "--today" in argv:
        today = datetime.date.fromisoformat(argv[argv.index("--today") + 1])
    if len(argv) >= 3 and argv[0] == "activities":
        return cmd_activities(argv[1], argv[2], today)
    if len(argv) >= 3 and argv[0] == "nextstep":
        return cmd_nextstep(argv[1], argv[2], today)
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
