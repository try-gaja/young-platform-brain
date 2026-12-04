import json, os, tempfile, unittest
import datetime
import scope
from baseline import baseline, load, meeting_country, monthly, quartiles, win_rate_by_year, cohorts, pipeline_owners, bulk_closed, cycle_values, keep_in_b

def rec(i, **p):
    return {"id": str(i), "properties": p}

SCOPE = scope.build({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                     "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused",
                     "own_domains": ["acme-tools.example"], "territories": ["Spain"]})

class BaselineTest(unittest.TestCase):
    def test_meeting_country_deal_first_then_company(self):
        deal_country = {"1": "Spain"}
        meeting_deals = {"m1": ["1"], "m2": []}
        meeting_companies = {"m2": ["c1"], "m3": []}
        companies = {"c1": rec("c1", country="Germany")}
        self.assertEqual(meeting_country("m1", meeting_deals, meeting_companies, deal_country, companies), "Spain")
        self.assertEqual(meeting_country("m2", meeting_deals, meeting_companies, deal_country, companies), "Germany")
        self.assertIsNone(meeting_country("m3", meeting_deals, meeting_companies, deal_country, companies))

    def test_monthly_drops_canceled_and_no_show(self):
        ms = [rec(1, hs_meeting_start_time="2026-01-05T10:00:00Z"), rec(2, hs_meeting_start_time="2026-01-20T10:00:00Z", hs_meeting_outcome="CANCELED"),
              rec(3, hs_meeting_start_time="2026-02-01T10:00:00Z", hs_meeting_outcome="NO_SHOW"), rec(4, hs_timestamp="2026-02-03T10:00:00Z")]
        self.assertEqual(monthly(ms, ["2026-01", "2026-02"]), {"2026-01": 1, "2026-02": 1})

    def test_quartiles(self):
        values = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
        self.assertEqual(quartiles(values), {"n": 10, "p25": 33, "median": 55, "p75": 78})
        self.assertEqual(quartiles([10, 20, 30, 40, 50]), {"n": 5, "median": 30})
        self.assertEqual(quartiles([]), {"n": 0, "p25": None, "median": None, "p75": None})

    def test_quartiles_round_half_up(self):
        self.assertEqual(quartiles([54, 55])["median"], 55)
        self.assertEqual(quartiles([52, 53])["median"], 53)

    def test_win_rate_by_close_year(self):
        deals = [rec(1, outcome="won", closedate="2025-03-01"), rec(2, outcome="lost", closedate="2025-05-01"),
                 rec(3, outcome="won", closedate="2026-01-01"), rec(4, outcome="open")]
        self.assertEqual(win_rate_by_year(deals, lambda d: d["properties"]["outcome"]),
                         {"2025": {"won": 1, "lost": 1, "win_rate": 0.5}, "2026": {"won": 1, "lost": 0, "win_rate": 1.0}})

    def test_cohorts_by_creation_year(self):
        deals = [rec(1, outcome="won", createdate="2024-01-01"), rec(2, outcome="open", createdate="2024-02-01"),
                 rec(3, outcome="lost", createdate="2025-01-01")]
        self.assertEqual(cohorts(deals, lambda d: d["properties"]["outcome"]),
                         {"2024": {"created": 2, "won": 1, "lost": 0, "open": 1}, "2025": {"created": 1, "won": 0, "lost": 1, "open": 0}})

    def test_monthly_cuts_at_today(self):
        ms = [rec(1, hs_meeting_start_time="2026-10-10T10:00:00Z"), rec(2, hs_meeting_start_time="2026-10-20T10:00:00Z")]
        self.assertEqual(monthly(ms, ["2026-10"], datetime.date(2026, 10, 16)), {"2026-10": 1})

    def test_pipeline_owners_are_every_owner_of_a_deal_active_or_archived(self):
        owners = [{"id": 1}, {"id": 2, "archived": True}, {"id": 3, "archived": True}, {"id": 4}]
        deals = [rec(7, hubspot_owner_id="1"), rec(8, hubspot_owner_id="1"), rec(9, hubspot_owner_id="2"),
                 rec(10, hubspot_owner_id="99"), rec(11)]
        self.assertEqual(pipeline_owners(owners, deals), {"1", "2"})
        self.assertEqual(pipeline_owners(owners, []), set())

    def test_bulk_closed_same_day_batches(self):
        deals = [rec(i, closedate="2026-09-21T10:00:00Z") for i in range(5)] + [rec(9, closedate="2026-01-01T10:00:00Z")]
        self.assertEqual(bulk_closed(deals, 5), {"0", "1", "2", "3", "4"})

    def test_cycle_values_drop_negative_and_bulk(self):
        deals = [rec(1, createdate="2026-01-10", closedate="2026-01-01"), rec(2, createdate="2026-01-01", closedate="2026-01-31"),
                 rec(3, createdate="2025-01-01", closedate="2026-01-01")]
        self.assertEqual(cycle_values(deals, {"3"}), [30])

    def test_b_drops_skipped_activity_types_and_own_company(self):
        own = {"c1"}
        mc = {"m2": ["c1"]}
        self.assertTrue(keep_in_b(rec("m1"), mc, own))
        self.assertFalse(keep_in_b(rec("m2"), mc, own))
        self.assertFalse(keep_in_b(rec("m3", hs_activity_type="Internal Review Meeting"), mc, own, ("Internal Review",)))
        self.assertTrue(keep_in_b(rec("m3", hs_activity_type="Internal Review Meeting"), mc, own))

    def test_bulk_found_on_the_whole_pipeline(self):
        stages = [{"id": "w", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "l", "label": "Closed Lost", "metadata": {"isClosed": "true", "probability": "0.0"}}]
        deals = [rec(i, dealstage="l", createdate="2025-01-01", closedate="2026-09-21") for i in range(5)]
        raw = {"pipelines": [{"label": "New Business", "stages": stages}], "deals": deals, "owners": [], "meetings": [],
               "companies": {"records": [rec("c", country="Spain")]},
               "assoc-deals-companies": {"0": [{"id": "c", "labels": ["Primary"]}], "1": [{"id": "c", "labels": ["Primary"]}]},
               "assoc-deals-meetings": {}, "assoc-companies-meetings": {}}
        b = baseline(raw, SCOPE)
        self.assertEqual(b["Spain"]["cycle_days"]["lost_all_time"]["n"], 0)
        self.assertEqual(b["Spain"]["cycle_days"]["left_out_bulk_closed"], 2)
        self.assertEqual(b["territories"], ["Spain"])
        self.assertEqual(b["Spain"]["deals_without_country"], 3)

    def test_meetings_series_are_deal_and_client_company(self):
        stages = [{"id": "o", "label": "Meeting Set"}]
        raw = {"pipelines": [{"label": "New Business", "stages": stages}], "deals": [rec(1, dealstage="o", createdate="2026-01-01")],
               "owners": [], "companies": {"records": [rec("c", country="Spain"), rec("own", domain="acme-tools.example")]},
               "meetings": [rec("m1", hs_meeting_start_time="2026-01-05T10:00:00Z"), rec("m2", hs_meeting_start_time="2026-01-06T10:00:00Z"),
                            rec("m3", hs_meeting_start_time="2026-01-07T10:00:00Z")],
               "assoc-deals-companies": {"1": [{"id": "c", "labels": ["Primary"]}]},
               "assoc-deals-meetings": {"1": [{"id": "m1", "labels": []}]},
               "assoc-companies-meetings": {"c": [{"id": "m2", "labels": []}], "own": [{"id": "m3", "labels": []}]}}
        b = baseline(raw, SCOPE)
        m = b["meetings"]
        self.assertEqual(m["minimum_on_sales_deals / all"]["per_month"]["2026-01"], 1)
        self.assertEqual(m["maximum_on_deals_or_client_companies / all"]["per_month"]["2026-01"], 2)
        self.assertEqual(m["maximum_on_deals_or_client_companies / Spain"]["per_month"]["2026-01"], 2)
        self.assertNotIn("B_owned_by_sales_team / all", m)
        self.assertEqual(b["own_company_records"], 1)
        self.assertEqual(list(m["minimum_on_sales_deals / all"]["per_month"])[-1], "2026-10")
        self.assertTrue(b["meetings_read"])
        self.assertEqual(m["minimum_on_sales_deals / all"]["average_12_months"], 0.1, "one meeting over twelve months is a mean of 0.1, the median month is 0")
        self.assertNotIn("median_12_months", m["minimum_on_sales_deals / all"])

    def test_baseline_runs_without_meetings(self):
        """A key without the meetings scope leaves no meeting file in raw/: every number that needs none still comes out."""
        stages = [{"id": "w", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "o", "label": "Meeting Set"}]
        files = {"pipelines": [{"label": "New Business", "stages": stages}],
                 "deals": [rec(1, dealstage="w", createdate="2026-01-01", closedate="2026-03-01", amount="400"),
                           rec(2, dealstage="o", createdate="2026-02-01")],
                 "companies": {"records": [rec("c", country="Spain")]}, "owners": [],
                 "assoc-deals-companies": {"1": [{"id": "c", "labels": ["Primary"]}]}}
        with tempfile.TemporaryDirectory() as d:
            for name, data in files.items():
                with open(os.path.join(d, f"{name}.json"), "w", encoding="utf-8") as f:
                    json.dump(data, f)
            b = baseline(load(d), SCOPE)
        self.assertFalse(b["meetings_read"])
        self.assertEqual(b["meetings"], {})
        self.assertEqual((b["all"]["deals"], b["all"]["open_pipeline"]["deals"], b["all"]["won_amount_sum"]), (2, 1, 400))
        self.assertEqual(b["Spain"]["deals"], 1)

class CurrencyTest(unittest.TestCase):
    STAGES = [{"id": "w", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "o", "label": "Meeting Set"}]

    def raw(self, *deals):
        return {"pipelines": [{"label": "New Business", "stages": self.STAGES}], "deals": list(deals),
                "companies": {"records": []}, "owners": [], "assoc-deals-companies": {}}

    def test_amounts_in_two_currencies_give_no_total(self):
        b = baseline(self.raw(rec(1, dealstage="o", createdate="2026-01-01", amount="1000", deal_currency_code="EUR"),
                              rec(2, dealstage="o", createdate="2026-01-01", amount="500", deal_currency_code="USD"),
                              rec(3, dealstage="w", createdate="2026-01-01", closedate="2026-02-01", amount="700", deal_currency_code="EUR"),
                              rec(4, dealstage="w", createdate="2026-01-01", closedate="2026-02-01", amount="300", deal_currency_code="GBP")), SCOPE)
        o = b["all"]["open_pipeline"]
        self.assertEqual((o["amount_sum"], o["currencies"]), (None, {"EUR": 1, "USD": 1}))
        self.assertEqual((b["all"]["won_amount_sum"], b["all"]["won_currencies"]), (None, {"EUR": 1, "GBP": 1}))

    def test_one_currency_is_summed_and_named(self):
        b = baseline(self.raw(rec(1, dealstage="o", createdate="2026-01-01", amount="1000", deal_currency_code="EUR"),
                              rec(2, dealstage="o", createdate="2026-01-01", amount="500", deal_currency_code="EUR"),
                              rec(3, dealstage="o", createdate="2026-01-01", deal_currency_code="USD")), SCOPE)
        o = b["all"]["open_pipeline"]
        self.assertEqual((o["amount_sum"], o["currencies"]), (1500, {"EUR": 2}))
        b = baseline(self.raw(rec(1, dealstage="o", createdate="2026-01-01", amount="1000")), SCOPE)
        self.assertEqual((b["all"]["open_pipeline"]["amount_sum"], b["all"]["open_pipeline"]["currencies"]), (1000, {"(none)": 1}))


class MeanRoundingTest(unittest.TestCase):
    def test_the_monthly_mean_rounds_half_up_to_one_decimal(self):
        """15 meetings over twelve months is 1.25 a month: 1.3, where round() gives 1.2."""
        stages = [{"id": "o", "label": "Meeting Set"}]
        meetings = [rec(f"m{i}", hs_meeting_start_time=f"2026-0{1 + i % 9}-05T10:00:00Z") for i in range(15)]
        raw = {"pipelines": [{"label": "New Business", "stages": stages}], "deals": [rec(1, dealstage="o", createdate="2025-01-01")],
               "companies": {"records": []}, "owners": [], "assoc-deals-companies": {}, "meetings": meetings,
               "assoc-deals-meetings": {"1": [{"id": m["id"], "labels": []} for m in meetings]}, "assoc-companies-meetings": {}}
        b = baseline(raw, SCOPE)
        self.assertEqual(sum(b["meetings"]["minimum_on_sales_deals / all"]["per_month"].values()), 15)
        self.assertEqual(b["meetings"]["minimum_on_sales_deals / all"]["average_12_months"], 1.3)


if __name__ == "__main__":
    unittest.main()
