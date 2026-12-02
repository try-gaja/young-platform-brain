import json, os, tempfile, unittest
import scope
from hs import Client, HubSpotError
from extract import batch_read, associations, all_owners, cached, drop_excluded_companies, out_of_scope_on_deals, run

def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

class FakePost:
    def __init__(self, answer):
        self.answer, self.bodies, self.paths = answer, [], []
    def post(self, path, body):
        self.paths.append(path)
        self.bodies.append(json.loads(json.dumps(body)))
        return self.answer(path, body)

def records(path, body):
    return {"results": [{"id": i["id"], "properties": {p: (None if p == "empty" else f"{p}-{i['id']}") for p in body["properties"]}}
                        for i in body["inputs"]]}

class BatchReadTest(unittest.TestCase):
    def test_batch_read_chunks_and_strips(self):
        fake, problems = FakePost(records), {}
        out = batch_read(fake, "deals", [str(i) for i in range(250)], ["amount", "empty"], problems)
        self.assertEqual([len(b["inputs"]) for b in fake.bodies], [100, 100, 50])
        self.assertEqual(len(out), 250)
        self.assertEqual(out[0]["properties"], {"amount": "amount-0"})

    def test_batch_read_splits_properties(self):
        fake, problems = FakePost(records), {}
        props = [f"p{i}" for i in range(650)]
        out = batch_read(fake, "contacts", ["1"], props, problems)
        self.assertEqual([len(b["properties"]) for b in fake.bodies], [300, 300, 50])
        self.assertEqual(len(out), 1)
        self.assertEqual(len(out[0]["properties"]), 650)

class AssociationsTest(unittest.TestCase):
    def test_associations_follow_record_paging(self):
        def answer(path, body):
            if body["inputs"][0].get("after"):
                return {"results": [{"from": {"id": "1"}, "to": [{"toObjectId": 3, "associationTypes": []}]}]}
            return {"results": [{"from": {"id": "1"}, "to": [{"toObjectId": 2, "associationTypes": [{"label": "Primary"}, {"label": None}]}],
                                 "paging": {"next": {"after": "x"}}}]}
        fake, problems = FakePost(answer), {}
        out = associations(fake, "companies", "contacts", ["1"], problems)
        self.assertEqual(out["1"], [{"id": "2", "labels": ["Primary"]}, {"id": "3", "labels": []}])
        self.assertEqual(fake.bodies[1]["inputs"], [{"id": "1", "after": "x"}])

    def test_associations_chunk_1000(self):
        fake, problems = FakePost(lambda p, b: {"results": []}), {}
        associations(fake, "contacts", "companies", [str(i) for i in range(1500)], problems)
        self.assertEqual([len(b["inputs"]) for b in fake.bodies], [1000, 500])

    def test_associations_count_errors(self):
        answer = lambda p, b: {"results": [], "errors": [{"category": "OBJECT_NOT_FOUND"}, {"category": "OBJECT_NOT_FOUND"}]}
        fake, problems = FakePost(answer), {}
        associations(fake, "deals", "notes", ["1", "2"], problems)
        self.assertEqual(problems, {"deals-notes associations: OBJECT_NOT_FOUND": 2})

class OwnersTest(unittest.TestCase):
    def test_owners_include_archived(self):
        class FakePaged:
            def paged(self, path, params=None):
                return [{"id": "9"}] if (params or {}).get("archived") == "true" else [{"id": "1"}]
        out = all_owners(FakePaged())
        self.assertEqual(out, [{"id": "1", "archived": False}, {"id": "9", "archived": True}])

class CappedSearch:
    """A search endpoint that refuses to page past its first 10,000 results, as HubSpot's does."""
    CAP = 10000
    def __init__(self, n):
        self.ids, self.bodies = list(range(1, n + 1)), []
    def __call__(self, method, url, body):
        b = json.loads(body)
        self.bodies.append(b)
        filters = [f for g in b.get("filterGroups", []) for f in g["filters"]]
        last = max([int(f["value"]) for f in filters if f["propertyName"] == "hs_object_id" and f["operator"] == "GT"] or [0])
        matching = [i for i in self.ids if i > last]
        offset = int(b.get("after") or 0)
        if offset + b["limit"] > self.CAP:
            return 400, {}, json.dumps({"message": "search results are capped"}).encode()
        page = matching[offset:offset + b["limit"]]
        return 200, {}, json.dumps({"total": len(matching), "results": [{"id": str(i)} for i in page]}).encode()

class SearchCapTest(unittest.TestCase):
    def test_extract_pages_past_search_cap(self):
        fake = CappedSearch(10450)
        c = Client(transport=fake, sleep=lambda s: None, gap=0)
        ids = c.search_ids("contacts", [{"propertyName": "contact_segment", "operator": "EQ", "value": "buyer"}])
        self.assertEqual(len(ids), 10450)
        self.assertEqual(len(set(ids)), 10450)
        self.assertEqual((ids[0], ids[-1]), ("1", "10450"))
        self.assertEqual(len(fake.bodies), 53)
        self.assertTrue(all("after" not in b for b in fake.bodies))
        with self.assertRaises(HubSpotError) as e:
            c.search_page("contacts", {"filterGroups": [], "limit": 200, "after": "9900"})
        self.assertEqual(e.exception.status, 400)

class FakeHubSpot:
    """Three pipelines, two in scope; one company of an excluded type."""
    def __init__(self):
        self.contact_filters = []
    def search_ids(self, object_type, filters):
        if object_type == "deals":
            return {"pn": ["1"], "pr": [], "pp": ["9"]}[filters[0]["value"]]
        self.contact_filters.append(filters)
        return ["10"]
    def post(self, path, body):
        if "/associations/" in path:
            pair = path.split("/associations/")[1].split("/batch")[0]
            links = {"deals/contacts": 11, "deals/companies": 20, "contacts/companies": 21}
            to = links.get(pair)
            return {"results": [{"from": {"id": i["id"]}, "to": [{"toObjectId": to, "associationTypes": []}]}
                                for i in body["inputs"]] if to else []}
        kind = path.split("/objects/")[1].split("/")[0]
        props = {"21": {"type": "Supplier"}}
        return {"results": [{"id": i["id"], "properties": props.get(i["id"], {"name": f"{kind}-{i['id']}"})} for i in body["inputs"]]}
    def paged(self, path, params=None):
        return []

SCHEMA = {"pipelines": {"deals": {"results": [{"id": "pn", "label": "New Business"}, {"id": "pr", "label": "Renewals"},
                                              {"id": "pp", "label": "Partner Pipeline"}]}},
          "objects": {o: {"properties": [{"name": "name"}, {"name": "type"}]}
                      for o in ("deals", "contacts", "companies", "meetings", "notes", "calls", "emails", "tasks")}}
SEGMENT = "contact_segment"
SCOPE = scope.build({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                     "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused",
                     "contact_filter": [{"propertyName": SEGMENT, "operator": "EQ", "value": "buyer"}],
                     "exclude_company_types": ["Supplier"], "out_of_scope_contact_values": ["job_seeker", "press"]})
ONE_PIPELINE = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                            "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused"})

class RunTest(unittest.TestCase):
    def test_cached_step_skips_when_file_exists(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "deals.json"), "w") as f:
                f.write("[1]")
            self.assertEqual(cached(d, "deals", lambda: self.fail("recomputed")), [1])

    def test_cached_writes_and_leaves_no_tmp(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cached(d, "deals", lambda: [2]), [2])
            self.assertEqual(sorted(os.listdir(d)), ["deals.json"])

    def test_drop_excluded_company_types(self):
        companies = [{"properties": {"type": "Supplier"}}, {"properties": {}}]
        kept, dropped = drop_excluded_companies(companies, ["Supplier"])
        self.assertEqual((len(kept), dropped), (1, 1))
        self.assertEqual(drop_excluded_companies(companies, [])[1], 0)

    def test_out_of_scope_contacts_on_deals(self):
        contacts = [{"id": "1", "properties": {SEGMENT: "job_seeker"}},
                    {"id": "2", "properties": {SEGMENT: "job_seeker;buyer"}},
                    {"id": "3", "properties": {SEGMENT: "job_seeker"}}]
        self.assertEqual(out_of_scope_on_deals(contacts, {"1", "2"}, SCOPE), 1)
        self.assertEqual(out_of_scope_on_deals(contacts, {"1", "2"}, ONE_PIPELINE), 0)

    def test_run_keeps_only_the_scope(self):
        with tempfile.TemporaryDirectory() as d:
            manifest = run(FakeHubSpot(), SCHEMA, d, SCOPE)
            deals = read(os.path.join(d, "deals.json"))
            contacts = read(os.path.join(d, "contacts.json"))
            companies = read(os.path.join(d, "companies.json"))
            self.assertEqual([x["id"] for x in deals], ["1"])
            self.assertEqual(sorted(x["id"] for x in contacts), ["10", "11"])
            self.assertEqual([x["id"] for x in companies["records"]], ["20"])
            self.assertEqual(manifest["excluded_by_type"], 1)
            self.assertEqual(manifest["counts"]["deals"], 1)

    def test_run_with_one_pipeline_and_nothing_out_of_scope(self):
        with tempfile.TemporaryDirectory() as d:
            fake = FakeHubSpot()
            manifest = run(fake, SCHEMA, d, ONE_PIPELINE)
            companies = read(os.path.join(d, "companies.json"))
            self.assertEqual(fake.contact_filters, [[]])
            self.assertEqual(sorted(x["id"] for x in companies["records"]), ["20", "21"])
            self.assertEqual((manifest["excluded_by_type"], manifest["out_of_scope_contacts_on_deals"]), (0, 0))
            self.assertEqual(manifest["pipeline_ids"], {"New Business": "pn"})

class FakeWithActivity(FakeHubSpot):
    """Contact 10 is in scope: meeting 50 sits on deal 9 of an out-of-scope pipeline, meeting 51 on no deal; deal 1 has meeting 52."""
    def __init__(self, fail_kind=None, notes_error=False):
        super().__init__()
        self.fail_kind, self.notes_error = fail_kind, notes_error
    def post(self, path, body):
        if "/associations/" in path:
            pair = path.split("/associations/")[1].split("/batch")[0]
            if self.fail_kind and pair == f"deals/{self.fail_kind}":
                raise HubSpotError(403, path)
            links = {"deals/meetings": {"1": [52]}, "contacts/meetings": {"10": [50, 51]}, "meetings/deals": {"50": [9], "52": [1]}}
            if pair == "deals/notes" and self.notes_error:
                return {"results": [], "errors": [{"category": "OBJECT_NOT_FOUND"}]}
            if pair in links:
                return {"results": [{"from": {"id": i["id"]}, "to": [{"toObjectId": t, "associationTypes": []} for t in links[pair].get(i["id"], [])]}
                                    for i in body["inputs"] if links[pair].get(i["id"])]}
        return FakeHubSpot.post(self, path, body)

class ScopeFixesTest(unittest.TestCase):
    def test_meetings_only_from_the_scope(self):
        with tempfile.TemporaryDirectory() as d:
            manifest = run(FakeWithActivity(), SCHEMA, d, SCOPE)
            meetings = read(os.path.join(d, "meetings.json"))
            self.assertEqual(sorted(m["id"] for m in meetings), ["51", "52"])
            self.assertEqual(manifest["meetings"]["dropped_on_out_of_scope_deals"], 1)
            self.assertEqual(manifest["meetings"]["from_deals"], 1)

    def test_engagement_failure_is_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            manifest = run(FakeWithActivity(fail_kind="calls"), SCHEMA, d, SCOPE)
            self.assertEqual(manifest["failed_steps"], {"calls": 403})
            self.assertIn("tasks", manifest["counts"])
            self.assertIn("owners", manifest["counts"])

    def test_problems_survive_resume(self):
        with tempfile.TemporaryDirectory() as d:
            run(FakeWithActivity(notes_error=True), SCHEMA, d, SCOPE)
            os.remove(os.path.join(d, "owners.json"))
            manifest = run(FakeWithActivity(), SCHEMA, d, SCOPE)
            self.assertEqual(manifest["problems"], {"deals-notes associations: OBJECT_NOT_FOUND": 1})

    def test_missing_pipeline_stops(self):
        schema = dict(SCHEMA, pipelines={"deals": {"results": [{"id": "pn", "label": "New Business"}]}})
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                run(FakeHubSpot(), schema, d, SCOPE)

    def test_manifest_names_matched_pipelines(self):
        with tempfile.TemporaryDirectory() as d:
            manifest = run(FakeHubSpot(), SCHEMA, d, SCOPE)
            self.assertEqual(manifest["pipeline_ids"], {"New Business": "pn", "Renewals": "pr"})
            self.assertFalse(os.path.exists(os.path.join(d, "manifest.json.tmp")))

if __name__ == "__main__":
    unittest.main()
