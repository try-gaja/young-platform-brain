"""Phase 2: the records of the CRM that the scope keeps, as JSON; out-of-scope records left out."""
import datetime, json, os, sys
from hs import HubSpotError, connect
from scope import cli, out_of_scope_contact

READ_BATCH = 100
ASSOC_BATCH = 1000
PROPERTY_GROUP = 300


def chunks(items: list, size: int) -> list:
    return [items[i:i + size] for i in range(0, len(items), size)]


def count(problems: dict, key: str):
    problems[key] = problems.get(key, 0) + 1


def strip(record: dict) -> dict:
    props = {k: v for k, v in (record.get("properties") or {}).items() if v not in (None, "")}
    return {"id": str(record["id"]), "createdAt": record.get("createdAt"),
            "updatedAt": record.get("updatedAt"), "properties": props}


def batch_read(client, object_type: str, ids: list, properties: list, problems: dict) -> list:
    merged = {}
    for part in chunks(ids, READ_BATCH):
        for group in chunks(properties, PROPERTY_GROUP) or [[]]:
            page = client.post(f"/crm/v3/objects/{object_type}/batch/read",
                               {"properties": group, "inputs": [{"id": i} for i in part]})
            for e in page.get("errors", []):
                count(problems, f"{object_type} batch read: {e.get('category') or e.get('message', '')[:60]}")
            for r in page.get("results", []):
                rec = strip(r)
                if rec["id"] in merged:
                    merged[rec["id"]]["properties"].update(rec["properties"])
                else:
                    merged[rec["id"]] = rec
    return list(merged.values())


def associations(client, from_type: str, to_type: str, ids: list, problems: dict) -> dict:
    out = {str(i): [] for i in ids}
    pending = [{"id": str(i)} for i in ids]
    while pending:
        part, pending = pending[:ASSOC_BATCH], pending[ASSOC_BATCH:]
        page = client.post(f"/crm/v4/associations/{from_type}/{to_type}/batch/read", {"inputs": part})
        for e in page.get("errors", []):
            count(problems, f"{from_type}-{to_type} associations: {e.get('category') or e.get('message', '')[:60]}")
        for r in page.get("results", []):
            fid = str(r["from"]["id"])
            out.setdefault(fid, []).extend(
                {"id": str(t["toObjectId"]),
                 "labels": sorted({a["label"] for a in t.get("associationTypes", []) if a.get("label")})}
                for t in r.get("to", []))
            after = ((r.get("paging") or {}).get("next") or {}).get("after")
            if after:
                pending.append({"id": fid, "after": after})
    return out


def all_owners(client) -> list:
    active = [dict(o, archived=False) for o in client.paged("/crm/v3/owners", {"limit": 100})]
    gone = [dict(o, archived=True) for o in client.paged("/crm/v3/owners", {"limit": 100, "archived": "true"})]
    return active + gone


DEAL_ENGAGEMENTS = ["meetings", "notes", "calls", "emails", "tasks"]
SKIPPED_PROPERTIES = {"hs_email_html"}


def cached(raw_dir: str, name: str, fn):
    path = os.path.join(raw_dir, f"{name}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    value = fn()
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False)
    os.replace(path + ".tmp", path)
    return value


def linked(assoc: dict) -> list:
    return sorted({t["id"] for targets in assoc.values() for t in targets}, key=int)


def drop_excluded_companies(companies: list, types: list) -> tuple:
    excluded = set(types)
    kept = [c for c in companies if c["properties"].get("type") not in excluded]
    return kept, len(companies) - len(kept)


def out_of_scope_on_deals(contacts: list, deal_contact_ids: set, scope: dict) -> int:
    """Contacts on the deals carrying an out-of-scope value and none of the contact filter's, read on the filter's property."""
    return sum(1 for c in contacts if c["id"] in deal_contact_ids and out_of_scope_contact(c, scope))


def names(schema: dict, object_type: str) -> list:
    return [p["name"] for p in schema["objects"][object_type]["properties"] if p["name"] not in SKIPPED_PROPERTIES]


def write_json(path: str, value):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=1)
    os.replace(path + ".tmp", path)


def run(client, schema: dict, raw_dir: str, scope: dict) -> dict:
    os.makedirs(raw_dir, exist_ok=True)
    state_path = os.path.join(raw_dir, "run-state.json")
    state = {"started": datetime.datetime.now().isoformat(timespec="seconds"), "problems": {}, "failed_steps": {}}
    if os.path.exists(state_path):
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
        state["failed_steps"] = {}
    problems = state["problems"]

    def step(name: str, fn):
        value = cached(raw_dir, name, fn)
        write_json(state_path, state)
        return value

    labels = {p["label"]: p["id"] for p in schema["pipelines"]["deals"]["results"]}
    missing = [l for l in scope["pipelines"] if l not in labels]
    if missing:
        raise ValueError(f"pipelines of the scope not found: {missing}")
    pipeline_ids = {l: labels[l] for l in scope["pipelines"]}
    deal_ids = step("deal-ids", lambda: sorted(
        {i for pid in pipeline_ids.values() for i in client.search_ids("deals", [{"propertyName": "pipeline", "operator": "EQ", "value": pid}])}, key=int))
    deals = step("deals", lambda: batch_read(client, "deals", deal_ids, names(schema, "deals"), problems))
    deal_contacts = step("assoc-deals-contacts", lambda: associations(client, "deals", "contacts", deal_ids, problems))
    deal_companies = step("assoc-deals-companies", lambda: associations(client, "deals", "companies", deal_ids, problems))
    scope_ids = step("scope-contact-ids", lambda: client.search_ids("contacts", list(scope["contact_filter"])))
    on_deals = set(linked(deal_contacts))
    contact_ids = sorted(set(scope_ids) | on_deals, key=int)
    contacts = step("contacts", lambda: batch_read(client, "contacts", contact_ids, names(schema, "contacts"), problems))
    contact_companies = step("assoc-contacts-companies", lambda: associations(client, "contacts", "companies", contact_ids, problems))
    company_ids = sorted(set(linked(deal_companies)) | set(linked(contact_companies)), key=int)

    def read_companies():
        kept, dropped = drop_excluded_companies(batch_read(client, "companies", company_ids, names(schema, "companies"), problems),
                                                scope["exclude_company_types"])
        return {"records": kept, "excluded_by_type": dropped}
    companies = step("companies", read_companies)
    kept_ids = [c["id"] for c in companies["records"]]

    counts = {"deals": len(deals), "contacts": len(contacts), "companies": len(kept_ids)}
    meeting_sources = {}
    for kind in DEAL_ENGAGEMENTS:
        try:
            ids = set(linked(step(f"assoc-deals-{kind}", lambda kind=kind: associations(client, "deals", kind, deal_ids, problems))))
            if kind == "meetings":
                from_deals = set(ids)
                from_contacts = set(linked(step("assoc-contacts-meetings", lambda: associations(client, "contacts", "meetings", sorted(scope_ids, key=int), problems))))
                from_companies = set(linked(step("assoc-companies-meetings", lambda: associations(client, "companies", "meetings", kept_ids, problems))))
                candidates = sorted((from_contacts | from_companies) - from_deals, key=int)
                on_meeting_deals = step("assoc-meetings-deals", lambda: associations(client, "meetings", "deals", candidates, problems))
                scope_deals = set(deal_ids)
                elsewhere = {m for m, ds in on_meeting_deals.items() if any(d["id"] not in scope_deals for d in ds)}
                ids = from_deals | (from_contacts | from_companies) - elsewhere
                meeting_sources = {"from_deals": len(from_deals), "from_companies": len(from_companies - from_deals),
                                   "from_contacts_only": len(from_contacts - from_companies - from_deals),
                                   "dropped_on_out_of_scope_deals": len(elsewhere - from_deals)}
            got = step(kind, lambda kind=kind, ids=ids: batch_read(client, kind, sorted(ids, key=int), names(schema, kind), problems))
            counts[kind] = len(got)
        except HubSpotError as e:
            state["failed_steps"][kind] = e.status
            write_json(state_path, state)
    counts["owners"] = len(step("owners", lambda: all_owners(client)))
    step("pipelines", lambda: schema["pipelines"]["deals"]["results"])
    manifest = {"started": state["started"], "finished": datetime.datetime.now().isoformat(timespec="seconds"),
                "pipeline_ids": pipeline_ids, "counts": counts, "meetings": meeting_sources,
                "excluded_by_type": companies["excluded_by_type"],
                "out_of_scope_contacts_on_deals": out_of_scope_on_deals(contacts, on_deals, scope),
                "problems": problems, "failed_steps": state["failed_steps"]}
    write_json(os.path.join(raw_dir, "manifest.json"), manifest)
    return manifest


def main(scope: dict, day_dir: str):
    with open(os.path.join(day_dir, "schema", "schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    print(json.dumps(run(connect(scope), schema, os.path.join(day_dir, "raw"), scope), indent=1))


if __name__ == "__main__":
    main(*cli(sys.argv))
