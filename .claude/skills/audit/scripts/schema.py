"""Phase 1: the shape of the HubSpot account, no record content."""
import json, os, re, sys
from hs import HubSpotError, connect
from scope import cli, load_connection
from crmprofile import reason_fields

OBJECTS = ["contacts", "companies", "deals", "line_items", "quotes", "products",
           "leads", "meetings", "calls", "emails", "notes", "tasks"]
PIPELINE_OBJECTS = ["deals", "leads", "tickets"]
ASSOCIATION_PAIRS = [("deals", "contacts"), ("deals", "companies"), ("contacts", "companies")]
# Enumerations whose name or label reads like a segment: the candidates for the scope's contact filter.
SEGMENT_WORDS = re.compile(r"type|profil|categor|persona|cible|segment|b2b|b2c", re.I)
ALWAYS = {"lifecyclestage", "hs_persona", "hs_pipeline", "pipeline"}
PEOPLE_FIELDS = {"contacts": ["hs_buying_role"]}
STAGE_ENTRY = "hs_v2_date_entered_"


def read_objects(client, names: list) -> dict:
    out = {}
    for name in names:
        try:
            props = client.get(f"/crm/v3/properties/{name}").get("results", [])
            out[name] = {"readable": True, "status": 200,
                         "count": client.search_total(name), "properties": props}
        except HubSpotError as e:
            out[name] = {"readable": False, "status": e.status, "count": None, "properties": []}
    return out


def discriminator_candidates(properties: list) -> list:
    return [p for p in properties
            if p.get("type") == "enumeration"
            and (p.get("name") in ALWAYS or SEGMENT_WORDS.search(p.get("name", "") + " " + p.get("label", "")))]


def option_counts(client, object_type: str, prop: dict) -> dict:
    counts = {}
    filters = [(opt["value"], [{"propertyName": prop["name"], "operator": "EQ", "value": opt["value"]}])
               for opt in prop.get("options", [])[:40] if str(opt.get("value", "")).strip()]
    filters.append(("(empty)", [{"propertyName": prop["name"], "operator": "NOT_HAS_PROPERTY"}]))
    for key, flt in filters:
        try:
            counts[key] = client.search_total(object_type, flt)
        except HubSpotError as e:
            counts[key] = f"error {e.status}"
    return counts


def read_lists(client) -> list:
    out, offset = [], 0
    while True:
        page = client.post("/crm/v3/lists/search", {"count": 500, "offset": offset})
        out.extend(page.get("lists", []))
        if not page.get("hasMore"):
            return out
        offset = page.get("offset")


def pipeline_counts(client, pipelines: dict) -> dict:
    out = {}
    for pl in (pipelines.get("deals") or {}).get("results", []):
        try:
            total = client.search_total("deals", [{"propertyName": "pipeline", "operator": "EQ", "value": pl["id"]}])
            stages = {s["label"]: client.search_total("deals", [{"propertyName": "dealstage", "operator": "EQ", "value": s["id"]}])
                      for s in pl.get("stages", [])}
            out[pl["label"]] = {"total": total, "stages": stages}
        except HubSpotError as e:
            out[pl["label"]] = {"error": e.status}
    return out


def safe(fn, *args):
    try:
        return {"readable": True, "status": 200, "results": fn(*args)}
    except HubSpotError as e:
        return {"readable": False, "status": e.status, "results": []}


def counts_line(name: str, counts: dict) -> str:
    ranked = sorted(counts.items(), key=lambda kv: -kv[1] if isinstance(kv[1], int) else 1)
    top = ", ".join(f"{k} {v}" for k, v in ranked[:12])
    return f"- {name}: {top}"


def field_map(objects: dict) -> list:
    """The fields the later stops read, present or absent, and the stage history: what stop 1 presents before any record."""
    lines = ["", "## Fields the later stops read", ""]
    for obj in ("deals", "contacts"):
        o = objects.get(obj)
        if o is None:
            continue
        if not o.get("readable"):
            lines.append(f"- {obj}: not readable ({o.get('status')})")
            continue
        names = {p.get("name") for p in o.get("properties", [])}
        wanted = (["amount", "closedate"] + reason_fields(names) + ["hs_analytics_source"]) if obj == "deals" else ["jobtitle"]
        lines += [f"- {obj}.{n}: {'present' if n in names else 'absent'}" for n in wanted]
        if obj == "deals":
            n = sum(1 for x in names if x and x.startswith(STAGE_ENTRY) and x != STAGE_ENTRY + "current_stage")
            lines.append(f"- the stage history, {STAGE_ENTRY}*: " + (f"{n} stage field" + ("" if n == 1 else "s") if n else "absent"))
    custom = [p for p in (objects.get("contacts") or {}).get("properties", [])
              if p.get("type") == "enumeration" and not p.get("hubspotDefined")]
    lines += ["", "## Custom contact enumerations, the candidates for role_field", ""]
    lines += [f"- contacts.{p['name']} ({p.get('label') or p['name']}): " + ", ".join(str(o.get("value")) for o in p.get("options", [])[:12])
              for p in custom] or ["- none"]
    return lines


def render_summary(schema: dict, day: str = "") -> str:
    lines = [f"# HubSpot schema, {day}" if day else "# HubSpot schema", "", "## Objects", ""]
    for name, o in schema.get("objects", {}).items():
        if o["readable"]:
            custom = sum(1 for p in o["properties"] if not p.get("hubspotDefined"))
            lines.append(f"- {name}: {o['count']} records, {len(o['properties'])} properties, {custom} custom")
        else:
            lines.append(f"- {name}: not readable ({o['status']})")
    co = schema.get("custom_objects", {"readable": False, "status": "not read", "results": []})
    lines += ["", f"Custom objects: {len(co['results'])} found" if co["readable"]
              else f"Custom objects: not readable ({co['status']})"]
    lines += field_map(schema.get("objects", {}))
    lines += ["", "## Pipelines", ""]
    for obj, p in schema.get("pipelines", {}).items():
        if not p["readable"]:
            lines.append(f"- {obj}: not readable ({p['status']})")
            continue
        counted = schema.get("pipeline_counts", {})
        for pl in p["results"]:
            ordered = sorted(pl.get("stages", []), key=lambda s: s.get("displayOrder", 0))
            c = counted.get(pl["label"]) if obj == "deals" else None
            if c and "error" in c:
                lines.append(f"- {obj} / {pl['label']}: counts failed ({c['error']})")
            elif c:
                stages = ", ".join(f"{s['label']} (`{s['id']}`) {c['stages'].get(s['label'], 0)}" for s in ordered)
                lines.append(f"- {obj} / {pl['label']}, {c['total']} deals: {stages}")
            else:
                lines.append(f"- {obj} / {pl['label']}: " + ", ".join(f"{s['label']} (`{s['id']}`)" for s in ordered))
    lines += ["", f"## Owners: {schema.get('owners', {}).get('count', 0)}", "", "## Association labels", ""]
    for pair, a in schema.get("association_labels", {}).items():
        labels = ", ".join(str(r.get("label") or "unlabelled") for r in a["results"]) if a["readable"] else f"not readable ({a['status']})"
        lines.append(f"- {pair}: {labels}")
    lines += ["", "## Fields that may separate the segments", ""]
    for obj, props in schema.get("discriminators", {}).items():
        for name, counts in props.items():
            lines.append(counts_line(f"{obj}.{name}", counts))
    if "people_fields" in schema:
        lines += ["", "## Fields for the people on deals", ""]
        for obj, props in schema["people_fields"].items():
            for name, counts in props.items():
                lines.append(counts_line(f"{obj}.{name}", counts))
    if "lists" in schema:
        ls = schema["lists"]
        lines += ["", f"## Lists: {len(ls['results'])}" if ls["readable"] else f"## Lists: not readable ({ls['status']})", ""]
        for l in ls["results"]:
            size = (l.get("additionalProperties") or {}).get("hs_list_size", "?")
            lines.append(f"- {l.get('name')}: {size}")
    return "\n".join(lines) + "\n"


def main(scope: dict, day_dir: str, client=None):
    schema, client = {}, client or connect(scope)
    try:
        read_all(client, schema)
    finally:
        write(os.path.join(day_dir, "schema"), schema, scope["snapshot_date"].isoformat())


def read_all(client, schema: dict):
    schema["objects"] = read_objects(client, OBJECTS)
    schema["custom_objects"] = safe(lambda: client.get("/crm/v3/schemas").get("results", []))
    schema["pipelines"] = {o: safe(lambda o=o: client.get(f"/crm/v3/pipelines/{o}").get("results", []))
                           for o in PIPELINE_OBJECTS}
    owners = safe(lambda: client.paged("/crm/v3/owners", {"limit": 100}))
    schema["owners"] = {"readable": owners["readable"], "status": owners["status"],
                        "count": len(owners["results"]), "results": owners["results"]}
    schema["association_labels"] = {f"{a}-{b}": safe(lambda a=a, b=b: client.get(f"/crm/v4/associations/{a}/{b}/labels").get("results", []))
                                    for a, b in ASSOCIATION_PAIRS}
    schema["discriminators"], schema["people_fields"] = {}, {}
    for obj in ("contacts", "deals", "companies"):
        o = schema["objects"].get(obj, {})
        if not o.get("readable"):
            continue
        schema["discriminators"][obj] = {p["name"]: option_counts(client, obj, p)
                                         for p in discriminator_candidates(o["properties"])}
        wanted = PEOPLE_FIELDS.get(obj, [])
        schema["people_fields"][obj] = {p["name"]: option_counts(client, obj, p)
                                        for p in o["properties"] if p.get("name") in wanted}
    schema["lists"] = safe(lambda: read_lists(client))
    schema["pipeline_counts"] = pipeline_counts(client, schema["pipelines"])


def write(out_dir: str, schema: dict, day: str = ""):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "schema.json"), "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write(render_summary(schema, day))
    print(render_summary(schema, day))


def add_pipeline_counts(scope: dict, day_dir: str):
    out_dir = os.path.join(day_dir, "schema")
    with open(os.path.join(out_dir, "schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    schema["pipeline_counts"] = pipeline_counts(connect(scope), schema["pipelines"])
    write(out_dir, schema, scope["snapshot_date"].isoformat())


if __name__ == "__main__":
    s, day_dir = cli(sys.argv, load_connection)
    if "--pipeline-counts" in sys.argv:
        add_pipeline_counts(s, day_dir)
    else:
        main(s, day_dir)
