"""Every script's main() on small synthetic CRMs unlike the first one the skill was coded from: one pipeline, no stage history,
no meeting file, meetings readable and none logged, seven closed deals. The report and the KPI file are read for the wording
defects a single count of 1 or 0 used to produce."""
import contextlib, io, json, os, re, tempfile, unittest
import scope
import baseline, crmprofile, kpis, people, report, tables, winloss

STAGES = [{"id": "901", "label": "First Call", "displayOrder": 0, "metadata": {"isClosed": "false", "probability": "0.2"}},
          {"id": "902", "label": "Offer Out", "displayOrder": 1, "metadata": {"isClosed": "false", "probability": "0.6"}},
          {"id": "903", "label": "Signed", "displayOrder": 2, "metadata": {"isClosed": "true", "probability": "1.0"}},
          {"id": "904", "label": "Gone", "displayOrder": 3, "metadata": {"isClosed": "true", "probability": "0.0"}}]
WRONG = [r"\b1 (deals|companies|contacts|groups|won deals|lost deals|open deals|closed deals)\b",
         r"\b1 (have|are|share|carry)\b", r"between (\d{4}) and \1\b", r", 0 have\b", r"\(none\) as their source",
         r"far apart: 0 a month", r"\. \n", r"\b0 closed in batches\b", r"\bthe 1 \w+s\b", r"\bOf the 1 companies\b"]


def build(out, meetings=False, history=False, n_won=3, n_lost=4):
    raw, sch = os.path.join(out, "raw"), os.path.join(out, "schema")
    os.makedirs(raw)
    os.makedirs(sch)
    pipelines = [{"id": "77", "label": "Only Pipe", "stages": STAGES}]
    deals, i = [], 0
    for kind, n, st in (("won", n_won, "903"), ("lost", n_lost, "904"), ("open", 3, "901")):
        for _ in range(n):
            i += 1
            p = {"dealname": f"Deal {i}", "dealstage": st, "pipeline": "77", "createdate": f"2025-0{1 + i % 8}-01T00:00:00Z",
                 "amount": str(1000 * i) if i % 2 else "0", "dealtype": "newbusiness"}
            if kind != "open":
                p["closedate"] = f"2025-{10 + i % 2}-1{i % 9}T00:00:00Z"
            if history:
                p["hs_v2_date_entered_901"] = p["createdate"]
            deals.append({"id": str(100 + i), "properties": p})
    companies = [{"id": "1", "properties": {"name": "Brio", "country": "Spain", "domain": "brio.example", "numberofemployees": "50", "industry": "RETAIL"}},
                 {"id": "2", "properties": {"name": "Kestrel", "domain": "kestrel.example"}}]
    contacts = [{"id": "11", "properties": {"jobtitle": "Head of Sales", "firstname": "A", "lastname": "B"}}, {"id": "12", "properties": {}}]
    files = {"pipelines": pipelines, "deals": deals, "contacts": contacts, "companies": {"records": companies, "excluded_by_type": 0},
             "owners": [], "assoc-deals-companies": {d["id"]: ([{"id": "1", "labels": ["Primary"]}] if int(d["id"]) % 3 else []) for d in deals},
             "assoc-deals-contacts": {d["id"]: ([{"id": "11", "labels": []}] if int(d["id"]) % 2 else []) for d in deals},
             "assoc-contacts-companies": {"11": [{"id": "1", "labels": []}], "12": []}}
    if meetings:
        files.update({"meetings": [], "assoc-deals-meetings": {d["id"]: [] for d in deals}, "assoc-companies-meetings": {"1": [], "2": []},
                      "assoc-deals-emails": {d["id"]: [] for d in deals}, "assoc-deals-notes": {d["id"]: [] for d in deals}})
    for k, v in files.items():
        with open(os.path.join(raw, k + ".json"), "w", encoding="utf-8") as f:
            json.dump(v, f)
    props = lambda names: [{"name": n, "label": n, "type": "string", "hubspotDefined": True} for n in names]
    schema = {"objects": {"deals": {"readable": True, "properties": props(["amount", "closedate", "dealname", "dealstage", "createdate"]) +
                                    [{"name": "dealtype", "label": "Deal Type", "type": "enumeration", "hubspotDefined": True,
                                      "options": [{"value": "newbusiness", "label": "New Business"}]}]},
                          "contacts": {"readable": True, "properties": props(["jobtitle", "email"])},
                          "companies": {"readable": True, "properties": props(["domain", "country"])}},
              "pipelines": {"deals": {"readable": True, "results": pipelines}}}
    with open(os.path.join(sch, "schema.json"), "w", encoding="utf-8") as f:
        json.dump(schema, f)
    return scope.build({"crm": "hubspot", "pipelines": ["Only Pipe"], "sales_pipeline": "Only Pipe", "snapshot_date": "2026-10-16", "data_dir": out})


def run(**kw):
    with tempfile.TemporaryDirectory() as out:
        sc = build(out, **kw)
        with contextlib.redirect_stdout(io.StringIO()):
            for m in (crmprofile, baseline, winloss, people, tables, report):
                m.main(sc, out)
        d = os.path.join(out, "derived")
        with open(os.path.join(d, "baseline.json"), encoding="utf-8") as f:
            b = json.load(f)
        with open(os.path.join(d, "winloss.json"), encoding="utf-8") as f:
            w = json.load(f)
        with open(os.path.join(d, "audit-report.md"), encoding="utf-8") as f:
            rep = f.read()
        with open(os.path.join(d, "2026-10-16-hubspot-crm-analysis.md"), encoding="utf-8") as f:
            src = f.read()
        return rep, src, kpis.render(b, w)


class EndToEndTest(unittest.TestCase):
    def check(self, *texts):
        for t in texts:
            for pattern in WRONG:
                self.assertIsNone(re.search(pattern, t), f"{pattern}: {(re.search(pattern, t) or [''])[0]!r}")

    def test_no_meeting_file_no_history_seven_closed(self):
        rep, src, k = run()
        self.check(rep, src, k)
        self.assertIn("Meetings are not counted.", rep)
        self.assertIn("They were all created in 2025.", rep)
        self.assertIn("- **No source recorded: 3 won, 4 lost.**", rep)
        self.assertIn("of the Only Pipe pipeline, the", src)

    def test_meetings_readable_none_logged(self):
        rep, src, k = run(meetings=True, history=True)
        self.check(rep, src, k)
        self.assertIn("Reliability: not measured. No meeting is logged", rep)

    def test_fourteen_closed(self):
        rep, src, k = run(meetings=True, history=True, n_won=8, n_lost=6)
        self.check(rep, src, k)


if __name__ == "__main__":
    unittest.main()
