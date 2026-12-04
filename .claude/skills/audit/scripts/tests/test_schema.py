import contextlib, io, json, os, tempfile, unittest, urllib.parse
import scope
from hs import Client, HubSpotError
from schema import read_objects, discriminator_candidates, render_summary, read_lists, option_counts, counts_line, pipeline_counts
from schema import main as schema_main

class FakeClient:
    def __init__(self, forbidden=()):
        self.forbidden = set(forbidden)
    def get(self, path, params=None):
        obj = path.rsplit("/", 1)[-1]
        if obj in self.forbidden:
            raise HubSpotError(403, path)
        return {"results": [{"name": "email", "type": "string", "hubspotDefined": True}]}
    def search_total(self, object_type, filters=None):
        return 7

class SchemaTest(unittest.TestCase):
    def test_forbidden_object_is_recorded(self):
        out = read_objects(FakeClient(forbidden={"meetings"}), ["contacts", "meetings"])
        self.assertTrue(out["contacts"]["readable"])
        self.assertEqual(out["contacts"]["count"], 7)
        self.assertFalse(out["meetings"]["readable"])
        self.assertEqual(out["meetings"]["status"], 403)

    def test_candidates_match_segment_vocabulary(self):
        props = [
            {"name": "contact_segment", "label": "Contact segment", "type": "enumeration", "options": [{"value": "buyer"}]},
            {"name": "lifecyclestage", "label": "Lifecycle Stage", "type": "enumeration", "options": [{"value": "lead"}]},
            {"name": "city", "label": "City", "type": "string"},
            {"name": "favourite_colour", "label": "Favourite colour", "type": "enumeration", "options": [{"value": "red"}]},
            {"name": "buyer_kind", "label": "Buyer profile", "type": "enumeration", "options": [{"value": "smb"}]},
        ]
        names = [p["name"] for p in discriminator_candidates(props)]
        self.assertEqual(names, ["contact_segment", "lifecyclestage", "buyer_kind"])

    def test_summary_names_unreadable_custom_objects(self):
        schema = {"objects": {"contacts": {"readable": True, "status": 200, "count": 7, "properties": []}},
                  "custom_objects": {"readable": False, "status": 403, "results": []},
                  "pipelines": {}, "owners": {"count": 0}, "association_labels": {}, "discriminators": {}}
        text = render_summary(schema, "2026-11-02")
        self.assertIn("Custom objects: not readable (403)", text)
        self.assertIn("contacts: 7 records", text)
        self.assertTrue(text.startswith("# HubSpot schema, 2026-11-02\n"))

class FakeLists:
    def __init__(self):
        self.offsets = []
    def post(self, path, body):
        self.offsets.append(body["offset"])
        if body["offset"] == 0:
            return {"lists": [{"name": "Buyers ES", "additionalProperties": {"hs_list_size": "120"}}], "hasMore": True, "offset": 1}
        return {"lists": [{"name": "Newsletter readers", "additionalProperties": {"hs_list_size": "9000"}}], "hasMore": False, "offset": 2}

class ListsAndPeopleTest(unittest.TestCase):
    def test_read_lists_follows_offset(self):
        fake = FakeLists()
        lists = read_lists(fake)
        self.assertEqual([l["name"] for l in lists], ["Buyers ES", "Newsletter readers"])
        self.assertEqual(fake.offsets, [0, 1])

    def test_summary_lists_and_people_fields(self):
        schema = {"objects": {}, "custom_objects": {"readable": True, "status": 200, "results": []},
                  "pipelines": {}, "owners": {"count": 0}, "association_labels": {}, "discriminators": {},
                  "lists": {"readable": True, "status": 200, "results": [{"name": "Buyers ES", "additionalProperties": {"hs_list_size": "120"}}]},
                  "people_fields": {"contacts": {"hs_buying_role": {"DECISION_MAKER": 4, "(empty)": 900}}}}
        text = render_summary(schema)
        self.assertIn("- Buyers ES: 120", text)
        self.assertIn("contacts.hs_buying_role: (empty) 900, DECISION_MAKER 4", text)

class FakeSearch:
    def __init__(self, bad=()):
        self.bad, self.values = set(bad), []
    def search_total(self, object_type, filters=None):
        value = filters[0].get("value")
        self.values.append(value)
        if value in self.bad:
            raise HubSpotError(400, "/crm/v3/objects/contacts/search")
        return 5

class OptionCountsTest(unittest.TestCase):
    def test_blank_option_is_skipped(self):
        fake = FakeSearch()
        prop = {"name": "preferred_plan", "options": [{"value": ""}, {"value": "Pro"}, {"value": "  "}]}
        counts = option_counts(fake, "contacts", prop)
        self.assertEqual(counts, {"Pro": 5, "(empty)": 5})
        self.assertNotIn("", fake.values)

    def test_400_on_one_option_is_recorded(self):
        fake = FakeSearch(bad={"x"})
        prop = {"name": "contact_segment", "options": [{"value": "x"}, {"value": "buyer"}]}
        counts = option_counts(fake, "contacts", prop)
        self.assertEqual(counts["x"], "error 400")
        self.assertEqual(counts["buyer"], 5)

    def test_counts_line_handles_errors(self):
        self.assertEqual(counts_line("contacts.contact_segment", {"x": "error 400", "buyer": 5, "(empty)": 9}),
                         "- contacts.contact_segment: (empty) 9, buyer 5, x error 400")

class FakeStages:
    def search_total(self, object_type, filters=None):
        f = {x["propertyName"]: x["value"] for x in filters}
        return {"p1": 10, "s1": 7, "s2": 3}.get(f.get("dealstage") or f.get("pipeline"), 0)

class PipelineCountsTest(unittest.TestCase):
    def test_counts_per_pipeline_and_stage(self):
        pipelines = {"deals": {"readable": True, "status": 200, "results": [
            {"id": "p1", "label": "New Business", "stages": [
                {"id": "s1", "label": "Closed Won", "displayOrder": 1},
                {"id": "s2", "label": "Closed Lost", "displayOrder": 2}]}]}}
        out = pipeline_counts(FakeStages(), pipelines)
        self.assertEqual(out["New Business"]["total"], 10)
        self.assertEqual(out["New Business"]["stages"], {"Closed Won": 7, "Closed Lost": 3})

    def test_summary_shows_pipeline_counts(self):
        schema = {"objects": {}, "custom_objects": {"readable": True, "status": 200, "results": []},
                  "pipelines": {"deals": {"readable": True, "status": 200, "results": [
                      {"id": "p1", "label": "New Business", "stages": [{"id": "s1", "label": "Closed Won", "displayOrder": 1}]}]}},
                  "pipeline_counts": {"New Business": {"total": 10, "stages": {"Closed Won": 7}}},
                  "owners": {"count": 0}, "association_labels": {}, "discriminators": {}}
        self.assertIn("- deals / New Business, 10 deals: Closed Won (`s1`) 7", render_summary(schema))

    def test_summary_names_stage_ids_and_field_map(self):
        """Stop 1 presents from the summary alone: each stage id beside its label, the fields the later stops read, and the
        custom contact enumerations a role field is proposed from."""
        props = {"deals": [{"name": "amount"}, {"name": "closedate"}, {"name": "closed_lost_reason"}, {"name": "closed_lost_detail"},
                           {"name": "hs_v2_date_entered_s1"}, {"name": "hs_v2_date_entered_s2"},
                           {"name": "hs_v2_date_entered_current_stage"}],
                 "contacts": [{"name": "jobtitle", "hubspotDefined": True},
                              {"name": "committee_seat", "label": "Committee seat", "type": "enumeration", "hubspotDefined": False,
                               "options": [{"value": "Seat.Finance"}, {"value": "Seat.Board"}]},
                              {"name": "favourite_colour", "label": "Favourite colour", "type": "string", "hubspotDefined": False}]}
        schema = {"objects": {k: {"readable": True, "status": 200, "count": 3, "properties": v} for k, v in props.items()},
                  "pipelines": {"deals": {"readable": True, "status": 200, "results": [
                      {"id": "p1", "label": "New Business", "stages": [{"id": "s1", "label": "Intro", "displayOrder": 0},
                                                                       {"id": "s2", "label": "Closed Won", "displayOrder": 1}]}]}},
                  "pipeline_counts": {"New Business": {"total": 10, "stages": {"Intro": 3, "Closed Won": 7}}}}
        text = render_summary(schema)
        self.assertIn("- deals / New Business, 10 deals: Intro (`s1`) 3, Closed Won (`s2`) 7", text)
        fields = text.split("## Fields the later stops read")[1].split("\n## ")[0]
        for line in ("- deals.amount: present", "- deals.closedate: present", "- deals.hs_analytics_source: absent",
                     "- deals.closed_lost_reason: present", "- deals.closed_won_reason: absent", "- deals.closed_lost_detail: present",
                     "- contacts.jobtitle: present", "- the stage history, hs_v2_date_entered_*: 2 stage fields"):
            self.assertIn(line, fields)
        custom = text.split("## Custom contact enumerations")[1]
        self.assertIn("- contacts.committee_seat (Committee seat): Seat.Finance, Seat.Board", custom)
        self.assertNotIn("favourite_colour", custom)
        none = render_summary({"objects": {"deals": {"readable": False, "status": 403, "count": None, "properties": []}}})
        self.assertIn("- deals: not readable (403)", none.split("## Fields the later stops read")[1])

class FailingStages:
    def search_total(self, object_type, filters=None):
        raise HubSpotError(500, "/crm/v3/objects/deals/search")

class PartialRunTest(unittest.TestCase):
    def test_pipeline_counts_records_error(self):
        pipelines = {"deals": {"readable": True, "status": 200, "results": [
            {"id": "p1", "label": "New Business", "stages": [{"id": "s1", "label": "Closed Won"}]}]}}
        self.assertEqual(pipeline_counts(FailingStages(), pipelines), {"New Business": {"error": 500}})

    def test_summary_of_a_partial_schema(self):
        text = render_summary({"objects": {"contacts": {"readable": True, "status": 200, "count": 7, "properties": []}}})
        self.assertIn("contacts: 7 records", text)

    def test_summary_of_an_empty_schema(self):
        self.assertIn("## Objects", render_summary({}))

class PhaseOneHubSpot:
    """A transport answering every read of phase 1: one deal pipeline, one segment field on contacts."""
    def __call__(self, method, url, body):
        path = urllib.parse.urlparse(url).path
        if path == "/crm/v3/properties/contacts":
            answer = {"results": [{"name": "contact_segment", "label": "Contact segment", "type": "enumeration",
                                   "options": [{"value": "buyer"}]}]}
        elif path.startswith("/crm/v3/properties/"):
            answer = {"results": [{"name": "name", "type": "string", "hubspotDefined": True}]}
        elif path.endswith("/search") and "/objects/" in path:
            answer = {"total": 3, "results": []}
        elif path == "/crm/v3/pipelines/deals":
            answer = {"results": [{"id": "pn", "label": "New Business", "stages": [{"id": "s1", "label": "Closed Won", "displayOrder": 0}]}]}
        elif path == "/crm/v3/lists/search":
            answer = {"lists": [], "hasMore": False}
        else:
            answer = {"results": []}
        return 200, {}, json.dumps(answer).encode()

class PhaseOneScopeTest(unittest.TestCase):
    def test_phase_1_runs_on_a_scope_without_pipelines(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "scope.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"crm": "hubspot", "snapshot_date": "2026-11-02", "data_dir": d, "token_env": "ACME_CRM_KEY"}, f)
            with self.assertRaises(ValueError):
                scope.load(path)
            s = scope.load_connection(path)
            self.assertEqual(sorted(s), ["crm", "data_dir", "keychain_service", "snapshot_date", "token_env"])
            with contextlib.redirect_stdout(io.StringIO()):
                schema_main(s, s["data_dir"], client=Client(transport=PhaseOneHubSpot(), sleep=lambda x: None, gap=0))
            with open(os.path.join(d, "schema", "schema.json"), encoding="utf-8") as f:
                out = json.load(f)
            with open(os.path.join(d, "schema", "summary.md"), encoding="utf-8") as f:
                summary = f.read()
            self.assertEqual(out["pipeline_counts"], {"New Business": {"total": 3, "stages": {"Closed Won": 3}}})
            self.assertEqual(out["discriminators"]["contacts"], {"contact_segment": {"buyer": 3, "(empty)": 3}})
            self.assertTrue(summary.startswith("# HubSpot schema, 2026-11-02\n"))

if __name__ == "__main__":
    unittest.main()
