import contextlib, io, json, os, tempfile, unittest
import scope
import baseline, crmprofile, people
from winloss import rate_table, size_band, last_stage_before_lost, per_deal, winloss
from winloss import main as winloss_main

def rec(i, **p):
    return {"id": str(i), "properties": p}

class WinLossTest(unittest.TestCase):
    def test_rate_table(self):
        deals = [("a", "won"), ("a", "lost"), ("b", "won"), (None, "won")]
        self.assertEqual(rate_table(deals), {"a": {"won": 1, "lost": 1, "win_rate": 0.5}, "b": {"won": 1, "lost": 0, "win_rate": 1.0},
                                             "(none)": {"won": 1, "lost": 0, "win_rate": 1.0}})

    def test_size_band(self):
        self.assertEqual([size_band(x) for x in (None, "5", "50", "500", "5000", "x")], ["(none)", "1-10", "11-200", "201-1000", "1000+", "(none)"])

    def test_last_stage_before_lost(self):
        labels = {"contractsent": "Quote sent", "qualifiedtobuy": "Proposal in play", "closedlost": "Closed Lost"}
        d = rec(1, hs_v2_date_entered_qualifiedtobuy="2025-01-01T00:00:00Z", hs_v2_date_entered_contractsent="2025-02-01T00:00:00Z",
                hs_v2_date_entered_closedlost="2025-03-01T00:00:00Z", hs_v2_date_entered_current_stage="2025-03-01T00:00:00Z")
        self.assertEqual(last_stage_before_lost(d, labels, {"closedlost"}), "Quote sent")
        self.assertEqual(last_stage_before_lost(rec(2, hs_v2_date_entered_closedlost="2025-03-01"), labels, {"closedlost"}), "(none recorded)")

    def test_last_stage_excludes_a_lost_stage_with_a_non_default_id(self):
        labels = {"s_quote": "Quote sent", "x99": "Gone cold", "w7": "Signed"}
        d = rec(1, hs_v2_date_entered_s_quote="2025-02-01T00:00:00Z", hs_v2_date_entered_x99="2025-03-01T00:00:00Z",
                hs_v2_date_entered_current_stage="2025-03-01T00:00:00Z")
        self.assertEqual(last_stage_before_lost(d, labels, {"x99"}), "Quote sent")
        self.assertEqual(last_stage_before_lost(d, labels), "Gone cold")
        won_then_lost = rec(2, hs_v2_date_entered_s_quote="2025-02-01T00:00:00Z", hs_v2_date_entered_w7="2025-02-15T00:00:00Z",
                            hs_v2_date_entered_x99="2025-03-01T00:00:00Z")
        self.assertEqual(last_stage_before_lost(won_then_lost, labels, {"x99"}), "Signed")

    def test_per_deal_counts_links(self):
        self.assertEqual(per_deal({"1": [{"id": "x"}, {"id": "y"}], "2": []}, ["1", "2", "3"]), {"1": 2, "2": 0, "3": 0})

STAGES = [{"id": "won", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "lost", "label": "Closed Lost", "metadata": {"isClosed": "true", "probability": "0.0"}}]
RAW = {
    "pipelines": [{"label": "New Business", "stages": STAGES}],
    "deals": [rec(1, dealstage="won", amount="900", createdate="2026-01-01", closedate="2026-02-01"),
              rec(2, dealstage="won", createdate="2026-01-05", closedate="2026-03-01"),
              rec(3, dealstage="lost", amount="not a number", createdate="2026-02-01", closedate="2026-04-01"),
              rec(4, dealstage="lost", amount="", createdate="2026-02-01", closedate="2026-04-02")],
    "contacts": [rec(20, jobtitle="Finance Director")],
    "companies": {"records": [rec(10, country="Germany", industry="Retail", numberofemployees="120")], "excluded_by_type": 0},
    "owners": [], "meetings": [],
    "assoc-deals-companies": {"1": [{"id": "10", "labels": ["Primary"]}], "3": [{"id": "10", "labels": []}]},
    "assoc-deals-contacts": {"1": [{"id": "20", "labels": []}], "2": [{"id": "20", "labels": []}]},
    "assoc-contacts-companies": {"20": [{"id": "10", "labels": []}]},
    "assoc-deals-meetings": {}, "assoc-deals-emails": {}, "assoc-deals-notes": {}, "assoc-companies-meetings": {},
    "deal_properties": [],
}
SCHEMA = {"objects": {"deals": {"properties": [{"name": "amount"}]}, "contacts": {"properties": []}, "companies": {"properties": []}}}
SCOPE = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                     "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused", "territories": ["Germany"]})

class MissingLinksTest(unittest.TestCase):
    def test_deals_without_company_contact_or_amount_are_counted(self):
        """Deal 2 has no company, deals 3 and 4 no contact, deals 2 and 4 no amount, deal 3 one that is not a number: counted, never raised."""
        w = winloss(RAW, SCOPE)
        for table in ("by_country", "by_industry", "by_company_size"):
            self.assertEqual(w[table]["(no company)"], {"won": 1, "lost": 1, "win_rate": 0.5}, table)
        self.assertEqual(w["by_industry"]["Retail"], {"won": 1, "lost": 1, "win_rate": 0.5})
        self.assertEqual(w["median_per_deal"]["contacts"], {"won": 1, "lost": 0})
        self.assertEqual(w["closed"], {"won": 2, "lost": 2})
        out, _ = people.people(RAW, SCOPE)
        self.assertEqual(out["deal_level"]["(no contact)"], {"won": 0, "lost": 2, "win_rate": 0.0})
        p = crmprofile.profile(RAW, SCHEMA, SCOPE)
        self.assertEqual(p["deals"]["without"], {"amount": 2, "closedate": 0, "company": 2, "contact": 2})
        self.assertEqual(p["deals"]["by_country"], {"Germany": 2, "(no company)": 2})
        b = baseline.baseline(RAW, SCOPE)
        self.assertEqual((b["all"]["won_amount_sum"], b["all"]["won_with_amount"]), (900, 1))
        self.assertEqual(b["Germany"]["deals"], 2)

RENAMED = [{"label": "New Business", "stages": [
    {"id": "a1", "label": "Intro", "metadata": {"isClosed": "false", "probability": "0.2"}},
    {"id": "k77", "label": "Signed", "metadata": {"isClosed": "true", "probability": "1.0"}},
    {"id": "k78", "label": "Gone cold", "metadata": {"isClosed": "true", "probability": "0.0"}}]}]


class RenamedClosedStagesTest(unittest.TestCase):
    """The closed stages carry other labels and non-default ids: wins, losses and the win rate come out of the stage metadata."""

    def setUp(self):
        self.raw = dict(RAW, pipelines=RENAMED, deals=[
            rec(1, dealstage="k77", createdate="2026-01-01", closedate="2026-02-01", hs_v2_date_entered_a1="2026-01-01T00:00:00Z"),
            rec(2, dealstage="k77", createdate="2026-01-05", closedate="2026-03-01"),
            rec(3, dealstage="k78", createdate="2026-02-01", closedate="2026-04-01", hs_v2_date_entered_a1="2026-02-01T00:00:00Z",
                hs_v2_date_entered_k78="2026-04-01T00:00:00Z"),
            rec(4, dealstage="a1", createdate="2026-02-01")])

    def test_kinds(self):
        self.assertEqual(crmprofile.closed_kinds(RENAMED), {"k77": "won", "k78": "lost"})

    def test_winloss_and_win_rate(self):
        w = winloss(self.raw, SCOPE)
        self.assertEqual(w["closed"], {"won": 2, "lost": 1})
        self.assertEqual(w["by_close_year"]["2026"], {"won": 2, "lost": 1, "win_rate": 0.67})
        self.assertEqual(w["lost_after_stage"], {"Intro": 1})

    def test_people_baseline_profile_agree(self):
        out, _ = people.people(self.raw, SCOPE)
        self.assertEqual(out["population"]["closed_deals"], {"won": 2, "lost": 1})
        b = baseline.baseline(self.raw, SCOPE)
        self.assertEqual(b["all"]["deals"], 4)
        p = crmprofile.profile(self.raw, SCHEMA, SCOPE)["deals"]["sales_pipeline"]
        self.assertEqual((p["open"], p["closed_won_without_reason"], p["closed_lost_without_reason"]), (1, 2, 1))


class NoEngagementTest(unittest.TestCase):
    def test_winloss_runs_without_engagements(self):
        """A key without the meetings, emails and notes scopes leaves none of their files: the read goes on and says what it did not read."""
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "raw"))
            os.makedirs(os.path.join(d, "schema"))
            for name in ("pipelines", "deals", "companies", "contacts", "assoc-deals-companies", "assoc-deals-contacts"):
                with open(os.path.join(d, "raw", f"{name}.json"), "w", encoding="utf-8") as f:
                    json.dump(RAW[name], f)
            with open(os.path.join(d, "schema", "schema.json"), "w", encoding="utf-8") as f:
                json.dump({"objects": {"deals": {"properties": []}}}, f)
            with contextlib.redirect_stdout(io.StringIO()):
                winloss_main(SCOPE, d)
            with open(os.path.join(d, "derived", "winloss.json"), encoding="utf-8") as f:
                w = json.load(f)
        self.assertEqual(w["closed"], {"won": 2, "lost": 2})
        self.assertEqual(w["not_read"], ["emails", "meetings", "notes"])
        self.assertEqual(w["median_per_deal"]["meetings"], {"won": None, "lost": None})
        self.assertEqual(w["median_per_deal"]["contacts"], {"won": 1, "lost": 0})
        self.assertEqual(w["deals_with_no_activity"], {"won": None, "lost": None})
        self.assertEqual(winloss(RAW, SCOPE)["not_read"], [])


class CompanyCountTest(unittest.TestCase):
    def test_winloss_counts_distinct_companies_per_row(self):
        """Each table row carries the distinct main companies behind it, and the lost deals are grouped by the reason the CRM holds."""
        raw = dict(RAW, deals=RAW["deals"][:2] + [
            rec(3, dealstage="lost", createdate="2026-02-01", closedate="2026-04-01", closed_lost_reason="Chose another vendor"),
            rec(4, dealstage="lost", createdate="2026-02-01", closedate="2026-04-02")])
        w = winloss(raw, SCOPE)
        self.assertEqual(w["by_industry"]["Retail"], {"won": 1, "lost": 1, "win_rate": 0.5})
        self.assertEqual(w["companies"]["by_industry"], {"Retail": 1, "(no company)": 0})
        self.assertEqual(w["companies"]["by_country"], {"Germany": 1, "(no company)": 0})
        self.assertEqual(w["companies"]["by_company_size"], {"11-200": 1, "(no company)": 0})
        self.assertEqual(w["companies"]["by_close_year"], {"2026": 1})
        self.assertEqual(set(w["companies"]), {"by_type", "by_source", "by_country", "by_company_size", "by_industry", "by_close_year"})
        self.assertEqual(w["lost_reasons"], {"Chose another vendor": 1, "(none)": 1})


class CorpusDatesTest(unittest.TestCase):
    def test_the_corpus_date_range_and_the_won_stage_labels(self):
        """The cohort brief states the corpus date range: the first and the last close date of the closed deals, from a key."""
        w = winloss(RAW, SCOPE)
        self.assertEqual(w["close_dates"], {"first": "2026-02-01", "last": "2026-04-02"})
        self.assertEqual(w["won_stage_labels"], ["Closed Won"])
        none = winloss(dict(RAW, deals=[rec(9, dealstage="o", createdate="2026-01-01")]), SCOPE)
        self.assertEqual(none["close_dates"], {"first": None, "last": None})


class CurrencyMedianTest(unittest.TestCase):
    def test_a_median_across_two_currencies_is_not_given(self):
        raw = dict(RAW, deal_properties=[{"name": "dealtype", "options": [{"value": "a", "label": "Offer A"}, {"value": "b", "label": "Offer B"}]}], deals=[
            rec(1, dealstage="won", dealtype="a", amount="900", deal_currency_code="EUR", createdate="2026-01-01", closedate="2026-02-01"),
            rec(2, dealstage="won", dealtype="a", amount="100", deal_currency_code="USD", createdate="2026-01-01", closedate="2026-02-01"),
            rec(3, dealstage="won", dealtype="b", amount="400", deal_currency_code="EUR", createdate="2026-01-01", closedate="2026-02-01")])
        w = winloss(raw, SCOPE)
        self.assertEqual(w["won_amount_median_by_type"], {"Offer A": None, "Offer B": 400})
        self.assertEqual(w["won_amount_currencies_by_type"], {"Offer A": {"EUR": 1, "USD": 1}, "Offer B": {"EUR": 1}})


if __name__ == "__main__":
    unittest.main()
