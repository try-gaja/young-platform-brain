import datetime, unittest
import scope
from crmprofile import object_fill, fill, enum_counts, norm_domain, duplicates, stage_labels, deal_country, is_stale, profile, render

def rec(i, **props):
    return {"id": str(i), "properties": props}

class MeasuresTest(unittest.TestCase):
    def test_fill_ignores_blank(self):
        out = fill([rec(1, a="x", b="  "), rec(2, a="y", c="[]")])
        self.assertEqual(out, {"a": 2})

    def test_enum_counts_use_labels(self):
        prop = {"name": "dealtype", "options": [{"value": "starter-pack", "label": "Starter Pack"}]}
        out = enum_counts([rec(1, dealtype="starter-pack"), rec(2, dealtype="odd"), rec(3)], prop)
        self.assertEqual(out, {"Starter Pack": 1, "odd": 1, "(empty)": 1})

    def test_duplicate_domains_normalised(self):
        self.assertEqual(norm_domain("https://WWW.Acme.com/about"), "acme.com")
        groups = duplicates([rec(1, domain="acme.com"), rec(2, domain="www.acme.com"), rec(3, domain="other.io"), rec(4)],
                            lambda r: norm_domain(r["properties"].get("domain", "")))
        self.assertEqual(groups, [["1", "2"]])

    def test_unknown_stage_kept(self):
        labels = stage_labels([{"label": "New Business", "stages": [{"id": "s1", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}]}])
        self.assertEqual(labels["s1"], ("New Business", "Closed Won"))
        self.assertEqual(labels.get("zz", ("?", "zz")), ("?", "zz"))

    def test_deal_country_prefers_primary(self):
        companies = {"10": rec(10, country="Spain"), "11": rec(11, country="Germany"), "12": rec(12)}
        links = {"1": [{"id": "10", "labels": []}, {"id": "11", "labels": ["Primary"]}],
                 "2": [{"id": "12", "labels": ["Primary"]}, {"id": "10", "labels": []}],
                 "3": []}
        self.assertEqual(deal_country(rec(1), links, companies), "Germany")
        self.assertEqual(deal_country(rec(2), links, companies), "Spain")
        self.assertIsNone(deal_country(rec(3), links, companies))

    def test_is_stale(self):
        today = datetime.date(2026, 10, 16)
        old = rec(1, dealstage="s9", notes_last_updated="2026-06-01T10:00:00Z", hs_lastmodifieddate="2026-10-15T10:00:00Z")
        fresh = rec(2, dealstage="s9", notes_last_updated="2026-10-01T10:00:00Z")
        closed = rec(3, dealstage="won", notes_last_updated="2025-01-01T10:00:00Z")
        silent_old = rec(4, dealstage="s9", createdate="2025-01-01T10:00:00Z")
        silent_new = rec(5, dealstage="s9", createdate="2026-10-01T10:00:00Z")
        self.assertTrue(is_stale(old, {"won"}, today))
        self.assertFalse(is_stale(fresh, {"won"}, today))
        self.assertFalse(is_stale(closed, {"won"}, today))
        self.assertTrue(is_stale(silent_old, {"won"}, today))
        self.assertFalse(is_stale(silent_new, {"won"}, today))

RAW = {
    "pipelines": [{"label": "New Business", "stages": [{"id": "won", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "lost", "label": "Closed Lost", "metadata": {"isClosed": "true", "probability": "0.0"}},
                                                       {"id": "meet", "label": "Meeting Set"}]}],
    "deals": [rec(4, dealstage="lost", amount="0", createdate="2024-06-01T00:00:00Z"),
              rec(1, dealstage="won", amount="5000", dealtype="starter-pack", createdate="2025-03-01T00:00:00Z", hubspot_owner_id="7"),
              rec(2, dealstage="meet", createdate="2026-01-01T00:00:00Z", notes_last_updated="2026-01-02T00:00:00Z"),
              rec(3, dealstage="lost", createdate="2024-05-01T00:00:00Z", closed_lost_detail_notes="price")],
    "assoc-deals-companies": {"1": [{"id": "10", "labels": ["Primary"]}], "2": [], "3": [{"id": "10", "labels": []}], "4": [{"id": "10", "labels": []}]},
    "assoc-deals-contacts": {"1": [{"id": "20", "labels": []}], "2": [], "3": [], "4": [{"id": "20", "labels": []}]},
    "assoc-contacts-companies": {"20": [{"id": "10", "labels": []}], "21": [], "22": [{"id": "10", "labels": []}]},
    "contacts": [rec(20, email="a@acme.com", jobtitle="HR", firstname="Pat", lastname="Doe"), rec(21, email="A@acme.com "),
                 rec(22, email="pat.doe@acme.com", firstname="pat ", lastname="DOE")],
    "companies": {"records": [rec(10, domain="acme.com", country="Spain", name="Acme S.p.A."), rec(11, domain="www.acme.com", name="ACME spa"),
                              rec(12, domain="acme-group.com", name="Other", hs_additional_domains="beta.io"), rec(13, domain="beta.io", name="Beta")],
                  "excluded_by_type": 0},
    "owners": [{"id": "7", "firstName": "Lee", "lastName": "B", "archived": False}],
}
PROFILE_SCHEMA = {"objects": {
    "deals": {"properties": [{"name": "dealtype", "type": "enumeration", "options": [{"value": "starter-pack", "label": "Starter Pack"}]},
                             {"name": "amount", "type": "number"}]},
    "contacts": {"properties": [{"name": "jobtitle", "type": "string", "label": "Job title"}, {"name": "buying_committee_role", "type": "string", "label": "Committee role"}]},
    "companies": {"properties": [{"name": "country", "type": "string"}]}}}
SCOPE = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                     "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused"})

class ProfileTest(unittest.TestCase):
    def test_profile_of_a_small_snapshot(self):
        p = profile(RAW, PROFILE_SCHEMA, SCOPE)
        d = p["deals"]
        self.assertEqual(d["by_stage"], {"New Business / Closed Won": 1, "New Business / Meeting Set": 1, "New Business / Closed Lost": 2})
        self.assertEqual(d["without"], {"amount": 3, "closedate": 4, "company": 1, "contact": 2})
        self.assertEqual(d["key_fields"]["amount"], 1)
        self.assertEqual(d["by_country"], {"Spain": 3, "(no company)": 1})
        self.assertEqual((d["closed_won_without_reason"], d["closed_lost_without_reason"]), (1, 2))
        self.assertEqual(p["contacts"]["duplicate_name_company"], [["20", "22"]])
        self.assertEqual(p["companies"]["duplicate_names"], [["10", "11"]])
        self.assertEqual(p["companies"]["additional_domain_matches"], 1)
        self.assertEqual(d["stale_open"], 1)
        self.assertEqual(d["open_past_closedate"], 0)
        self.assertEqual(d["by_type"], {"Starter Pack": 1, "(empty)": 3})
        self.assertEqual(d["by_owner"], {"Lee B": 1, "(none)": 3})
        self.assertEqual(p["contacts"]["duplicate_emails"], [["20", "21"]])
        self.assertEqual(p["contacts"]["without_company"], 1)
        self.assertEqual(p["companies"]["duplicate_domains"], [["10", "11"]])
        self.assertEqual(p["today"], "2026-10-16")
        self.assertIn("New Business / Closed Won: 1", render(p))

    def test_the_sales_pipeline_counts_apart_from_every_pipeline(self):
        raw = dict(RAW, pipelines=RAW["pipelines"] + [{"label": "Renewals", "stages": [{"id": "rwon", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "ropen", "label": "Renewal due"}]}],
                   deals=RAW["deals"] + [rec(5, dealstage="rwon", createdate="2025-01-01T00:00:00Z"),
                                         rec(6, dealstage="ropen", createdate="2025-01-01T00:00:00Z", closedate="2025-02-01T00:00:00Z")])
        d = profile(raw, PROFILE_SCHEMA, SCOPE)["deals"]
        self.assertEqual((d["closed_won_without_reason"], d["stale_open"], d["open_past_closedate"]), (2, 2, 1))
        self.assertEqual(d["sales_pipeline"], {"deals": 4, "open": 1, "stale_open": 1, "open_past_closedate": 0, "open_without_closedate": 1,
                                               "closed_won_without_reason": 1, "closed_lost_without_reason": 2,
                                               "by_country": {"Spain": 3, "(no company)": 1}})
        self.assertEqual(d["by_country"], {"Spain": 3, "(no company)": 3})

    def test_contact_field_labels_come_from_the_schema(self):
        s = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                         "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused", "role_field": "buying_committee_role"})
        c = profile(RAW, PROFILE_SCHEMA, s)["contacts"]
        self.assertEqual(c["field_labels"], {"jobtitle": "Job title", "buying_committee_role": "Committee role"})
        self.assertIn("hs_buying_role", c["key_fields"])

    def test_custom_reason_fields_are_read_from_the_schema(self):
        schema = {"objects": dict(PROFILE_SCHEMA["objects"], deals={"properties": PROFILE_SCHEMA["objects"]["deals"]["properties"]
                                                                    + [{"name": "closed_lost_detail_notes", "type": "string"}]})}
        p = profile(RAW, schema, SCOPE)
        self.assertEqual(p["deals"]["closed_lost_without_reason"], 1)

    def test_role_field_joins_the_contact_key_fields(self):
        s = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                         "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused", "role_field": "buying_committee_role"})
        self.assertIn("buying_committee_role", profile(RAW, PROFILE_SCHEMA, s)["contacts"]["key_fields"])
        self.assertNotIn("buying_committee_role", profile(RAW, PROFILE_SCHEMA, SCOPE)["contacts"]["key_fields"])


    def test_pct_rounds_half_up(self):
        """The profile summary rounds a half up, as the report does: 5 of 40 is 13%, never the even neighbour."""
        from crmprofile import pct
        self.assertEqual(pct(5, 40), "5 (13%)")
        self.assertEqual(pct(1, 8), "1 (13%)")
        self.assertEqual(pct(0, 0), "0 (0%)")

    def test_a_contact_whose_only_company_is_excluded_has_no_company_in_scope(self):
        """Section 1 and section 2 read one rule: a link to a company excluded by type is no company in the scope of the audit."""
        raw = dict(RAW, contacts=RAW["contacts"] + [rec(23, email="z@excluded.example")],
                   **{"assoc-contacts-companies": dict(RAW["assoc-contacts-companies"], **{"23": [{"id": "99", "labels": []}]})})
        self.assertEqual(profile(raw, PROFILE_SCHEMA, SCOPE)["contacts"]["without_company"], 2)

class CustomFieldTest(unittest.TestCase):
    def test_never_filled_counts_custom_properties_only(self):
        """HubSpot ships hundreds of internal deal properties nobody fills: the empty-field count reads the custom ones alone."""
        schema = {"objects": {"deals": {"properties": [{"name": "amount", "hubspotDefined": True}, {"name": "hs_internal_x", "hubspotDefined": True},
                                                       {"name": "team_tier", "hubspotDefined": False}, {"name": "team_region"}]},
                              "contacts": {"properties": []}, "companies": {"properties": []}}}
        f = object_fill([rec(1, amount="10", team_tier="A")], schema, "deals")
        self.assertEqual((f["custom_properties"], f["custom_never_filled"], f["custom_filled_on_any"]), (2, 1, 1))


if __name__ == "__main__":
    unittest.main()
