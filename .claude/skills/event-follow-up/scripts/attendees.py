#!/usr/bin/env python3
"""Normalise an event's attendee or registrant export into one table, and say the phase.

    python3 attendees.py <export.csv> --event-date YYYY-MM-DD [--today YYYY-MM-DD]
                         [--met "Name One,Name Two"] [--companies-out <path.csv>]

The export is whatever the event tool gives. Columns are found by their header, in English or
Italian: a full name or a first and a last name, the job title, the company, the email or the
company domain, and the attendance where the export carries it. The email is read only to
derive the company domain and is never printed: the table carries name, title, company,
domain and attendance, the business identity and nothing else. A personal mailbox (gmail and
the like) gives no domain and is flagged.

Attendance is one of: `attended`, `missed` (registered, did not attend), `met` (named with
--met, people the operator met in person, which wins over the export), `registered` (before
the event, or an export that carries no attendance). Rows are deduplicated on name plus
company. --companies-out writes the distinct companies, name and domain, for icp-qualifier.
"""
import argparse
import csv
import datetime as dt
import re
import sys

PERSONAL = {"gmail.com", "googlemail.com", "yahoo.com", "yahoo.it", "hotmail.com", "hotmail.it", "outlook.com",
            "outlook.it", "live.com", "icloud.com", "me.com", "libero.it", "virgilio.it", "proton.me", "protonmail.com", "aol.com"}
ATTENDED = {"attended", "yes", "si", "sì", "true", "1", "checked in", "checked-in", "present", "presente", "partecipato"}
MISSED = {"no-show", "no show", "noshow", "no", "false", "0", "absent", "assente", "not attended", "missed"}


def find(headers, *needles):
    """An exact header first, then a header containing a needle, in the order of the needles."""
    low = {h.lower().strip(): h for h in headers}
    for n in needles:
        if n in low:
            return low[n]
    for n in needles:
        for hl, h in low.items():
            if n in hl:
                return h
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("export")
    ap.add_argument("--event-date", required=True)
    ap.add_argument("--today", default=dt.date.today().isoformat())
    ap.add_argument("--met", default="")
    ap.add_argument("--companies-out")
    a = ap.parse_args()

    event, today = dt.date.fromisoformat(a.event_date), dt.date.fromisoformat(a.today)
    phase = "after" if today > event else "before"
    met = {m.strip().lower() for m in a.met.split(",") if m.strip()}

    with open(a.export, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = list(reader)
    col = {
        "full": find(headers, "full name", "nome completo", "name", "nome"),
        "first": find(headers, "first name", "first", "nome"),
        "last": find(headers, "last name", "last", "cognome", "surname"),
        "title": find(headers, "job title", "title", "role", "ruolo", "position", "posizione"),
        "company": find(headers, "company", "organization", "organisation", "azienda", "societ"),
        "email": find(headers, "email", "e-mail", "mail"),
        "domain": find(headers, "domain", "website", "dominio", "sito"),
        "status": find(headers, "attendance", "attended", "status", "checked in", "check-in", "presenza", "stato"),
    }
    if col["first"] and col["last"] and col["first"] != col["last"]:
        col["full"] = None
    if not (col["full"] or col["first"]) or not (col["company"] or col["email"] or col["domain"]):
        print("STOP: no attendees, the export carries no name column or no company, email or domain column")
        sys.exit(2)

    seen, out, flags = set(), [], 0
    for r in rows:
        name = (r.get(col["full"]) if col["full"] else f"{r.get(col['first'], '')} {r.get(col['last'], '') if col['last'] else ''}") or ""
        name = " ".join(name.split())
        if not name:
            continue
        company = " ".join((r.get(col["company"]) or "").split()) if col["company"] else ""
        domain = (r.get(col["domain"]) or "").strip().lower() if col["domain"] else ""
        domain = re.sub(r"^https?://", "", domain).removeprefix("www.").split("/")[0]
        note = ""
        if not domain and col["email"]:
            mail = (r.get(col["email"]) or "").strip().lower()
            host = mail.split("@")[-1] if "@" in mail else ""
            if host in PERSONAL:
                note = "personal mailbox, domain unresolved"
                flags += 1
            else:
                domain = host
        key = (name.lower(), company.lower() or domain)
        if key in seen:
            continue
        seen.add(key)
        raw = (r.get(col["status"]) or "").strip().lower() if col["status"] else ""
        if name.lower() in met:
            att = "met"
        elif phase == "before" or not raw:
            att = "registered"
        elif raw in ATTENDED:
            att = "attended"
        elif raw in MISSED or "regist" in raw:
            att = "missed"
        else:
            att = "registered"
        out.append({"name": name, "title": " ".join((r.get(col["title"]) or "").split()) if col["title"] else "",
                    "company": company, "domain": domain, "attendance": att, "note": note})

    print(f"event {event.isoformat()}, today {today.isoformat()}: phase {phase}")
    print("| Name | Title | Company | Domain | Attendance | Note |")
    print("|---|---|---|---|---|---|")
    for o in out:
        print(f"| {o['name']} | {o['title']} | {o['company']} | {o['domain']} | {o['attendance']} | {o['note']} |")
    counts = {k: sum(o["attendance"] == k for o in out) for k in ("attended", "missed", "met", "registered")}
    print(f"\n{len(out)} people, " + ", ".join(f"{v} {k}" for k, v in counts.items()) + f", {flags} with a personal mailbox.")
    unmatched = met - {o["name"].lower() for o in out}
    if unmatched:
        print("met but not in the export: " + ", ".join(sorted(unmatched)))

    if a.companies_out:
        companies = {}
        for o in out:
            k = o["domain"] or o["company"].lower()
            if k and k not in companies:
                companies[k] = (o["company"], o["domain"])
        with open(a.companies_out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["company", "domain"])
            w.writerows(companies.values())
        print(f"{len(companies)} companies written to {a.companies_out} for icp-qualifier")


if __name__ == "__main__":
    main()
