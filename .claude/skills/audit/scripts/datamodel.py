"""The data model of the CRM as the team runs it, for the data-model variant: the objects the key opens, the fields of the
company, contact and deal records with their types and option sets, the pipelines and their stages, the lifecycle stages
and the association labels. Reads schema/schema.json and, when the day folder holds the snapshot of the crm variant, raw/
for which fields the team fills. Reads JSON, never the network. Writes derived/data-model.json and derived/data-model.md.

A field is used when it is filled on at least one record of the snapshot. Without a snapshot only the fields the team
created are listed, because nothing else separates a field the team uses from one the CRM ships."""
import json, os, sys
from crmprofile import closed_kinds, enum_counts, fill
from scope import cli, load_connection

RECORDS = ("companies", "contacts", "deals")
ACTIVITY = ("meetings", "calls", "emails", "notes", "tasks")
LIFECYCLE = "lifecyclestage"
MAX_VALUES = 15


def computed(p: dict) -> bool:
    """A field the CRM fills itself: calculated, or read-only for every user."""
    return bool(p.get("calculated") or (p.get("modificationMetadata") or {}).get("readOnlyValue"))


def options(p: dict) -> list:
    shown = sorted((o for o in p.get("options") or [] if not o.get("hidden")), key=lambda o: o.get("displayOrder", 0))
    return [{"value": o.get("value"), "label": o.get("label") or o.get("value")} for o in shown]


def field(p: dict, counts, records) -> dict:
    out = {"name": p["name"], "label": p.get("label") or p["name"], "type": p.get("type"), "field_type": p.get("fieldType"),
           "group": p.get("groupName") or "", "defined_by": "crm" if p.get("hubspotDefined") else "team",
           "computed": computed(p), "unique": bool(p.get("hasUniqueValue")), "options": options(p),
           "filled": None if counts is None else counts.get(p["name"], 0)}
    if records is not None and p.get("type") == "enumeration" and out["filled"]:
        out["values_used"] = enum_counts(records, p)
    return out


def record_object(o, records) -> dict:
    if not o or not o.get("readable"):
        return {"readable": False, "status": (o or {}).get("status")}
    props = o.get("properties", [])
    counts = None if records is None else fill(records)
    used = [p for p in props if (counts.get(p["name"]) if counts is not None else not p.get("hubspotDefined"))]
    out = {"readable": True, "records": o.get("count"), "snapshot_records": None if records is None else len(records),
           "properties": len(props), "custom": sum(1 for p in props if not p.get("hubspotDefined")),
           "used": sorted((field(p, counts, records) for p in used),
                          key=lambda f: (f["computed"], f["group"], f["label"].lower()))}
    if counts is not None:
        out["team_never_filled"] = [{"name": p["name"], "label": p.get("label") or p["name"]}
                                    for p in props if not p.get("hubspotDefined") and not counts.get(p["name"])]
    return out


def pipeline(pl: dict, kinds: dict, counted) -> dict:
    c = counted if counted and "error" not in counted else None
    stages = []
    for s in sorted(pl.get("stages", []), key=lambda s: s.get("displayOrder", 0)):
        meta = s.get("metadata") or {}
        stages.append({"id": s["id"], "label": s["label"], "order": s.get("displayOrder", 0),
                       "probability": meta.get("probability"), "closed": str(meta.get("isClosed")).lower() == "true",
                       "outcome": kinds.get(s["id"]), "deals": c["stages"].get(s["label"]) if c else None})
    return {"id": pl["id"], "label": pl["label"], "deals": c["total"] if c else None, "stages": stages}


def pipelines(schema: dict) -> dict:
    counted, out = schema.get("pipeline_counts") or {}, {}
    for obj, p in (schema.get("pipelines") or {}).items():
        if not p.get("readable"):
            out[obj] = {"readable": False, "status": p.get("status")}
            continue
        kinds = closed_kinds(p.get("results", []))
        out[obj] = {"readable": True, "pipelines": [pipeline(pl, kinds, counted.get(pl["label"]) if obj == "deals" else None)
                                                    for pl in p.get("results", [])]}
    return out


def lifecycle(objects: dict, records: dict) -> dict:
    out = {}
    for obj in ("contacts", "companies"):
        o = objects.get(obj) or {}
        prop = next((p for p in o.get("properties", []) if p.get("name") == LIFECYCLE), None)
        if not o.get("readable") or prop is None:
            continue
        recs = records.get(obj)
        out[obj] = {"stages": options(prop), "values_used": None if recs is None else enum_counts(recs, prop)}
    return out


def awareness_basis(lc: dict, pls: dict) -> str:
    """What the awareness stages page is written from: the lifecycle stages when a record of the snapshot carries one, or,
    without a snapshot, when the field holds stages; else the deal stages when a deal pipeline is readable; else none,
    and the page becomes a question."""
    for v in lc.values():
        used = v["values_used"]
        if v["stages"] and (used is None or any(k != "(empty)" for k in used)):
            return "lifecycle"
    if any(pl["stages"] for pl in (pls.get("deals") or {}).get("pipelines", [])):
        return "deal-stages"
    return "none"


def build(schema: dict, records: dict) -> dict:
    objects = schema.get("objects", {})
    pls, lc = pipelines(schema), lifecycle(objects, records)
    co = schema.get("custom_objects") or {"readable": False, "status": "not read"}
    return {"measured": all(records.get(o) is not None for o in RECORDS),
            "objects": {n: {"readable": bool(o.get("readable")), "status": o.get("status"), "records": o.get("count")}
                        for n, o in objects.items()},
            "custom_objects": ([{"name": c.get("name"), "label": (c.get("labels") or {}).get("singular") or c.get("name"),
                                 "properties": len(c.get("properties") or [])} for c in co.get("results", [])]
                               if co.get("readable") else {"readable": False, "status": co.get("status")}),
            "records": {obj: record_object(objects.get(obj), records.get(obj)) for obj in RECORDS},
            "pipelines": pls, "lifecycle": lc, "awareness_basis": awareness_basis(lc, pls),
            "associations": {pair: ([str(r.get("label") or "unlabelled") for r in a.get("results", [])] if a.get("readable")
                                    else {"readable": False, "status": a.get("status")})
                             for pair, a in (schema.get("association_labels") or {}).items()},
            "owners": (schema.get("owners") or {}).get("count")}


def esc(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def values_cell(f: dict) -> str:
    """Each option as `Label (value)`, with its count when the snapshot measured it, then any value no option names."""
    used, labels = f.get("values_used"), {o["label"] for o in f["options"]}
    items = [f"{esc(o['label'])} (`{esc(o['value'])}`)" + (f" {used.get(o['label'], 0)}" if used is not None else "")
             for o in f["options"]]
    items += [f"{esc(k)} {v}" for k, v in (used or {}).items() if k not in labels]
    extra = len(items) - MAX_VALUES
    return ", ".join(items[:MAX_VALUES]) + (f", and {extra} more" if extra > 0 else "")


def record_lines(obj: str, r: dict) -> list:
    if not r.get("readable"):
        return [f"## {obj}: not readable ({r.get('status')})", ""]
    n = len(r["used"])
    lines = [f"## {obj}: {n} field{'' if n == 1 else 's'} used of {r['properties']}, {r['custom']} created by the team", "",
             "| Field | Slug | Type | Group | Defined by | Filled | Values |", "|---|---|---|---|---|---|---|"]
    for f in r["used"]:
        by = ("the team" if f["defined_by"] == "team" else "the CRM") + (", computed" if f["computed"] else "") \
             + (", unique" if f["unique"] else "")
        filled = "not measured" if f["filled"] is None else f"{f['filled']} of {r['snapshot_records']}"
        lines.append(f"| {esc(f['label'])} | `{f['name']}` | {f['type']}, {f['field_type']} | {esc(f['group'])} | {by} | "
                     f"{filled} | {values_cell(f)} |")
    if r.get("team_never_filled"):
        lines += ["", "Created by the team and never filled: "
                  + ", ".join(f"{esc(x['label'])} (`{x['name']}`)" for x in r["team_never_filled"])]
    return lines + [""]


def render(model: dict, day: str = "") -> str:
    lines = [f"# Data model, HubSpot, schema of {day}" if day else "# Data model, HubSpot", ""]
    if model["measured"]:
        lines += ["A field is used when it is filled on at least one record the snapshot read.", ""]
    else:
        lines += ["No snapshot: only the fields the team created are listed. Which of the CRM's own fields the team fills "
                  "is read from the snapshot of the crm variant.", ""]
    lines += ["## Objects", ""]
    for name, o in model["objects"].items():
        lines.append(f"- {name}: {o['records']} records" if o["readable"] else f"- {name}: not readable ({o['status']})")
    co = model["custom_objects"]
    lines += ["", "Custom objects: " + (", ".join(f"{esc(c['label'])} (`{c['name']}`, {c['properties']} properties)" for c in co)
                                        or "none") if isinstance(co, list) else f"Custom objects: not readable ({co['status']})", ""]
    for obj in RECORDS:
        lines += record_lines(obj, model["records"][obj])
    lines += ["## Pipelines", ""]
    for obj, p in model["pipelines"].items():
        if not p["readable"]:
            lines += [f"- {obj}: not readable ({p['status']})", ""]
            continue
        for pl in p["pipelines"]:
            total = "" if pl["deals"] is None else f", {pl['deals']} deals"
            lines += [f"### {obj} / {esc(pl['label'])} (`{pl['id']}`){total}", "",
                      "| Stage | Id | Order | Probability | Closed | Outcome | Deals |", "|---|---|---|---|---|---|---|"]
            for s in pl["stages"]:
                lines.append(f"| {esc(s['label'])} | `{s['id']}` | {s['order']} | {s['probability'] if s['probability'] is not None else '/'} | "
                             f"{'yes' if s['closed'] else 'no'} | {s['outcome'] or '/'} | {'/' if s['deals'] is None else s['deals']} |")
            lines.append("")
    lines += ["## Lifecycle stages", ""]
    for obj, v in model["lifecycle"].items():
        used = v["values_used"] or {}
        stages = ", ".join(f"{esc(s['label'])} (`{esc(s['value'])}`)" + (f" {used.get(s['label'], 0)}" if v["values_used"] is not None else "")
                           for s in v["stages"])
        empty = f", (empty) {used['(empty)']}" if "(empty)" in used else ""
        lines.append(f"- {obj}.{LIFECYCLE}: {stages or 'no stage'}{empty}")
    if not model["lifecycle"]:
        lines.append("- no lifecycle stage field readable")
    lines += ["", f"The awareness stages are written from: {model['awareness_basis']}", "", "## Association labels", ""]
    for pair, labels in model["associations"].items():
        lines.append(f"- {pair}: " + (", ".join(esc(l) for l in labels) or "none" if isinstance(labels, list)
                                     else f"not readable ({labels['status']})"))
    lines += ["", "## Activity the CRM records", ""]
    for name in ACTIVITY:
        o = model["objects"].get(name)
        if o is not None:
            lines.append(f"- {name}: {o['records']} records" if o["readable"] else f"- {name}: not readable ({o['status']})")
    lines += ["", f"## Owners: {model['owners'] if model['owners'] is not None else '/'}"]
    return "\n".join(lines) + "\n"


def load_records(day_dir: str, name: str):
    path = os.path.join(day_dir, "raw", f"{name}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["records"] if isinstance(data, dict) else data


def main(scope: dict, day_dir: str):
    path = os.path.join(day_dir, "schema", "schema.json")
    if not os.path.exists(path):
        raise SystemExit(f"no schema: {path} is missing, run schema.py first")
    with open(path, encoding="utf-8") as f:
        schema = json.load(f)
    model = build(schema, {obj: load_records(day_dir, obj) for obj in RECORDS})
    out = os.path.join(day_dir, "derived")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "data-model.json"), "w", encoding="utf-8") as f:
        json.dump(model, f, ensure_ascii=False, indent=1)
    text = render(model, scope["snapshot_date"].isoformat())
    with open(os.path.join(out, "data-model.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main(*cli(sys.argv, load_connection))
