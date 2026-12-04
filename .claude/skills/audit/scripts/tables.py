"""Phase 7: the tables a cohort win-loss reads, from the closed deals of the sales pipeline. Reads JSON, never the network.
Descriptive only. The industry stays the CRM's raw value: grouping it into sectors is the verdict step's work.
Every table maps a value to {"won", "lost"}; a deal is counted once per value it carries. `companies` holds, per table and row,
the distinct main companies behind the row's deals, and each stage row its `closed_companies`, so a verdict names them."""
import collections, datetime, json, os, sys
from crmprofile import stage_labels, closed_kinds, country_key, in_scope_contacts, NO_COMPANY
from baseline import days, bulk_closed, quartiles
from people import seniority, function, deal_level
from winloss import size_band, last_stage_before_lost, company_counts
from scope import cli

SMALL_CORPUS = 10
NO_CONTACT = "(no contact)"
ENTERED = "hs_v2_date_entered_"


def tally(pairs: list) -> dict:
    out = collections.defaultdict(lambda: {"won": 0, "lost": 0})
    for keys, outcome in pairs:
        for k in set(keys if isinstance(keys, (list, set, tuple)) else [keys]):
            out[k or "(none)"][outcome] += 1
    return dict(sorted(out.items(), key=lambda kv: -(kv[1]["won"] + kv[1]["lost"])))


def company_rows(pairs: list) -> dict:
    """(keys, main company id or None) per deal, keys one value or several: the distinct companies per row, keyed as tally keys them."""
    return company_counts([(k, cid) for keys, cid in pairs for k in set(keys if isinstance(keys, (list, set, tuple)) else [keys])])


def moment(value):
    """A property timestamp as a datetime, None when absent or unreadable."""
    try:
        return datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00")) if value else None
    except ValueError:
        return None


def stage_table(deals: list, pipeline: dict, outcomes: dict, main=lambda d: None) -> list:
    """One row per stage in display order. entered: deals carrying its hs_v2_date_entered_ property.
    now: deals whose current stage it is. median_days: days from entering it to entering any later-dated stage,
    deals still in it left out, None without history. measured_win_rate: won over won plus lost among the closed deals that entered it."""
    rows = []
    stamps = {d["id"]: {k[len(ENTERED):]: moment(v) for k, v in d["properties"].items()
                        if k.startswith(ENTERED) and moment(v) and k != ENTERED + "current_stage"} for d in deals}
    for st in sorted(pipeline.get("stages", []), key=lambda s: s.get("displayOrder", 0)):
        sid = st["id"]
        with_it = [d for d in deals if sid in stamps[d["id"]]]
        spent = []
        for d in with_it:
            later = [t for k, t in stamps[d["id"]].items() if k != sid and t > stamps[d["id"]][sid]]
            if later:
                spent.append((min(later) - stamps[d["id"]][sid]).total_seconds() / 86400)
        won = sum(outcomes.get(d["id"]) == "won" for d in with_it)
        lost = sum(outcomes.get(d["id"]) == "lost" for d in with_it)
        try:
            prob = float((st.get("metadata") or {}).get("probability"))
        except (TypeError, ValueError):
            prob = None
        rows.append({"id": sid, "label": st["label"], "probability": prob, "entered": len(with_it),
                     "now": sum(d["properties"].get("dealstage") == sid for d in deals),
                     "median_days": quartiles(spent)["median"], "won": won, "lost": lost,
                     "measured_win_rate": round(won / (won + lost), 2) if won + lost else None,
                     "closed_companies": len({main(d) for d in with_it if outcomes.get(d["id"]) and main(d)})})
    return rows


def build(raw: dict, scope: dict) -> dict:
    raw = in_scope_contacts(raw, scope)
    stages = stage_labels(raw["pipelines"])
    labels = {sid: st for sid, (_, st) in stages.items()}
    kinds = closed_kinds(raw["pipelines"])
    lost = {sid for sid, k in kinds.items() if k == "lost"}
    pipeline = next((p for p in raw["pipelines"] if p["label"] == scope["sales_pipeline"]), {"stages": []})
    companies = {c["id"]: c for c in raw["companies"]["records"]}
    contacts = {c["id"]: c for c in raw.get("contacts", [])}
    dc, dct = raw["assoc-deals-companies"], raw.get("assoc-deals-contacts", {})
    in_pipeline, closed = [], []
    for d in raw["deals"]:
        pl, st = stages.get(d["properties"].get("dealstage"), ("", ""))
        if pl != scope["sales_pipeline"]:
            continue
        in_pipeline.append(d)
        if d["properties"].get("dealstage") in kinds:
            closed.append((d, kinds[d["properties"]["dealstage"]]))

    def primary(d):
        links = dc.get(d["id"], [])
        first = [l for l in links if "Primary" in l["labels"]] or links
        return companies.get(first[0]["id"]) if first else None

    def of_company(d, field, band=lambda v: v):
        c = primary(d)
        return band(c["properties"].get(field)) if c else NO_COMPANY

    offers = {}
    for p in raw.get("deal_properties", []):
        if p["name"] == "dealtype":
            offers = {o["value"]: o["label"] for o in p.get("options", [])}
    offer = lambda d: offers.get(d["properties"].get("dealtype"), d["properties"].get("dealtype") or "(none)")
    band = lambda d: of_company(d, "numberofemployees", size_band)

    def titles(d):
        return [contacts[l["id"]]["properties"] for l in dct.get(d["id"], []) if l["id"] in contacts]

    levels = lambda d: deal_level([seniority(p.get("jobtitle"), p.get("hs_seniority")) for p in titles(d)]) if dct.get(d["id"]) else NO_CONTACT
    functions = lambda d: sorted({function(p.get("jobtitle")) for p in titles(d)}) or [NO_CONTACT]
    n_contacts = lambda d: len(dct.get(d["id"], []))
    per_deal = lambda d: NO_CONTACT if not n_contacts(d) else "3+" if n_contacts(d) >= 3 else str(n_contacts(d))

    by_company = collections.defaultdict(list)
    for d, o in closed:
        c = primary(d)
        if c:
            by_company[c["id"]].append((d["properties"].get("createdate") or "", d["id"], d, o))
    repeat = {k: sorted(v, key=lambda x: x[:2]) for k, v in by_company.items() if len(v) > 1}

    bulk = bulk_closed([d for d, _ in closed])
    cycle = {}
    for b in sorted({band(d) for d, _ in closed}):
        cell = {}
        for o in ("won", "lost"):
            v = [x for d, oo in closed if oo == o and band(d) == b and d["id"] not in bulk
                 for x in [days(d)] if x is not None and x >= 0]
            cell[o], cell[f"n_{o}"] = quartiles(v)["median"], len(v)
        cycle[b] = cell

    cid = lambda d: primary(d)["id"] if primary(d) else None
    keys = {"by_industry": lambda d: of_company(d, "industry"), "by_size_band": band,
            "by_country": lambda d: country_key(d, dc, companies), "by_offer": offer,
            "size_by_offer": lambda d: f"{band(d)} {offer(d)}", "by_level": levels, "by_function": functions, "contacts_per_deal": per_deal}
    out = {name: tally([(key(d), o) for d, o in closed]) for name, key in keys.items()}
    count = {name: company_rows([(key(d), cid(d)) for d, _ in closed]) for name, key in keys.items()}
    out["repeat_companies"] = tally([(band(v[0][2]), x[3]) for v in repeat.values() for x in v])
    count["repeat_companies"] = company_rows([(band(v[0][2]), cid(x[2])) for v in repeat.values() for x in v])
    out["first_offer_of_repeat"] = tally([(offer(v[0][2]), v[0][3]) for v in repeat.values()])
    count["first_offer_of_repeat"] = company_rows([(offer(v[0][2]), cid(v[0][2])) for v in repeat.values()])
    lost_bands = sorted({band(d) for d, o in closed if o == "lost"})
    out["cycle_by_band"] = cycle
    out["last_stage_by_band"] = {b: dict(collections.Counter(last_stage_before_lost(d, labels, lost) for d, o in closed
                                                             if o == "lost" and band(d) == b).most_common()) for b in lost_bands}
    count["last_stage_by_band"] = {b: company_rows([(last_stage_before_lost(d, labels, lost), cid(d)) for d, o in closed if o == "lost" and band(d) == b])
                                   for b in lost_bands}
    out["stages"] = stage_table(in_pipeline, pipeline, {d["id"]: o for d, o in closed}, cid)
    out["small_corpus"] = len(closed) < SMALL_CORPUS
    out["companies"] = count
    return out


def main(scope: dict, day_dir: str):
    raw_dir = os.path.join(day_dir, "raw")
    raw = {}
    for name in ("pipelines", "deals", "companies", "contacts", "assoc-deals-companies", "assoc-deals-contacts"):
        with open(os.path.join(raw_dir, f"{name}.json"), encoding="utf-8") as f:
            raw[name] = json.load(f)
    with open(os.path.join(day_dir, "schema", "schema.json"), encoding="utf-8") as f:
        raw["deal_properties"] = json.load(f)["objects"]["deals"]["properties"]
    t = build(raw, scope)
    os.makedirs(os.path.join(day_dir, "derived"), exist_ok=True)
    with open(os.path.join(day_dir, "derived", "tables.json"), "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
    print(json.dumps(t, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(*cli(sys.argv))
