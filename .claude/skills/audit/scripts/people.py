"""Phase 6: the people on the closed deals of the sales pipeline, by role, seniority and function. Reads JSON, never the network.
Seniority and function are read from the job title, because hs_seniority and hs_role are rarely filled.
The role comes from the scope's role_field, its prefixes stripped, mapped to a function by role_to_function.
No name, email or phone is written to the outputs."""
import collections, json, os, re, sys, unicodedata
from crmprofile import stage_labels, closed_kinds, filled, in_scope_contacts
from winloss import rate_table
from scope import cli

LEVELS = ["C-level", "VP", "Director or Head", "Manager or Lead", "Individual contributor"]
NOT_PRESIDENT = r"(?<!vice )(?<!vice-)\bpresidente?\b"
# Italian owners and boards: an amministratore runs the company unless he runs its systems, a socio owns part of it
# unless the word is the socio-sanitario of a care worker.
AMMINISTRATORE = r"\bamministrat(ore|rice)\b(?! di sistema)(?! di sistemi)(?! di rete)"
SOCIO = r"\bsoci[oa]\b(?!-sanitari)(?! sanitari)"

SENIORITY_RULES = [
    ("C-level", r"\bchief\b|\bceo\b|\bcoo\b|\bcfo\b|\bcmo\b|\bcto\b|\bcdo\b|\bdg\b|" + NOT_PRESIDENT + r"|direct(eur|rice) general"
                r"|dirett(ore|rice) general|\bgeneral manager\b|\bmanaging director\b|\bfounder\b|fondat|^partners?$"
                r"|\b(managing|senior|equity) partner\b|& partner\b|\btitolar[ei]\b|" + SOCIO + "|" + AMMINISTRATORE),
    ("VP", r"\bvice[ -]?presidente?\b|\bvp\b|\bsvp\b|\bevp\b"),
    ("Director or Head", r"\bdirector\b|\bdirect(eur|rice)\b|\bdirett(ore|rice)\b|\bhead\b|\bdrh\b|\bdir\b|\bdsi\b"),
    ("Manager or Lead", r"\bmanager\b|\bresponsable\b|\bresponsabil[ei]\b|\bresp\b|\blead\b|\bchef\b|\bcapo"),
    ("Individual contributor", r"specialist|\banalysts?\b|\banalyste\b|\banalist[ai]\b|coordinat|\bofficer\b|ingenieur|engineer"
                               r"|\bingegner[ei]\b|\bexpert\b|scientist|consultant|\bconsulent[ei]\b|assistant|\bassistent[ei]\b"
                               r"|\btecnico\b|technicien|\bassociate\b|\bchargee? de\b|stagiaire|\bstagist[ai]\b|\bintern\b"
                               r"|developer|developpeur|\bsviluppator[ei]\b|\baccount executive\b|\bkey account\b|\bhrbp\b|controller"
                               r"|\bimpiegat[aeio]\b|\baddett[aeio]\b|(?<!ufficio )(?<!direzione )(?<!area )\bcommercial[ei]\b"
                               r"|\bvendit(or|ric)[ei]\b|\bagent[ei]\b"),
]
HS_SENIORITY = {"executive": "C-level", "owner": "C-level", "partner": "C-level", "vp": "VP", "director": "Director or Head",
                "manager": "Manager or Lead", "senior": "Individual contributor", "employee": "Individual contributor",
                "entry": "Individual contributor"}

FUNCTION_RULES = [
    ("HR and Talent", r"\bhr\b|\brh\b|\bdrh\b|\bhrbp\b|\bpeople\b|\btalents?\b|\blearning\b|l&d|\bformation\b|\bformazione\b|recrut"
                      r"|recruit|\bcampus\b|\becoles?\b|universit|\bacademic\b|\bemployer\b|employeur|\btraining\b|\beducation\b"
                      r"|ressources humaines|risorse umane|\b(del|ufficio) personale\b|human resources"),
    ("Data, AI and Digital", r"\bdata\b|\bdati\b|\bai\b|\bia\b|\bnumerique\b|\banalytics?\b|\bdonnees\b|a&i|artificial intelligence"
                             r"|intelligenza artificiale|\bit\b|\bis\b|\btechnology\b|\binformatic[aio]\b|sistemi informativi"
                             r"|\bcdo\b|\bcto\b|\bdsi\b"),
    ("Finance", r"\bcfo\b|\bfinance\b|\bfinanci(er|ere|al)\b|\bfinanza\b|\bfinanziari[oa]\b|\bbudget\b|\bamministrativ[oa]\b"
                r"|(?<!consiglio di )(?<!consigliere di )\bamministrazione\b"),
    ("Marketing and Sales", r"\bmarketing\b|\bcmo\b|\bsales\b|business development|\baccount\b|\bcommunication\b|\bcomunicazione\b"
                            r"|e-?commerce|\balliance\b|partner development|\bchannel\b|\bd2c\b|\bcommercial[ei]?\b|\bvendit"
                            r"|\bagent[ei]\b|\bcapo ?area\b|\barea manager\b"),
    ("Data, AI and Digital", r"\bdigital[ei]?\b"),
    ("General management", r"\bceo\b|\bcoo\b|\bdg\b|chief executive|direct(eur|rice) general|dirett(ore|rice) general"
                           r"|\bgeneral manager\b|\bmanaging director\b|" + NOT_PRESIDENT + r"|founder|fondat|\bpartner\b|chief operating"
                           r"|\bops\b|operations|\btitolar[ei]\b|" + SOCIO + "|" + AMMINISTRATORE),
]
# The rules above, rendered as words for the source page, so a reader of the report can apply them by hand. The renderer
# reads the patterns themselves: a rule written with a construct it does not know raises, and the list is never retyped.
ELLIPSIS = "\u2026"


def top_level(pattern: str, sep: str = "|") -> list:
    parts, depth, cur = [], 0, ""
    for ch in pattern:
        depth += ch == "("
        depth -= ch == ")"
        if ch == sep and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return parts + [cur]


def expand(body: str) -> list:
    """Every string a pattern body made of literals, (a|b) groups, [ab] classes and ? optionals matches, in order."""
    if not body:
        return [""]
    if body[0] == "(":
        depth, i = 0, 0
        for i, ch in enumerate(body):
            depth += ch == "("
            depth -= ch == ")"
            if depth == 0:
                break
        options = [w for alt in top_level(body[1:i]) for w in expand(alt)]
        rest = body[i + 1:]
    elif body[0] == "[":
        i = body.index("]")
        options, rest = list(body[1:i]), body[i + 1:]
    elif body[0] in "\\|)]^$*+{}.":
        raise ValueError(f"the rule renderer reads no {body[0]!r}: {body}")
    else:
        options, rest = [body[0]], body[1:]
    if rest.startswith("?"):
        options, rest = [""] + options, rest[1:]
    return [o + tail for o in options for tail in expand(rest)]


def terms(pattern: str) -> list:
    """One readable term per string a rule matches: a whole word as written, an ellipsis where it also matches inside a longer word."""
    out = []
    for alt in top_level(pattern):
        notes = []
        behind = re.findall(r"\(\?<!([^)]*)\)", alt)
        if behind:
            notes.append("not after " + " or ".join(dict.fromkeys(b.strip(" -") for b in behind)))
            alt = re.sub(r"\(\?<![^)]*\)", "", alt)
        ahead = re.findall(r"\(\?!([^)]*)\)", alt)
        if ahead:
            notes.append("not before " + " or ".join(dict.fromkeys(a.strip(" -") for a in ahead)))
            alt = re.sub(r"\(\?![^)]*\)", "", alt)
        whole = alt.startswith("^") and alt.endswith("$")
        if whole:
            notes.append("the whole title")
            alt = alt[1:-1]
        start, end = alt.startswith("\\b") or whole, alt.endswith("\\b") or whole
        for word in expand(alt.replace("\\b", "")):
            text = ("" if start else ELLIPSIS) + word + ("" if end else ELLIPSIS)
            out.append(text + (f" ({', '.join(notes)})" if notes else ""))
    return out


def rule_lines() -> list:
    """The level and function rules as the source page lists them, in the order they are tried."""
    fallback = {}
    for value, level in HS_SENIORITY.items():
        fallback.setdefault(level, []).append(value)
    said = "; ".join(f"{', '.join(v)} as {k}" for k, v in sorted(fallback.items(), key=lambda kv: LEVELS.index(kv[0])))
    lines = [f"The level and the function of a contact are read from its job title, lower-cased and with its accents removed, by the first "
             f"rule below that matches, in the order listed. A term matches as a whole word, and an ellipsis ({ELLIPSIS}) before or after a "
             f"term means it also matches inside a longer word.", ""]
    lines += [f"- **Level, {label}**: " + "; ".join(terms(pattern)) + "." for label, pattern in SENIORITY_RULES]
    lines += ["", f"A title no level rule matches, or an empty one, reads the seniority field: {said}. A title with neither reads "
                  "(unclassified), and a contact with no title and no seniority (no title). The level of a deal is that of its most senior "
                  "contact, in the order of the levels above.", ""]
    lines += [f"- **Function, {label}**: " + "; ".join(terms(pattern)) + "." for label, pattern in FUNCTION_RULES]
    lines += ["", "A title no function rule matches reads Other, and an empty one (no title)."]
    return lines


APOSTROPHES = {0x2018: "'", 0x2019: "'", 0x02BC: "'"}   # a typed apostrophe has no ASCII form and would glue dell'ufficio


def norm(text) -> str:
    s = unicodedata.normalize("NFKD", str(text or "").translate(APOSTROPHES)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def roles(value, prefixes=()) -> list:
    out = []
    for part in str(value or "").split(";"):
        part = part.strip()
        for p in prefixes:
            if part.startswith(p):
                part = part[len(p):]
                break
        if part:
            out.append(part.replace("-", " "))
    return out


def seniority(title, hs_seniority) -> str:
    t = norm(title)
    if not t:
        return HS_SENIORITY.get(norm(hs_seniority), "(no title)")
    for label, pattern in SENIORITY_RULES:
        if re.search(pattern, t):
            return label
    return HS_SENIORITY.get(norm(hs_seniority), "(unclassified)")


def function(title) -> str:
    t = norm(title)
    if not t:
        return "(no title)"
    for label, pattern in FUNCTION_RULES:
        if re.search(pattern, t):
            return label
    return "Other"


def deal_level(levels: list) -> str:
    if not levels:
        return "(no contact)"
    ranked = [l for l in LEVELS if l in levels]
    if ranked:
        return ranked[0]
    return "(unclassified)" if "(unclassified)" in levels else "(no titled contact)"


def deal_keys(values: list, n_contacts: int, empty: str) -> list:
    """The values a deal carries, placeholders left out; a deal with none says why."""
    real = sorted({v for v in values if not v.startswith("(")})
    return real or (["(no contact)"] if n_contacts == 0 else [empty])


def carried_table(deals: list) -> dict:
    return rate_table([(v, o) for values, o in deals for v in (sorted(set(values)) or [None])])


def combos(deals: list) -> dict:
    """Deals with two or more contacts, each contact counted, '(none)' for a contact with no value."""
    return rate_table([(" + ".join(sorted({v for vals in per_contact for v in (vals or ["(none)"])})), o)
                       for per_contact, o in deals if len(per_contact) >= 2])


def agreement(ppl: list, role_to_function: dict) -> dict:
    """Per contact with a mapped role and a title: does any of its roles map to the title-read function."""
    rows = [p for p in ppl if p["function"] != "(no title)" and any(r in role_to_function for r in p["roles"])]
    return {"contacts": len(rows), "agree": sum(any(role_to_function.get(r) == p["function"] for r in p["roles"]) for p in rows)}


def repeat_contacts(company_deals: dict) -> dict:
    repeat = {k: v for k, v in company_deals.items() if len(v) > 1}
    testable = [v for v in repeat.values() if sum(1 for cids in v if cids) >= 2]
    same = sum(1 for v in testable if any(n > 1 for n in collections.Counter(c for cids in v for c in set(cids)).values()))
    return {"companies": len(repeat), "testable": len(testable), "same_contact_returns": same}


def counts(keys_per_deal: list) -> dict:
    return dict(collections.Counter(v for keys in keys_per_deal for v in keys).most_common())


def people(raw: dict, scope: dict) -> dict:
    raw = in_scope_contacts(raw, scope)
    stages = stage_labels(raw["pipelines"])
    kinds = closed_kinds(raw["pipelines"])
    dc = raw["assoc-deals-contacts"]
    dco = raw["assoc-deals-companies"]
    contacts = {c["id"]: c for c in raw["contacts"]}
    role_field, prefixes = scope.get("role_field"), tuple(scope["role_prefixes"])
    type_labels = {o["value"]: o["label"] for p in raw["deal_properties"] if p["name"] == "dealtype" for o in p.get("options", [])}

    def person(cid):
        p = contacts.get(cid, {}).get("properties", {})
        return {"roles": roles(p.get(role_field) if role_field else None, prefixes), "seniority": seniority(p.get("jobtitle"), p.get("hs_seniority")),
                "function": function(p.get("jobtitle")), "title": norm(p.get("jobtitle"))}

    closed, open_ = [], []
    for d in raw["deals"]:
        pl, st = stages.get(d["properties"].get("dealstage"), ("", ""))
        if pl != scope["sales_pipeline"]:
            continue
        ppl = [person(l["id"]) for l in dc.get(d["id"], [])]
        row = {"id": d["id"], "type": type_labels.get(d["properties"].get("dealtype"), d["properties"].get("dealtype") or "(none)"),
               "people": ppl, "cids": [l["id"] for l in dc.get(d["id"], [])]}
        if d["properties"].get("dealstage") in kinds:
            row["outcome"] = kinds[d["properties"]["dealstage"]]
            closed.append(row)
        else:
            open_.append(row)

    R = lambda r: deal_keys([x for p in r["people"] for x in p["roles"]], len(r["cids"]), "(no role on any contact)")
    F = lambda r: deal_keys([p["function"] for p in r["people"]], len(r["cids"]), "(no titled contact)")
    S = lambda r: [p["seniority"] for p in r["people"]]
    RC = lambda r: [p["roles"] for p in r["people"]]
    FC = lambda r: [[p["function"]] for p in r["people"]]
    cids = {c for r in closed for c in r["cids"]}
    all_people = [person(c) for c in sorted(cids)]

    by_type = {}
    for t in sorted({r["type"] for r in closed}):
        rows = [r for r in closed if r["type"] == t]
        by_type[t] = {"deals": {o: sum(r["outcome"] == o for r in rows) for o in ("won", "lost")},
                      "function_carried": carried_table([(F(r), r["outcome"]) for r in rows]),
                      "role_carried": carried_table([(R(r), r["outcome"]) for r in rows]),
                      "level": rate_table([(deal_level(S(r)), r["outcome"]) for r in rows])}

    company_deals = collections.defaultdict(list)
    for r in closed:
        links = dco.get(r["id"], [])
        first = [l for l in links if "Primary" in l["labels"]] or links
        if first:
            company_deals[first[0]["id"]].append(r["cids"])

    return {
        "population": {"closed_deals": {o: sum(r["outcome"] == o for r in closed) for o in ("won", "lost")},
                       "links": sum(len(r["cids"]) for r in closed), "contacts": len(cids), "open_deals": len(open_)},
        "contacts_fill": {f: sum(1 for c in cids if filled(contacts.get(c, {}).get("properties", {}).get(f)))
                          for f in ["jobtitle"] + ([role_field] if role_field else []) + ["hs_seniority", "hs_role"]},
        "contacts_per_deal": {o: dict(sorted(collections.Counter(len(r["cids"]) for r in closed if r["outcome"] == o).items()))
                              for o in ("won", "lost")},
        "contacts_by_role": dict(collections.Counter(x for p in all_people for x in (p["roles"] or ["(none)"])).most_common()),
        "contacts_by_seniority": dict(collections.Counter(p["seniority"] for p in all_people).most_common()),
        "contacts_by_function": dict(collections.Counter(p["function"] for p in all_people).most_common()),
        "role_carried": carried_table([(R(r), r["outcome"]) for r in closed]),
        "function_carried": carried_table([(F(r), r["outcome"]) for r in closed]),
        "deal_level": rate_table([(deal_level(S(r)), r["outcome"]) for r in closed]),
        "function_combos": combos([(FC(r), r["outcome"]) for r in closed]),
        "role_combos": combos([(RC(r), r["outcome"]) for r in closed]),
        "by_type": by_type,
        "role_function_agreement": agreement(all_people, scope["role_to_function"]),
        "repeat_companies": repeat_contacts(company_deals),
        "open": {"role_carried": counts([R(r) for r in open_]), "function_carried": counts([F(r) for r in open_]),
                 "deal_level": dict(collections.Counter(deal_level(S(r)) for r in open_).most_common()),
                 "contacts_per_deal": dict(sorted(collections.Counter(len(r["cids"]) for r in open_).items()))},
    }, all_people


def titles_table(all_people: list) -> str:
    c = collections.Counter((p["title"], p["seniority"], p["function"]) for p in all_people if p["title"])
    lines = ["title\tcount\tseniority\tfunction"]
    lines += [f"{t}\t{n}\t{s}\t{f}" for (t, s, f), n in sorted(c.items(), key=lambda kv: (kv[0][2], kv[0][1], kv[0][0]))]
    return "\n".join(lines) + "\n"


def summary(p: dict) -> str:
    def table(name, rows):
        out = [f"\n## {name}\n", "| value | won | lost | win rate |", "|---|---|---|---|"]
        out += [f"| {k} | {v['won']} | {v['lost']} | {v['win_rate']} |" for k, v in rows.items()]
        return "\n".join(out)
    pop = p["population"]
    head = [f"# Phase 6, the people on the closed deals of the sales pipeline\n",
            f"{pop['closed_deals']['won']} won and {pop['closed_deals']['lost']} lost deals, {pop['links']} links, "
            f"{pop['contacts']} contacts. Open deals shown apart: {pop['open_deals']}.\n",
            f"Fill on the {pop['contacts']} contacts: " + ", ".join(f"{k} {v}" for k, v in p["contacts_fill"].items()),
            f"\nContacts per deal, won: {p['contacts_per_deal']['won']}; lost: {p['contacts_per_deal']['lost']}",
            f"\nContacts by role: {p['contacts_by_role']}", f"\nContacts by seniority: {p['contacts_by_seniority']}",
            f"\nContacts by function: {p['contacts_by_function']}",
            f"\nRole field against title-read function, per contact with a mapped role and a title: {p['role_function_agreement']}",
            f"\nCompanies with more than one closed deal: {p['repeat_companies']}"]
    body = [table("Win rate by role carried", p["role_carried"]), table("Win rate by function carried", p["function_carried"]),
            table("Win rate by deal level", p["deal_level"]), table("Function combinations, deals with 2+ contacts (one value: every contact carried it)", p["function_combos"]),
            table("Role combinations, deals with 2+ contacts, (none) for a contact with no role (one value: every contact carried it)",
                  p["role_combos"])]
    for t, v in p["by_type"].items():
        body.append(f"\n## Deal type: {t}, won {v['deals']['won']}, lost {v['deals']['lost']}")
        body.append(table(f"{t}, function carried", v["function_carried"]))
        body.append(table(f"{t}, role carried", v["role_carried"]))
        body.append(table(f"{t}, level", v["level"]))
    body.append(f"\n## Open deals\n\n{json.dumps(p['open'], ensure_ascii=False)}")
    return "\n".join(head + body) + "\n"


def main(scope: dict, day_dir: str):
    raw_dir = os.path.join(day_dir, "raw")
    raw = {}
    for name in ("pipelines", "deals", "contacts", "assoc-deals-contacts", "assoc-deals-companies"):
        with open(os.path.join(raw_dir, f"{name}.json"), encoding="utf-8") as f:
            raw[name] = json.load(f)
    with open(os.path.join(day_dir, "schema", "schema.json"), encoding="utf-8") as f:
        raw["deal_properties"] = json.load(f)["objects"]["deals"]["properties"]
    out, all_people = people(raw, scope)
    d = os.path.join(day_dir, "derived")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "people.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(os.path.join(d, "people-summary.md"), "w", encoding="utf-8") as f:
        f.write(summary(out))
    with open(os.path.join(d, "people-titles.tsv"), "w", encoding="utf-8") as f:
        f.write(titles_table(all_people))
    print(summary(out))


if __name__ == "__main__":
    main(*cli(sys.argv))
