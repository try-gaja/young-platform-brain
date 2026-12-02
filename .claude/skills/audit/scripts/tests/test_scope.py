import datetime, json, os, tempfile, unittest
import scope
import baseline, crmprofile, kpis, people, tables, winloss
from extract import out_of_scope_on_deals

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")


def rec(i, **p):
    return {"id": str(i), "properties": p}


def link(*ids, primary=False):
    return [{"id": str(i), "labels": ["Primary"] if primary else []} for i in ids]


def write_scope(d: str, raw: dict) -> str:
    path = os.path.join(d, "scope.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(raw, f)
    return path


class ScopeTest(unittest.TestCase):
    def test_scope_rejects_missing_keys(self):
        with tempfile.TemporaryDirectory() as d:
            path = write_scope(d, {"crm": "hubspot", "sales_pipeline": "Sales", "snapshot_date": "2026-10-16", "data_dir": d})
            with self.assertRaises(ValueError) as e:
                scope.load(path)
            self.assertIn("pipelines", str(e.exception))

    def test_scope_needs_a_data_dir_or_a_client_slug(self):
        with self.assertRaises(ValueError) as e:
            scope.build({"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales", "snapshot_date": "2026-10-16"})
        self.assertIn("data_dir", str(e.exception))

    def test_sales_pipeline_must_be_extracted(self):
        with self.assertRaises(ValueError) as e:
            scope.build({"crm": "hubspot", "pipelines": ["Renewals"], "sales_pipeline": "Sales",
                         "snapshot_date": "2026-10-16", "data_dir": "/tmp/x"})
        self.assertIn("sales_pipeline", str(e.exception))

    def test_example_loads_with_defaults_and_the_slug_folder(self):
        s = scope.load(os.path.join(FIXTURES, "scope-example.json"))
        self.assertEqual(s["snapshot_date"], datetime.date(2026, 11, 2))
        self.assertEqual(s["data_dir"], os.path.expanduser("~/Desktop/acme-data/hubspot/2026-11-02/"))
        self.assertEqual(s["territories"], ["Spain", "Germany"])
        minimal = scope.build({"crm": "pipedrive", "pipelines": ["Sales"], "sales_pipeline": "Sales",
                               "snapshot_date": "2026-10-16", "data_dir": "~/runs/x"})
        self.assertEqual(minimal["crm"], "pipedrive")
        self.assertEqual(minimal["data_dir"], os.path.expanduser("~/runs/x"))
        self.assertEqual((minimal["token_env"], minimal["keychain_service"], minimal["role_field"]), ("CRM_API_KEY", None, None))
        for key in ("contact_filter", "exclude_company_types", "out_of_scope_contact_values", "own_domains", "territories", "role_prefixes"):
            self.assertEqual(minimal[key], [], key)
        self.assertEqual(minimal["role_to_function"], {})

    def test_unknown_key_is_refused(self):
        """A misspelt key is named and refused, never dropped: 'territory' for 'territories' would leave every location off."""
        base = {"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales", "snapshot_date": "2026-10-16", "data_dir": "/tmp/x"}
        with self.assertRaises(ValueError) as e:
            scope.build(dict(base, territory=["Spain"]))
        self.assertIn("territory", str(e.exception))
        with self.assertRaises(ValueError):
            scope.build_connection(dict(base, token_evn="X"))

    def test_null_on_a_defaulted_key_takes_the_default(self):
        s = scope.build({"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales", "snapshot_date": "2026-10-16",
                         "data_dir": "/tmp/x", "territories": None, "token_env": None, "role_to_function": None, "contact_filter": None})
        self.assertEqual((s["territories"], s["token_env"], s["role_to_function"], s["contact_filter"]), ([], "CRM_API_KEY", {}, []))

    def test_a_contact_filter_operator_the_probe_cannot_read_is_refused(self):
        base = {"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales", "snapshot_date": "2026-10-16", "data_dir": "/tmp/x"}
        with self.assertRaises(ValueError) as e:
            scope.build(dict(base, contact_filter=[{"propertyName": "segment", "operator": "CONTAINS_TOKEN", "value": "buy"}]))
        self.assertIn("CONTAINS_TOKEN", str(e.exception))
        for op in ("EQ", "IN", "NEQ", "NOT_IN"):
            scope.build(dict(base, contact_filter=[{"propertyName": "segment", "operator": op, "values": ["a"]}]))

    def test_neq_and_not_in_values_mark_a_contact_out_of_scope(self):
        """'Everyone but students': the filter's NEQ or NOT_IN values are out-of-scope values, so a student on a deal leaves
        every count and every account page, with out_of_scope_contact_values empty."""
        base = {"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales", "snapshot_date": "2026-10-16", "data_dir": "/tmp/x"}
        student, buyer, blank = (rec(1, segment="student"), rec(2, segment="buyer"), rec(3))
        neq = scope.build(dict(base, contact_filter=[{"propertyName": "segment", "operator": "NEQ", "value": "student"}]))
        self.assertEqual([scope.out_of_scope_contact(c, neq) for c in (student, buyer, blank)], [True, False, False])
        not_in = scope.build(dict(base, contact_filter=[{"propertyName": "segment", "operator": "NOT_IN", "values": ["student", "press"]}]))
        self.assertTrue(scope.out_of_scope_contact(rec(4, segment="press"), not_in))
        self.assertEqual(scope.out_of_scope_values(not_in), ["press", "student"])
        eq = scope.build(dict(base, contact_filter=[{"propertyName": "segment", "operator": "EQ", "value": "buyer"}],
                              out_of_scope_contact_values=["student"]))
        self.assertEqual([scope.out_of_scope_contact(c, eq) for c in (student, buyer, rec(5, segment="buyer;student"))], [True, False, False])

    def test_window_is_twelve_complete_months(self):
        w = scope.window(datetime.date(2026, 10, 16))
        self.assertEqual(len(w), 12)
        self.assertEqual((w[0], w[-1]), ("2025-10", "2026-09"))
        self.assertEqual(scope.window(datetime.date(2026, 1, 31)), [f"2025-{m:02d}" for m in range(1, 13)])


STAGES = [{"id": "won", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "lost", "label": "Closed Lost", "metadata": {"isClosed": "true", "probability": "0.0"}}, {"id": "demo", "label": "Demo Booked"}]
MINIMAL_RAW = {
    "pipelines": [{"id": "p1", "label": "Sales", "stages": STAGES}],
    "deals": [rec(1, dealstage="won", amount="1200", createdate="2025-11-03T09:00:00Z", closedate="2026-01-15T09:00:00Z", hubspot_owner_id="5"),
              rec(2, dealstage="lost", createdate="2025-12-01T09:00:00Z", closedate="2026-02-10T09:00:00Z"),
              rec(3, dealstage="won", amount="800", createdate="2026-02-01T09:00:00Z", closedate="2026-03-01T09:00:00Z"),
              rec(4, dealstage="lost", amount="500", createdate="2026-03-01T09:00:00Z", closedate="2026-05-20T09:00:00Z"),
              rec(5, dealstage="demo", amount="2000", createdate="2026-06-01T09:00:00Z", notes_last_updated="2026-09-30T09:00:00Z"),
              rec(6, dealstage="demo", createdate="2026-07-01T09:00:00Z")],
    "contacts": [rec(20, jobtitle="Head of Procurement"), rec(21, jobtitle="IT Manager")],
    "companies": {"records": [rec(10, name="Brio Labs", country="Spain", industry="Software", numberofemployees="40"),
                              rec(11, name="Kestrel Freight", industry="Logistics")], "excluded_by_type": 0},
    "owners": [{"id": "5", "firstName": "Sam", "lastName": "Ortiz", "archived": False}],
    "assoc-deals-companies": {"1": link(10, primary=True), "2": link(10), "3": [], "4": link(11, primary=True), "5": link(11), "6": []},
    "assoc-deals-contacts": {"1": link(20), "2": link(21), "3": link(20), "4": [], "5": link(21), "6": []},
    "assoc-contacts-companies": {"20": link(10), "21": link(11)},
    "meetings": [rec("m1", hs_meeting_start_time="2026-01-10T10:00:00Z")],
    "assoc-deals-meetings": {"1": link("m1")}, "assoc-companies-meetings": {},
    "assoc-deals-emails": {}, "assoc-deals-notes": {},
    "deal_properties": [{"name": "dealtype", "options": []}],
}
MINIMAL_SCHEMA = {"objects": {"deals": {"properties": [{"name": "amount"}, {"name": "dealtype", "type": "enumeration", "options": []}]},
                              "contacts": {"properties": [{"name": "jobtitle"}]},
                              "companies": {"properties": [{"name": "country"}]}}}


class MinimalScopeTest(unittest.TestCase):
    def test_scope_minimal_runs(self):
        """One pipeline, no filter, no exclusion, no territory, no role field: every derived phase runs."""
        s = scope.build({"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales",
                         "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused"})
        b = baseline.baseline(MINIMAL_RAW, s)
        self.assertEqual(b["territories"], [])
        self.assertEqual(b["all"]["deals"], 6)
        self.assertNotIn("Spain", b)
        self.assertEqual(b["all"]["open_pipeline"]["deals"], 2)
        self.assertEqual((b["all"]["open_pipeline"]["amount_sum"], b["all"]["open_pipeline"]["deals_with_amount"]), (2000, 1))
        self.assertEqual(b["meetings"]["minimum_on_sales_deals / all"]["per_month"]["2026-01"], 1)
        self.assertEqual(b["window"], "2025-10 to 2026-09")
        p = crmprofile.profile(MINIMAL_RAW, MINIMAL_SCHEMA, s)
        self.assertEqual(p["deals"]["without"], {"amount": 2, "closedate": 2, "company": 2, "contact": 2})
        w = winloss.winloss(MINIMAL_RAW, s)
        self.assertEqual(w["closed"], {"won": 2, "lost": 2})
        out, _ = people.people(MINIMAL_RAW, s)
        self.assertEqual(out["role_function_agreement"], {"contacts": 0, "agree": 0})
        text = kpis.render(b, w)
        self.assertIn("## All", text)
        self.assertNotIn("Spain", text)


class OutOfScopeContactTest(unittest.TestCase):
    def test_out_of_scope_contacts_are_left_out_of_every_count(self):
        """A contact carrying an out-of-scope value sits on a closed deal: the extraction counts it, and no contact count of the
        report's derived files does, the profile, the people, the tables and the median contacts per deal."""
        s = scope.build({"crm": "hubspot", "pipelines": ["Sales"], "sales_pipeline": "Sales", "snapshot_date": "2026-10-16",
                         "data_dir": "/tmp/unused", "contact_filter": [{"propertyName": "contact_segment", "operator": "EQ", "value": "buyer"}],
                         "out_of_scope_contact_values": ["job_seeker"]})
        raw = dict(MINIMAL_RAW, contacts=MINIMAL_RAW["contacts"] + [rec(22, jobtitle="Applicant", contact_segment="job_seeker")],
                   **{"assoc-deals-contacts": dict(MINIMAL_RAW["assoc-deals-contacts"], **{"2": link(21, 22)}),
                      "assoc-contacts-companies": dict(MINIMAL_RAW["assoc-contacts-companies"], **{"22": link(10)})})
        self.assertEqual(out_of_scope_on_deals(raw["contacts"], {"20", "21", "22"}, s), 1)
        self.assertTrue(scope.out_of_scope_contact(raw["contacts"][-1], s))
        p = crmprofile.profile(raw, MINIMAL_SCHEMA, s)["contacts"]
        self.assertEqual((p["total"], p["key_fields"]["jobtitle"]), (2, 2))
        out, _ = people.people(raw, s)
        self.assertEqual((out["population"]["contacts"], out["population"]["links"]), (2, 3))
        self.assertEqual(out["contacts_fill"]["jobtitle"], 2)
        self.assertEqual(tables.build(raw, s)["contacts_per_deal"]["1"], {"won": 2, "lost": 1})
        self.assertEqual(winloss.winloss(raw, s)["median_per_deal"]["contacts"], {"won": 1, "lost": 0.5})


if __name__ == "__main__":
    unittest.main()
