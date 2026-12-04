"""Phase 5: a first win-loss read of the closed deals of the sales pipeline, from the CRM alone. Reads JSON, never the network.
Descriptive only: it gives no verdict on the brain's claims, which waits for the calls."""
import collections, json, os, statistics, sys
from crmprofile import stage_labels, closed_kinds, country_key, filled, in_scope_contacts, reason_fields, NO_COMPANY
from baseline import days, amount, bulk_closed, currencies
from scope import cli


# The engagements a key may not open: their association files are then absent from raw/, named in not_read, never counted as zero.
ENGAGEMENTS = ("meetings", "emails", "notes")


def rate_table(pairs: list) -> dict:
    out = collections.defaultdict(lambda: {"won": 0, "lost": 0})
    for key, outcome in pairs:
        out[key or "(none)"][outcome] += 1
    rows = {k: dict(v, win_rate=round(v["won"] / (v["won"] + v["lost"]), 2)) for k, v in out.items()}
    return dict(sorted(rows.items(), key=lambda kv: -(kv[1]["won"] + kv[1]["lost"])))


def company_counts(pairs: list) -> dict:
    """(row key, main company id or None) per deal: the distinct main companies behind each row, keyed as rate_table keys them."""
    out = collections.defaultdict(set)
    for key, cid in pairs:
        out[key or "(none)"].update([cid] if cid else [])
    return {k: len(v) for k, v in out.items()}


def size_band(value) -> str:
    try:
        n = int(float(value))
    except (TypeError, ValueError):
        return "(none)"
    return "1-10" if n <= 10 else "11-200" if n <= 200 else "201-1000" if n <= 1000 else "1000+"


def last_stage_before_lost(deal: dict, labels: dict, lost_ids=()) -> str:
    """The last stage the deal entered before the loss: the lost stages (lost_ids, from closed_kinds) are not one. A won stage is, which is how a deal recorded as won and then moved to lost reads."""
    entered = [(v, k[len("hs_v2_date_entered_"):]) for k, v in deal["properties"].items()
               if k.startswith("hs_v2_date_entered_") and v and not k.endswith("_current_stage")
               and k[len("hs_v2_date_entered_"):] not in lost_ids]
    if not entered:
        return "(none recorded)"
    return labels.get(max(entered)[1], max(entered)[1])


def per_deal(assoc: dict, ids: list) -> dict:
    return {i: len(assoc.get(i, [])) for i in ids}


def median(values: list):
    return round(statistics.median(values), 1) if values else None


def winloss(raw: dict, scope: dict) -> dict:
    raw = in_scope_contacts(raw, scope)
    stages = stage_labels(raw["pipelines"])
    labels = {sid: st for sid, (_, st) in stages.items()}
    kinds = closed_kinds(raw["pipelines"])
    lost = {sid for sid, k in kinds.items() if k == "lost"}
    companies = {c["id"]: c for c in raw["companies"]["records"]}
    dc = raw["assoc-deals-companies"]
    closed = []
    for d in raw["deals"]:
        pl, st = stages.get(d["properties"].get("dealstage"), ("", ""))
        kind = kinds.get(d["properties"].get("dealstage"))
        if pl == scope["sales_pipeline"] and kind:
            closed.append((d, kind))

    def primary(d):
        links = dc.get(d["id"], [])
        first = [l for l in links if "Primary" in l["labels"]] or links
        return companies.get(first[0]["id"]) if first else None

    def comp(d, field, band=lambda v: v):
        c = primary(d)
        return band(c["properties"].get(field)) if c else NO_COMPANY

    type_labels = {}
    for p in raw["deal_properties"]:
        if p["name"] in ("dealtype", "hs_analytics_source"):
            type_labels[p["name"]] = {o["value"]: o["label"] for o in p.get("options", [])}
    lab = lambda field, v: type_labels.get(field, {}).get(v, v)
    ids = [d["id"] for d, _ in closed]
    read = [kind for kind in ENGAGEMENTS if raw.get(f"assoc-deals-{kind}") is not None]
    links = {kind: per_deal(raw[f"assoc-deals-{kind}"], ids) for kind in ("contacts",) + tuple(read)}
    unread = {"won": None, "lost": None}
    bulk = bulk_closed([d for d, _ in closed])
    rows = {"by_type": lambda d: lab("dealtype", d["properties"].get("dealtype")),
            "by_source": lambda d: lab("hs_analytics_source", d["properties"].get("hs_analytics_source")),
            "by_country": lambda d: country_key(d, dc, companies),
            "by_company_size": lambda d: comp(d, "numberofemployees", size_band),
            "by_industry": lambda d: comp(d, "industry"),
            "by_close_year": lambda d: (d["properties"].get("closedate") or "?")[:4]}
    main_id = lambda d: primary(d)["id"] if primary(d) else None
    lost_fields = [f for f in reason_fields({p["name"]: p for p in raw.get("deal_properties", [])}) if "lost" in f]

    def lost_reason(d):
        return next((" ".join(str(d["properties"][f]).split()) for f in lost_fields if filled(d["properties"].get(f))), "(none)")

    offer = lambda d: lab("dealtype", d["properties"].get("dealtype"))
    dates = [d["properties"]["closedate"][:10] for d, _ in closed if d["properties"].get("closedate")]
    won_paid = {t: [d for d, o in closed if o == "won" and amount(d) > 0 and offer(d) == t] for t in {offer(d) for d, _ in closed}}
    out = {
        "closed": {"won": sum(o == "won" for _, o in closed), "lost": sum(o == "lost" for _, o in closed)},
        **{name: rate_table([(key(d), o) for d, o in closed]) for name, key in rows.items()},
        "companies": {name: company_counts([(key(d), main_id(d)) for d, _ in closed]) for name, key in rows.items()},
        "lost_reasons": dict(collections.Counter(lost_reason(d) for d, o in closed if o == "lost").most_common()),
        "lost_after_stage": dict(collections.Counter(last_stage_before_lost(d, labels, lost) for d, o in closed if o == "lost").most_common()),
        "won_amount_median_by_type": {t: median([amount(d) for d in ds]) if len(currencies(ds)) <= 1 else None for t, ds in won_paid.items()},
        "won_amount_currencies_by_type": {t: currencies(ds) for t, ds in won_paid.items() if ds},
        "median_per_deal": {kind: ({o: median([links[kind][d["id"]] for d, oo in closed if oo == o]) for o in ("won", "lost")}
                                   if kind in links else dict(unread)) for kind in ("contacts",) + ENGAGEMENTS},
        "deals_with_no_activity": ({o: sum(1 for d, oo in closed if oo == o and not any(links[k][d["id"]] for k in read))
                                    for o in ("won", "lost")} if read else dict(unread)),
        "not_read": sorted(set(ENGAGEMENTS) - set(read)),
        "cycle_days_median": {o: median([x for d, oo in closed if oo == o and d["id"] not in bulk for x in [days(d)] if x is not None and x >= 0])
                              for o in ("won", "lost")},
        "repeat_companies": sum(1 for n in collections.Counter(primary(d)["id"] for d, _ in closed if primary(d)).values() if n > 1),
        "close_dates": {"first": min(dates, default=None), "last": max(dates, default=None)},
        "won_stage_labels": sorted({labels[sid] for sid, k in kinds.items() if k == "won"}),
    }
    return out


def main(scope: dict, day_dir: str):
    raw_dir = os.path.join(day_dir, "raw")
    raw = {}
    optional = tuple(f"assoc-deals-{kind}" for kind in ENGAGEMENTS)
    for name in ("pipelines", "deals", "companies", "contacts", "assoc-deals-companies", "assoc-deals-contacts") + optional:
        path = os.path.join(raw_dir, f"{name}.json")
        if name in optional and not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            raw[name] = json.load(f)
    with open(os.path.join(day_dir, "schema", "schema.json"), encoding="utf-8") as f:
        raw["deal_properties"] = json.load(f)["objects"]["deals"]["properties"]
    w = winloss(raw, scope)
    os.makedirs(os.path.join(day_dir, "derived"), exist_ok=True)
    with open(os.path.join(day_dir, "derived", "winloss.json"), "w", encoding="utf-8") as f:
        json.dump(w, f, ensure_ascii=False, indent=1)
    print(json.dumps(w, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(*cli(sys.argv))
