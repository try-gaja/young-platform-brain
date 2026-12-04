"""Phase 3: the profile of the extracted CRM. Reads JSON, never the network."""
import collections, datetime, json, os, re, sys
from typing import Optional
from scope import cli, out_of_scope_contact

BLANK = {"", "[]", "{}"}
NO_COMPANY = "(no company)"


def filled(value) -> bool:
    return value is not None and str(value).strip() not in BLANK


ZERO_IS_EMPTY = {"amount"}


def filled_field(name: str, value) -> bool:
    if not filled(value):
        return False
    return not (name in ZERO_IS_EMPTY and str(value).strip() in ("0", "0.0"))


def fill(records: list) -> dict:
    out = collections.Counter(k for r in records for k, v in r["properties"].items() if filled_field(k, v))
    return dict(out)


def norm_name(value: str) -> str:
    v = re.sub(r"[^\w\s]", " ", (value or "").lower())
    v = re.sub(r"\b(s\s?p\s?a|s\s?r\s?l|sas|sa|sarl|srl|spa|ltd|inc|gmbh|group|groupe)\b", " ", v)
    return " ".join(v.split())


def enum_counts(records: list, prop: dict) -> dict:
    labels = {o["value"]: o["label"] for o in prop.get("options", [])}
    out = collections.Counter()
    for r in records:
        raw = r["properties"].get(prop["name"])
        if not filled(raw):
            out["(empty)"] += 1
            continue
        for v in str(raw).split(";"):
            out[labels.get(v, v)] += 1
    return dict(out.most_common())


def norm_domain(value: str) -> str:
    v = (value or "").strip().lower()
    v = re.sub(r"^[a-z]+://", "", v)
    v = v.split("/")[0]
    return v[4:] if v.startswith("www.") else v


def duplicates(records: list, key) -> list:
    groups = collections.defaultdict(list)
    for r in records:
        k = key(r)
        if k:
            groups[k].append(r["id"])
    return sorted([sorted(ids, key=int) for ids in groups.values() if len(ids) > 1], key=lambda g: int(g[0]))


def in_scope_contacts(raw: dict, scope: dict) -> dict:
    """raw with the contacts the scope marks out of the audit left out: from the contacts, from the deals' contact links and
    from the contacts' company links. Every contact count the report states reads this view; the extraction keeps them and
    its manifest counts them."""
    out_ids = {c["id"] for c in raw.get("contacts", []) if out_of_scope_contact(c, scope)}
    if not out_ids:
        return raw
    view = dict(raw, contacts=[c for c in raw["contacts"] if c["id"] not in out_ids])
    if "assoc-deals-contacts" in raw:
        view["assoc-deals-contacts"] = {k: [l for l in v if l["id"] not in out_ids] for k, v in raw["assoc-deals-contacts"].items()}
    if "assoc-contacts-companies" in raw:
        view["assoc-contacts-companies"] = {k: v for k, v in raw["assoc-contacts-companies"].items() if k not in out_ids}
    return view


def stage_labels(pipelines: list) -> dict:
    return {s["id"]: (p["label"], s["label"]) for p in pipelines for s in p.get("stages", [])}


def closed_kinds(pipelines: list) -> dict:
    """stage id -> 'won' or 'lost' for every stage that closes a deal, read from the stage metadata the CRM holds
    (isClosed and probability, both strings), never from a label or a default id. A stage without metadata is open."""
    out = {}
    for p in pipelines:
        for s in p.get("stages", []):
            meta = s.get("metadata") or {}
            if str(meta.get("isClosed")).lower() != "true":
                continue
            try:
                out[s["id"]] = "won" if float(meta.get("probability")) >= 1.0 else "lost"
            except (TypeError, ValueError):
                continue
    return out


def deal_country(deal: dict, deal_companies: dict, companies: dict) -> Optional[str]:
    links = deal_companies.get(deal["id"], [])
    ordered = [l for l in links if "Primary" in l["labels"]] + [l for l in links if "Primary" not in l["labels"]]
    for l in ordered:
        c = companies.get(l["id"])
        if c and filled(c["properties"].get("country")):
            return c["properties"]["country"]
    return None


def country_key(deal: dict, deal_companies: dict, companies: dict) -> str:
    """The deal's country as a table row: (no company) when no company in scope is linked, (none) when none carries one."""
    if not any(l["id"] in companies for l in deal_companies.get(deal["id"], [])):
        return NO_COMPANY
    return deal_country(deal, deal_companies, companies) or "(none)"


def is_stale(deal: dict, closed_ids: set, today: datetime.date, days: int = 90) -> bool:
    """Open and silent: the last logged activity, else the creation, older than `days`.
    hs_lastmodifieddate is not used: HubSpot moves it when it recalculates a field."""
    p = deal["properties"]
    if p.get("dealstage") in closed_ids:
        return False
    last = p.get("notes_last_updated") or p.get("createdate")
    if not last:
        return False
    return (today - datetime.date.fromisoformat(last[:10])).days > days


# HubSpot's default properties only: a portal's own fields enter through the scope (role_field) or the schema (reasons).
KEY_FIELDS = {
    "deals": ["amount", "closedate", "dealtype", "hubspot_owner_id", "hs_analytics_source", "description",
              "closed_lost_reason", "closed_won_reason"],
    "contacts": ["email", "jobtitle", "hs_seniority", "hs_role", "hs_buying_role", "phone", "country", "hubspot_owner_id",
                 "lifecyclestage", "hs_last_sales_activity_timestamp"],
    "companies": ["domain", "country", "city", "industry", "numberofemployees", "annualrevenue", "hubspot_owner_id",
                  "type", "linkedin_company_page"],
}
REASON_FIELDS = ("closed_lost_reason", "closed_won_reason")
REASON_LIKE = re.compile(r"closed_(won|lost)_(reason|detail)")


def reason_fields(deal_properties: dict) -> list:
    """The default reason fields, plus every deal property of the schema named like one."""
    return list(REASON_FIELDS) + sorted(n for n in deal_properties if n not in REASON_FIELDS and REASON_LIKE.search(n))


def owner_name(owners: dict, oid) -> str:
    o = owners.get(str(oid)) if oid else None
    if not o:
        return "(none)"
    name = f"{o.get('firstName', '')} {o.get('lastName', '')}".strip() or o.get("email", oid)
    return name + (" (archived)" if o.get("archived") else "")


def object_fill(records: list, schema: dict, kind: str, extra: tuple = ()) -> dict:
    counts = fill(records)
    props = {p["name"]: p for p in schema["objects"][kind]["properties"]}
    total = len(records)
    custom = [n for n, p in props.items() if not p.get("hubspotDefined")]   # the CRM's own internal fields are never a gap of the team
    return {"total": total,
            "properties_filled_on_any": sum(1 for n in props if counts.get(n)),
            "properties_never_filled": sum(1 for n in props if not counts.get(n)),
            "custom_properties": len(custom), "custom_filled_on_any": sum(1 for n in custom if counts.get(n)),
            "custom_never_filled": sum(1 for n in custom if not counts.get(n)),
            "key_fields": {n: counts.get(n, 0) for n in KEY_FIELDS[kind] + [x for x in extra if x not in KEY_FIELDS[kind]]}}


def profile(raw: dict, schema: dict, scope: dict) -> dict:
    raw = in_scope_contacts(raw, scope)
    today = scope["snapshot_date"]
    stages = stage_labels(raw["pipelines"])
    kinds = closed_kinds(raw["pipelines"])
    closed = set(kinds)
    owners = {str(o["id"]): o for o in raw["owners"]}
    companies = {c["id"]: c for c in raw["companies"]["records"]}
    deals, contacts = raw["deals"], raw["contacts"]
    dprops = {p["name"]: p for p in schema["objects"]["deals"]["properties"]}
    reasons = reason_fields(dprops)
    dc, dk, kc = raw["assoc-deals-companies"], raw["assoc-deals-contacts"], raw["assoc-contacts-companies"]

    def stage_name(sid):
        pl, st = stages.get(sid, ("?", sid))
        return f"{pl} / {st}"

    def without_reason(kind):
        return sum(kinds.get(d["properties"].get("dealstage")) == kind
                   and not any(filled(d["properties"].get(f)) for f in reasons) for d in deals)

    p_deals = object_fill(deals, schema, "deals")
    p_deals.update({
        "by_stage": dict(collections.Counter(stage_name(d["properties"].get("dealstage")) for d in deals).most_common()),
        "by_type": enum_counts(deals, dprops["dealtype"]) if "dealtype" in dprops else {},
        "by_owner": dict(collections.Counter(owner_name(owners, d["properties"].get("hubspot_owner_id")) for d in deals).most_common()),
        "by_year": dict(sorted(collections.Counter((d["properties"].get("createdate") or "?")[:4] for d in deals).items())),
        "by_country": dict(collections.Counter(country_key(d, dc, companies) for d in deals).most_common()),
        "without": {"amount": sum(not filled_field("amount", d["properties"].get("amount")) for d in deals),
                    "closedate": sum(not filled(d["properties"].get("closedate")) for d in deals),
                    "company": sum(not dc.get(d["id"]) for d in deals),
                    "contact": sum(not dk.get(d["id"]) for d in deals)},
        "stale_open": sum(is_stale(d, closed, today) for d in deals),
        "open_past_closedate": sum(d["properties"].get("dealstage") not in closed and filled(d["properties"].get("closedate"))
                                   and d["properties"]["closedate"][:10] < today.isoformat() for d in deals),
        "closed_won_without_reason": without_reason("won"),
        "closed_lost_without_reason": without_reason("lost"),
    })
    in_sales = [d for d in deals if stages.get(d["properties"].get("dealstage"), ("", ""))[0] == scope["sales_pipeline"]]
    open_sales = [d for d in in_sales if d["properties"].get("dealstage") not in closed]
    p_deals["sales_pipeline"] = {
        "deals": len(in_sales), "open": len(open_sales),
        "stale_open": sum(is_stale(d, closed, today) for d in open_sales),
        "open_past_closedate": sum(filled(d["properties"].get("closedate")) and d["properties"]["closedate"][:10] < today.isoformat() for d in open_sales),
        "open_without_closedate": sum(not filled(d["properties"].get("closedate")) for d in open_sales),
        "closed_won_without_reason": sum(kinds.get(d["properties"]["dealstage"]) == "won" and not any(filled(d["properties"].get(f)) for f in reasons)
                                         for d in in_sales if d["properties"].get("dealstage") in stages),
        "closed_lost_without_reason": sum(kinds.get(d["properties"]["dealstage"]) == "lost" and not any(filled(d["properties"].get(f)) for f in reasons)
                                          for d in in_sales if d["properties"].get("dealstage") in stages),
        "by_country": dict(collections.Counter(country_key(d, dc, companies) for d in in_sales).most_common())}
    role_field = scope.get("role_field")
    p_contacts = object_fill(contacts, schema, "contacts", (role_field,) if role_field else ())
    p_contacts["field_labels"] = {n: p["label"] for p in schema["objects"]["contacts"]["properties"]
                                  for n in p_contacts["key_fields"] if p["name"] == n and p.get("label")}
    p_contacts.update({
        "duplicate_emails": duplicates(contacts, lambda r: (r["properties"].get("email") or "").strip().lower()),
        "without_company": sum(not any(l["id"] in companies for l in kc.get(c["id"], [])) for c in contacts),
        "duplicate_name_company": duplicates(contacts, lambda r: (
            (r["properties"].get("firstname") or "").strip().lower(), (r["properties"].get("lastname") or "").strip().lower(),
            tuple(sorted(l["id"] for l in kc.get(r["id"], []))))
            if filled(r["properties"].get("firstname")) and filled(r["properties"].get("lastname")) and kc.get(r["id"]) else None),
    })
    recs = raw["companies"]["records"]
    p_companies = object_fill(recs, schema, "companies")
    p_companies.update({
        "duplicate_domains": duplicates(recs, lambda r: norm_domain(r["properties"].get("domain", ""))),
        "duplicate_names": duplicates(recs, lambda r: norm_name(r["properties"].get("name", ""))),
        "additional_domain_matches": additional_domain_matches(recs),
        "by_country": dict(collections.Counter(c["properties"].get("country") or "(none)" for c in recs).most_common(12)),
        "excluded_by_type": raw["companies"].get("excluded_by_type", 0),
    })
    return {"today": today.isoformat(), "deals": p_deals, "contacts": p_contacts, "companies": p_companies}


def additional_domain_matches(recs: list) -> int:
    main = {norm_domain(r["properties"].get("domain", "")): r["id"] for r in recs if r["properties"].get("domain")}
    n = 0
    for r in recs:
        for extra in (r["properties"].get("hs_additional_domains") or "").split(";"):
            other = main.get(norm_domain(extra))
            if extra.strip() and other and other != r["id"]:
                n += 1
    return n


def pct(n: int, total: int) -> str:
    """The share as the report prints it, rounded half up, never to the even neighbour."""
    return f"{n} ({int(100 * n / total + 0.5) if total else 0}%)"


def render(p: dict) -> str:
    lines = [f"# Profile of the CRM in scope, {p['today']}", ""]
    for kind in ("deals", "contacts", "companies"):
        o = p[kind]
        lines += [f"## {kind.capitalize()}: {o['total']}", "",
                  f"Properties filled on at least one record: {o['properties_filled_on_any']}, never filled: {o['properties_never_filled']}", "",
                  "Key fields filled:", ""]
        lines += [f"- {n}: {pct(v, o['total'])}" for n, v in o["key_fields"].items()]
        for section in ("by_stage", "by_type", "by_owner", "by_year", "by_country"):
            if section in o:
                lines += ["", f"{section.replace('_', ' ').capitalize()}:", ""] + [f"- {k}: {v}" for k, v in o[section].items()]
        for name in ("without", "stale_open", "open_past_closedate", "closed_won_without_reason", "closed_lost_without_reason",
                     "without_company", "additional_domain_matches", "excluded_by_type"):
            if name in o:
                lines += ["", f"{name.replace('_', ' ').capitalize()}: {o[name]}"]
        for name in ("duplicate_emails", "duplicate_name_company", "duplicate_domains", "duplicate_names"):
            if name in o:
                lines += ["", f"{name.replace('_', ' ').capitalize()}: {len(o[name])} groups, {sum(len(g) for g in o[name])} records"]
        lines.append("")
    return "\n".join(lines)


def load_raw(raw_dir: str) -> dict:
    out = {}
    for name in ("pipelines", "deals", "contacts", "companies", "owners",
                 "assoc-deals-companies", "assoc-deals-contacts", "assoc-contacts-companies"):
        with open(os.path.join(raw_dir, f"{name}.json"), encoding="utf-8") as f:
            out[name] = json.load(f)
    return out


def main(scope: dict, day_dir: str):
    with open(os.path.join(day_dir, "schema", "schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    p = profile(load_raw(os.path.join(day_dir, "raw")), schema, scope)
    out = os.path.join(day_dir, "derived")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "profile.json"), "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "profile-summary.md"), "w", encoding="utf-8") as f:
        f.write(render(p))
    print(render(p))


if __name__ == "__main__":
    main(*cli(sys.argv))
