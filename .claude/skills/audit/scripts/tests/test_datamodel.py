"""datamodel.py on a small synthetic schema, with and without the snapshot of the crm variant."""
import contextlib, io, json, os, tempfile, unittest
import datamodel, scope

STAGES = [{"id": "s1", "label": "Discovery", "displayOrder": 0, "metadata": {"isClosed": "false", "probability": "0.2"}},
          {"id": "s3", "label": "Lost", "displayOrder": 2, "metadata": {"isClosed": "true", "probability": "0.0"}},
          {"id": "s2", "label": "Won", "displayOrder": 1, "metadata": {"isClosed": "true", "probability": "1.0"}}]
LIFECYCLE = {"name": "lifecyclestage", "label": "Lifecycle Stage", "type": "enumeration", "fieldType": "radio",
             "groupName": "contactinformation", "hubspotDefined": True,
             "options": [{"value": "lead", "label": "Lead", "displayOrder": 1},
                         {"value": "customer", "label": "Customer", "displayOrder": 2},
                         {"value": "old", "label": "Old", "displayOrder": 3, "hidden": True}]}


def prop(name, label, kind="string", crm=True, **extra):
    return dict({"name": name, "label": label, "type": kind, "fieldType": "text", "groupName": "info", "hubspotDefined": crm}, **extra)


def schema(lifecycle=True, pipelines=True):
    contacts = [prop("email", "Email"), prop("jobtitle", "Job Title"), prop("fax", "Fax"),
                prop("buyer_role", "Buyer role", "enumeration", crm=False,
                     options=[{"value": "champ", "label": "Champion", "displayOrder": 0}, {"value": "dm", "label": "Decision maker", "displayOrder": 1}]),
                prop("old_score", "Old score", "number", crm=False),
                prop("notes_last_contacted", "Last Contacted", "datetime", calculated=True)]
    companies = [prop("domain", "Company Domain Name", hasUniqueValue=True), prop("segment", "Segment", "enumeration", crm=False,
                                                                              options=[{"value": "smb", "label": "SMB | small", "displayOrder": 0}])]
    if lifecycle:
        contacts.append(LIFECYCLE)
        companies.append(dict(LIFECYCLE, groupName="companyinformation"))
    out = {"objects": {"contacts": {"readable": True, "count": 3, "properties": contacts},
                       "companies": {"readable": True, "count": 2, "properties": companies},
                       "deals": {"readable": True, "count": 4, "properties": [prop("dealname", "Deal Name"), prop("amount", "Amount", "number")]},
                       "meetings": {"readable": False, "status": 403, "count": None, "properties": []},
                       "calls": {"readable": True, "count": 9, "properties": []}},
           "custom_objects": {"readable": True, "results": [{"name": "p_partner", "labels": {"singular": "Partner"}, "properties": [{}, {}]}]},
           "pipelines": {"deals": {"readable": True, "results": [{"id": "p1", "label": "Sales", "stages": STAGES}] if pipelines else []},
                         "tickets": {"readable": False, "status": 403, "results": []}},
           "pipeline_counts": {"Sales": {"total": 4, "stages": {"Discovery": 2, "Won": 1, "Lost": 1}}},
           "association_labels": {"deals-contacts": {"readable": True, "results": [{"label": None}, {"label": "Decision maker"}]},
                                  "contacts-companies": {"readable": False, "status": 403, "results": []}},
           "owners": {"count": 3}}
    return out


RECORDS = {"contacts": [{"id": "1", "properties": {"email": "a@x.example", "jobtitle": "CEO", "buyer_role": "champ", "lifecyclestage": "lead"}},
                        {"id": "2", "properties": {"email": "b@x.example", "buyer_role": "champ;dm", "lifecyclestage": "customer"}},
                        {"id": "3", "properties": {"email": "c@x.example", "notes_last_contacted": "2026-01-01"}}],
           "companies": [{"id": "9", "properties": {"domain": "x.example", "segment": "smb"}}, {"id": "8", "properties": {}}],
           "deals": [{"id": "5", "properties": {"dealname": "One", "amount": "0"}}]}


class DataModelTest(unittest.TestCase):
    def test_used_fields_from_the_snapshot(self):
        m = datamodel.build(schema(), RECORDS)
        self.assertTrue(m["measured"])
        names = [f["name"] for f in m["records"]["contacts"]["used"]]
        self.assertEqual(set(names), {"email", "jobtitle", "buyer_role", "lifecyclestage", "notes_last_contacted"})
        self.assertEqual(names[-1], "notes_last_contacted")
        self.assertEqual(m["records"]["contacts"]["team_never_filled"], [{"name": "old_score", "label": "Old score"}])
        role = next(f for f in m["records"]["contacts"]["used"] if f["name"] == "buyer_role")
        self.assertEqual((role["defined_by"], role["filled"]), ("team", 2))
        self.assertEqual(role["values_used"], {"Champion": 2, "Decision maker": 1, "(empty)": 1})
        self.assertEqual([f["name"] for f in m["records"]["deals"]["used"]], ["dealname"])

    def test_without_snapshot_only_team_fields(self):
        m = datamodel.build(schema(), {})
        self.assertFalse(m["measured"])
        self.assertEqual([f["name"] for f in m["records"]["contacts"]["used"]], ["buyer_role", "old_score"])
        self.assertIsNone(m["records"]["contacts"]["used"][0]["filled"])
        self.assertNotIn("team_never_filled", m["records"]["contacts"])
        self.assertIn("No snapshot", datamodel.render(m))

    def test_computed_and_unique_flags(self):
        m = datamodel.build(schema(), RECORDS)
        last = next(f for f in m["records"]["contacts"]["used"] if f["name"] == "notes_last_contacted")
        domain = next(f for f in m["records"]["companies"]["used"] if f["name"] == "domain")
        self.assertTrue(last["computed"])
        self.assertTrue(domain["unique"])

    def test_stages_ordered_with_metadata_and_counts(self):
        stages = datamodel.build(schema(), RECORDS)["pipelines"]["deals"]["pipelines"][0]["stages"]
        self.assertEqual([s["label"] for s in stages], ["Discovery", "Won", "Lost"])
        self.assertEqual([s["outcome"] for s in stages], [None, "won", "lost"])
        self.assertEqual([s["deals"] for s in stages], [2, 1, 1])
        self.assertEqual(stages[0]["probability"], "0.2")

    def test_lifecycle_hidden_option_left_out_and_counted(self):
        lc = datamodel.build(schema(), RECORDS)["lifecycle"]
        self.assertEqual([s["value"] for s in lc["contacts"]["stages"]], ["lead", "customer"])
        self.assertEqual(lc["contacts"]["values_used"], {"Lead": 1, "Customer": 1, "(empty)": 1})

    def test_awareness_basis(self):
        self.assertEqual(datamodel.build(schema(), RECORDS)["awareness_basis"], "lifecycle")
        unused = {k: [dict(r, properties={p: v for p, v in r["properties"].items() if p != "lifecyclestage"}) for r in v]
                  for k, v in RECORDS.items()}
        self.assertEqual(datamodel.build(schema(), unused)["awareness_basis"], "deal-stages")
        self.assertEqual(datamodel.build(schema(lifecycle=False), RECORDS)["awareness_basis"], "deal-stages")
        self.assertEqual(datamodel.build(schema(lifecycle=False, pipelines=False), RECORDS)["awareness_basis"], "none")

    def test_render_escapes_and_names_what_is_unreadable(self):
        text = datamodel.render(datamodel.build(schema(), RECORDS), "2026-10-16")
        self.assertTrue(text.startswith("# Data model, HubSpot, schema of 2026-10-16\n"))
        self.assertIn("SMB \\| small", text)
        self.assertIn("- meetings: not readable (403)", text)
        self.assertIn("- tickets: not readable (403)", text)
        self.assertIn("- deals-contacts: unlabelled, Decision maker", text)
        self.assertIn("- contacts-companies: not readable (403)", text)
        self.assertIn("Partner (`p_partner`, 2 properties)", text)
        self.assertIn("Created by the team and never filled: Old score (`old_score`)", text)
        self.assertIn("| Won | `s2` | 1 | 1.0 | yes | won | 1 |", text)

    def test_main_reads_the_day_folder(self):
        with tempfile.TemporaryDirectory() as day:
            os.makedirs(os.path.join(day, "schema"))
            os.makedirs(os.path.join(day, "raw"))
            with open(os.path.join(day, "schema", "schema.json"), "w", encoding="utf-8") as f:
                json.dump(schema(), f)
            for obj, recs in RECORDS.items():
                with open(os.path.join(day, "raw", f"{obj}.json"), "w", encoding="utf-8") as f:
                    json.dump({"records": recs, "excluded_by_type": 0} if obj == "companies" else recs, f)
            sc = scope.build_connection({"crm": "hubspot", "snapshot_date": "2026-10-16", "data_dir": day})
            with contextlib.redirect_stdout(io.StringIO()):
                datamodel.main(sc, day)
            with open(os.path.join(day, "derived", "data-model.json"), encoding="utf-8") as f:
                m = json.load(f)
            self.assertTrue(m["measured"])
            self.assertEqual(m["records"]["companies"]["snapshot_records"], 2)
            self.assertTrue(os.path.exists(os.path.join(day, "derived", "data-model.md")))

    def test_main_without_schema_stops(self):
        with tempfile.TemporaryDirectory() as day:
            sc = scope.build_connection({"crm": "hubspot", "snapshot_date": "2026-10-16", "data_dir": day})
            with self.assertRaises(SystemExit) as e:
                datamodel.main(sc, day)
            self.assertIn("run schema.py first", str(e.exception))


if __name__ == "__main__":
    unittest.main()
