"""Phase 4: the starting numbers of the sales pipeline. Reads JSON, never the network."""
import math, collections, datetime, json, os, statistics, sys
from typing import Optional
from crmprofile import stage_labels, closed_kinds, deal_country, filled, is_stale
from scope import cli, window

DROPPED_OUTCOMES = {"CANCELED", "NO_SHOW"}
SMALL_SAMPLE = 10
BULK_BATCH = 5


def meeting_country(mid: str, meeting_deals: dict, meeting_companies: dict, deal_country_by_id: dict, companies: dict) -> Optional[str]:
    for d in meeting_deals.get(mid, []):
        if deal_country_by_id.get(d):
            return deal_country_by_id[d]
    for c in meeting_companies.get(mid, []):
        rec = companies.get(c)
        if rec and filled(rec["properties"].get("country")):
            return rec["properties"]["country"]
    return None


def start(m: dict) -> str:
    return (m["properties"].get("hs_meeting_start_time") or m["properties"].get("hs_timestamp") or "")[:7]


def monthly(meetings: list, months: list, today: Optional[datetime.date] = None) -> dict:
    out = {mo: 0 for mo in months}
    for m in meetings:
        if m["properties"].get("hs_meeting_outcome") in DROPPED_OUTCOMES:
            continue
        when = m["properties"].get("hs_meeting_start_time") or m["properties"].get("hs_timestamp") or ""
        if today and when[:10] > today.isoformat():
            continue
        mo = start(m)
        if mo in out:
            out[mo] += 1
    return out


def half_up(x) -> int:
    return int(math.floor(x + 0.5))


def mean_tenth(total: int, n: int) -> float:
    """total / n to one decimal, half up, on integers: 15 / 12 is 1.3, where round(1.25, 1) gives 1.2."""
    return (20 * total + n) // (2 * n) / 10


def quartiles(values: list) -> dict:
    if not values:
        return {"n": 0, "p25": None, "median": None, "p75": None}
    if len(values) < SMALL_SAMPLE:
        return {"n": len(values), "median": half_up(statistics.median(values))}
    v = sorted(values)
    q = statistics.quantiles(v, n=4, method="inclusive") if len(v) > 1 else [v[0]] * 3
    return {"n": len(v), "p25": half_up(q[0]), "median": half_up(statistics.median(v)), "p75": half_up(q[2])}


def win_rate_by_year(deals: list, outcome) -> dict:
    out = collections.defaultdict(lambda: {"won": 0, "lost": 0})
    for d in deals:
        o = outcome(d)
        if o in ("won", "lost") and d["properties"].get("closedate"):
            out[d["properties"]["closedate"][:4]][o] += 1
    return {y: dict(v, win_rate=round(v["won"] / (v["won"] + v["lost"]), 2)) for y, v in sorted(out.items())}


def cohorts(deals: list, outcome) -> dict:
    out = collections.defaultdict(lambda: {"created": 0, "won": 0, "lost": 0, "open": 0})
    for d in deals:
        y = (d["properties"].get("createdate") or "?")[:4]
        out[y]["created"] += 1
        out[y][outcome(d)] += 1
    return dict(sorted(out.items()))


def days(d: dict) -> Optional[int]:
    p = d["properties"]
    if not (p.get("createdate") and p.get("closedate")):
        return None
    return (datetime.date.fromisoformat(p["closedate"][:10]) - datetime.date.fromisoformat(p["createdate"][:10])).days


def pipeline_owners(owners: list, deals: list) -> set:
    """Every owner, active or archived, who owns at least one of the deals given."""
    owning = {d["properties"].get("hubspot_owner_id") for d in deals}
    return {str(o["id"]) for o in owners if str(o["id"]) in owning}


def bulk_closed(deals: list, size: int = BULK_BATCH) -> set:
    by_day = collections.defaultdict(list)
    for d in deals:
        if d["properties"].get("closedate"):
            by_day[d["properties"]["closedate"][:10]].append(d["id"])
    return {i for ids in by_day.values() if len(ids) >= size for i in ids}


def cycle_values(deals: list, exclude: set) -> list:
    return [x for d in deals if d["id"] not in exclude for x in [days(d)] if x is not None and x >= 0]


def keep_in_b(m: dict, meeting_companies: dict, own_company_ids: set, skip_activity: tuple = ()) -> bool:
    """Not called by baseline(), where series B reads the client companies instead."""
    activity = m["properties"].get("hs_activity_type") or ""
    if any(t in activity for t in skip_activity):
        return False
    return not any(c in own_company_ids for c in meeting_companies.get(m["id"], []))


def amount(d: dict) -> float:
    try:
        return float(d["properties"].get("amount") or 0)
    except ValueError:
        return 0.0


def currencies(deals: list) -> dict:
    """The currency code of each deal given, counted, (none) where the deal records none."""
    return dict(collections.Counter(d["properties"].get("deal_currency_code") or "(none)" for d in deals).most_common())


def summed(deals: list):
    """The sum of the amounts, rounded, or None when the deals do not share one currency: a sum across currencies is no amount."""
    return round(sum(amount(d) for d in deals)) if len(currencies(deals)) <= 1 else None


def invert(assoc: dict) -> dict:
    out = collections.defaultdict(list)
    for src, targets in assoc.items():
        for t in targets:
            out[t["id"]].append(src)
    return out


MEETING_FILES = ("meetings", "assoc-deals-meetings", "assoc-companies-meetings")


def baseline(raw: dict, scope: dict) -> dict:
    """The starting numbers. A snapshot whose key opened no meeting has no meeting file: meetings_read is then false and
    the meeting series are left empty, never counted as zero."""
    today, months_12 = scope["snapshot_date"], window(scope["snapshot_date"])
    meetings_read = all(raw.get(name) is not None for name in MEETING_FILES)
    territories = list(scope["territories"])
    stages = stage_labels(raw["pipelines"])
    companies = {c["id"]: c for c in raw["companies"]["records"]}
    deals = [d for d in raw["deals"] if stages.get(d["properties"].get("dealstage"), ("", ""))[0] == scope["sales_pipeline"]]
    country = {d["id"]: deal_country(d, raw["assoc-deals-companies"], companies) for d in raw["deals"]}

    kinds = closed_kinds(raw["pipelines"])

    def outcome(d):
        return kinds.get(d["properties"].get("dealstage"), "open")

    owners = raw["owners"]
    team = pipeline_owners(owners, deals)
    own_domains = {x.lower() for x in scope["own_domains"]}
    own_ids = {c["id"] for c in raw["companies"]["records"] if (c["properties"].get("domain") or "").lower() in own_domains}
    sales_ids = {d["id"] for d in deals}
    meetings = {}
    if meetings_read:
        meeting_deals = invert({k: v for k, v in raw["assoc-deals-meetings"].items() if k in sales_ids})
        meeting_companies = invert(raw["assoc-companies-meetings"])
        client_companies = {t["id"] for k, v in raw["assoc-deals-companies"].items() if k in sales_ids for t in v} - own_ids
        series_a = [m for m in raw["meetings"] if meeting_deals.get(m["id"])]
        # The calendar sync logs every event with a known contact, so meetings on a client company
        # include delivery sessions: this series is the upper bound, the deal series the lower one.
        series_b = [m for m in raw["meetings"] if meeting_deals.get(m["id"])
                    or any(c in client_companies for c in meeting_companies.get(m["id"], []))]
        months = months_12 + [today.isoformat()[:7]]

        def in_territory(ms, territory):
            return [m for m in ms if meeting_country(m["id"], meeting_deals, meeting_companies, country, companies) == territory]

        for name, ms in (("minimum_on_sales_deals", series_a), ("maximum_on_deals_or_client_companies", series_b)):
            for territory, sub in [("all", ms)] + [(t, in_territory(ms, t)) for t in territories]:
                per = monthly(sub, months, today)
                meetings[f"{name} / {territory}"] = {"per_month": per,
                                                     "average_12_months": mean_tenth(sum(per[m] for m in months_12), len(months_12))}
            unknown = [m for m in ms if not meeting_country(m["id"], meeting_deals, meeting_companies, country, companies)]
            meetings[f"{name} / no country"] = {"in_window": sum(monthly(unknown, months_12, today).values())}

    def scoped(territory):
        return deals if territory == "all" else [d for d in deals if country.get(d["id"]) == territory]

    out = {"crm": scope["crm"], "sales_pipeline": scope["sales_pipeline"], "territories": territories,
           "window": f"{months_12[0]} to {months_12[-1]}", "today": today.isoformat(),
           "year_to_date": f"{today.year} runs to {today.isoformat()}",
           "sales_pipeline_owners": len(team), "own_company_records": len(own_ids), "meetings_read": meetings_read,
           "meetings": meetings}
    bulk_all = bulk_closed([d for d in deals if outcome(d) in ("won", "lost")])
    for territory in ["all"] + territories:
        ds = scoped(territory)
        open_ = [d for d in ds if outcome(d) == "open"]
        with_amount = [d for d in open_ if amount(d) > 0]
        won, lost = [d for d in ds if outcome(d) == "won"], [d for d in ds if outcome(d) == "lost"]
        in_window = lambda d: (d["properties"].get("closedate") or "")[:7] in months_12
        bulk = {d["id"] for d in won + lost} & bulk_all
        neg = [d for d in won + lost if (days(d) or 0) < 0]
        out[territory] = {
            "deals": len(ds),
            "deals_without_country": sum(not country.get(d["id"]) for d in deals) if territory != "all" else 0,
            "closed": {"won": len(won), "lost": len(lost)},
            "open_pipeline": {"deals": len(open_),
                              "stale": sum(is_stale(d, set(kinds), today) for d in open_),
                              "past_closedate": sum(filled(d["properties"].get("closedate")) and d["properties"]["closedate"][:10] < today.isoformat()
                                                    for d in open_),
                              "by_stage": dict(collections.Counter(stages.get(d["properties"].get("dealstage"), ("", "?"))[1] for d in open_).most_common()),
                              "amount_sum": summed(with_amount), "deals_with_amount": len(with_amount), "currencies": currencies(with_amount)},
            "cycle_days": {"won_all_time": quartiles(cycle_values(won, bulk)),
                           "lost_all_time": quartiles(cycle_values(lost, bulk)),
                           "won_in_window": quartiles(cycle_values(list(filter(in_window, won)), bulk)),
                           "lost_in_window": quartiles(cycle_values(list(filter(in_window, lost)), bulk)),
                           "left_out_bulk_closed": len(bulk), "left_out_negative": len(neg),
                           "won_within_7_days_of_creation": sum(0 <= (days(d) if days(d) is not None else -1) <= 7 for d in won)},
            "win_rate_by_close_year": win_rate_by_year(ds, outcome),
            "cohorts_by_creation_year": cohorts(ds, outcome),
            "won_amount_sum": summed([d for d in won if amount(d) > 0]), "won_with_amount": sum(amount(d) > 0 for d in won),
            "won_currencies": currencies([d for d in won if amount(d) > 0]),
        }
    return out


def load(raw_dir: str) -> dict:
    """The raw files baseline reads. A meeting file the extraction could not write, its step in failed_steps, is left out."""
    out = {}
    for name in ("pipelines", "deals", "companies", "owners", "assoc-deals-companies") + MEETING_FILES:
        path = os.path.join(raw_dir, f"{name}.json")
        if name in MEETING_FILES and not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            out[name] = json.load(f)
    return out


def main(scope: dict, day_dir: str):
    b = baseline(load(os.path.join(day_dir, "raw")), scope)
    out = os.path.join(day_dir, "derived")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "baseline.json"), "w", encoding="utf-8") as f:
        json.dump(b, f, ensure_ascii=False, indent=1)
    print(json.dumps(b, indent=1))


if __name__ == "__main__":
    main(*cli(sys.argv))
