import unittest
import scope
import tables

def rec(i, **p):
    return {"id": str(i), "properties": p}

def link(*ids, primary=True):
    return [{"id": str(i), "labels": ["Primary"] if primary else []} for i in ids]

PIPE = [{"label": "New Business", "stages": [
    {"id": "s3", "label": "Quote", "displayOrder": 2, "metadata": {"probability": "0.8"}},
    {"id": "s1", "label": "Meeting", "displayOrder": 0, "metadata": {"probability": "0.1"}},
    {"id": "s2", "label": "Proposal", "displayOrder": 1, "metadata": {"probability": "0.5"}},
    {"id": "won", "label": "Closed Won", "displayOrder": 3, "metadata": {"isClosed": "true", "probability": "1.0"}},
    {"id": "lost", "label": "Closed Lost", "displayOrder": 4, "metadata": {"isClosed": "true", "probability": "0.0"}}]},
    {"label": "Renewals", "stages": [{"id": "r1", "label": "Closed Won", "displayOrder": 0, "metadata": {"isClosed": "true", "probability": "1.0"}}]}]
DEAL_PROPS = [{"name": "dealtype", "options": [{"value": "a", "label": "Offer A"}, {"value": "b", "label": "Offer B"}]}]
SCOPE = scope.build({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                     "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused"})

def raw(deals, companies=(), contacts=(), dc=None, dct=None, pipes=PIPE):
    return {"pipelines": pipes, "deals": list(deals), "contacts": list(contacts),
            "companies": {"records": list(companies), "excluded_by_type": 0},
            "assoc-deals-companies": dc or {}, "assoc-deals-contacts": dct or {}, "deal_properties": DEAL_PROPS}

def history(**entered):
    return {f"hs_v2_date_entered_{k}": v for k, v in entered.items()}

COMPANIES = [rec(10, industry="RETAIL", numberofemployees="120", country="Spain"),
             rec(11, industry="BANKING", numberofemployees="5", country="Germany")]
CONTACTS = [rec(20, jobtitle="Finance Director"), rec(21, jobtitle="Chief Executive Officer"), rec(22, jobtitle="Head of Data")]

class TablesTest(unittest.TestCase):
    def test_counts_a_deal_once_per_value(self):
        """Deal 1 has two finance contacts and one data contact: once under each function, not once per contact."""
        deals = [rec(1, dealstage="won", dealtype="a", createdate="2026-01-01", closedate="2026-02-01"),
                 rec(2, dealstage="lost", dealtype="a", createdate="2026-01-01", closedate="2026-03-01")]
        t = tables.build(raw(deals, COMPANIES, CONTACTS + [rec(23, jobtitle="Finance Manager")],
                             dc={"1": link(10), "2": link(10)},
                             dct={"1": link(20, 23, 22, primary=False), "2": link(21, primary=False)}), SCOPE)
        self.assertEqual(t["by_function"]["Finance"], {"won": 1, "lost": 0})
        self.assertEqual(t["by_function"]["Data, AI and Digital"], {"won": 1, "lost": 0})
        self.assertEqual(t["by_function"]["General management"], {"won": 0, "lost": 1})
        self.assertEqual(t["by_offer"], {"Offer A": {"won": 1, "lost": 1}})
        self.assertEqual(t["by_industry"], {"RETAIL": {"won": 1, "lost": 1}})
        self.assertEqual(t["by_size_band"], {"11-200": {"won": 1, "lost": 1}})
        self.assertEqual(t["contacts_per_deal"], {"3+": {"won": 1, "lost": 0}, "1": {"won": 0, "lost": 1}})
        self.assertEqual(t["by_level"]["Director or Head"], {"won": 1, "lost": 0})
        self.assertEqual(t["size_by_offer"], {"11-200 Offer A": {"won": 1, "lost": 1}})

    def test_closed_stages_renamed_with_other_ids_still_count(self):
        pipes = [{"label": "New Business", "stages": [
            {"id": "a1", "label": "Intro", "displayOrder": 0, "metadata": {"isClosed": "false", "probability": "0.2"}},
            {"id": "k77", "label": "Signed", "displayOrder": 1, "metadata": {"isClosed": "true", "probability": "1.0"}},
            {"id": "k78", "label": "Gone cold", "displayOrder": 2, "metadata": {"isClosed": "true", "probability": "0.0"}}]}]
        deals = [rec(1, dealstage="k77", dealtype="a", createdate="2026-01-01", closedate="2026-02-01", **history(a1="2026-01-01T00:00:00Z", k77="2026-01-20T00:00:00Z")),
                 rec(2, dealstage="k78", dealtype="a", createdate="2026-01-01", closedate="2026-03-01", **history(a1="2026-01-01T00:00:00Z", k78="2026-02-20T00:00:00Z")),
                 rec(3, dealstage="a1", createdate="2026-01-01", **history(a1="2026-01-01T00:00:00Z"))]
        t = tables.build(raw(deals, pipes=pipes), SCOPE)
        st = {s["id"]: s for s in t["stages"]}
        self.assertEqual((st["a1"]["won"], st["a1"]["lost"], st["a1"]["measured_win_rate"]), (1, 1, 0.5))
        self.assertEqual(t["by_offer"], {"Offer A": {"won": 1, "lost": 1}})
        self.assertEqual(sorted(k for v in t["last_stage_by_band"].values() for k in v), ["Intro"])

    def test_stage_measured_win_rate(self):
        """Stage order from displayOrder; open deals count in entered and now; the rate reads closed deals only."""
        deals = [rec(1, dealstage="won", **history(s1="2026-01-01T00:00:00Z", s2="2026-01-11T00:00:00Z", won="2026-01-21T00:00:00Z")),
                 rec(2, dealstage="lost", **history(s1="2026-01-01T00:00:00Z", s2="2026-01-21T00:00:00Z", lost="2026-02-01T00:00:00Z")),
                 rec(3, dealstage="lost", **history(s1="2026-01-01T00:00:00Z", lost="2026-01-02T00:00:00Z")),
                 rec(4, dealstage="s2", **history(s1="2026-03-01T00:00:00Z", s2="2026-03-05T00:00:00Z")),
                 rec(5, dealstage="s1", **history(s1="2026-03-01T00:00:00Z")),
                 rec(6, dealstage="r1", **history(s1="2026-03-01T00:00:00Z"))]
        t = tables.build(raw(deals), SCOPE)
        st = {s["id"]: s for s in t["stages"]}
        self.assertEqual([s["id"] for s in t["stages"]], ["s1", "s2", "s3", "won", "lost"])
        self.assertEqual(st["s2"]["probability"], 0.5)
        self.assertEqual((st["s1"]["entered"], st["s1"]["now"]), (5, 1))
        self.assertEqual((st["s2"]["entered"], st["s2"]["now"]), (3, 1))
        self.assertEqual(st["s1"]["measured_win_rate"], 0.33)
        self.assertEqual(st["s2"]["measured_win_rate"], 0.5)
        self.assertIsNone(st["s3"]["measured_win_rate"])
        self.assertEqual(st["s1"]["median_days"], 7)  # days in stage 10, 20, 1, 4 (deal 5 is still there, not counted)
        self.assertEqual(st["s2"]["median_days"], 11)  # 10 and 11, the median 10.5 rounds half up

    def test_tables_flag_small_corpus(self):
        def closed(n):
            return [rec(i, dealstage="won" if i % 2 else "lost", createdate="2026-01-01", closedate="2026-02-0%d" % (i % 9 + 1)) for i in range(n)]
        self.assertTrue(tables.build(raw(closed(9)), SCOPE)["small_corpus"])
        self.assertFalse(tables.build(raw(closed(10)), SCOPE)["small_corpus"])

    def test_no_company_counted_not_raised(self):
        deals = [rec(1, dealstage="won", createdate="2026-01-01", closedate="2026-02-01"),
                 rec(2, dealstage="lost", amount="", createdate="2026-01-01", closedate="2026-02-01"),
                 rec(3, dealstage="lost", amount="n/a", dealtype="b")]
        t = tables.build(raw(deals), SCOPE)
        nc = {"won": 1, "lost": 2}
        for table in ("by_industry", "by_size_band", "by_country"):
            self.assertEqual(t[table], {"(no company)": nc}, table)
        self.assertEqual(t["by_level"], {"(no contact)": nc})
        self.assertEqual(t["by_function"], {"(no contact)": nc})
        self.assertEqual(t["contacts_per_deal"], {"(no contact)": nc})
        self.assertEqual(t["by_offer"], {"(none)": {"won": 1, "lost": 1}, "Offer B": {"won": 0, "lost": 1}})
        self.assertEqual(t["repeat_companies"], {})
        self.assertEqual(t["stages"][0]["entered"], 0)

    def test_no_stage_history_reads_none(self):
        deals = [rec(1, dealstage="lost", createdate="2026-01-01", closedate="2026-02-01")]
        t = tables.build(raw(deals, COMPANIES, dc={"1": link(10)}), SCOPE)
        self.assertTrue(all(s["median_days"] is None and s["entered"] == 0 for s in t["stages"]))
        self.assertEqual(t["last_stage_by_band"], {"11-200": {"(none recorded)": 1}})

    def test_repeat_companies_and_cycle(self):
        deals = [rec(1, dealstage="lost", dealtype="b", createdate="2026-01-01", closedate="2026-01-11"),
                 rec(2, dealstage="won", dealtype="a", createdate="2026-03-01", closedate="2026-03-31"),
                 rec(3, dealstage="won", dealtype="a", createdate="2026-02-01", closedate="2026-02-06"),
                 rec(4, dealstage="s1", createdate="2026-02-01")]
        t = tables.build(raw(deals, COMPANIES, dc={"1": link(11), "2": link(11), "3": link(10), "4": link(11)}), SCOPE)
        self.assertEqual(t["repeat_companies"], {"1-10": {"won": 1, "lost": 1}})
        self.assertEqual(t["first_offer_of_repeat"], {"Offer B": {"won": 0, "lost": 1}})
        self.assertEqual(t["cycle_by_band"]["1-10"], {"won": 30, "lost": 10, "n_won": 1, "n_lost": 1})
        self.assertEqual(t["cycle_by_band"]["11-200"], {"won": 5, "lost": None, "n_won": 1, "n_lost": 0})

    def test_every_row_carries_its_distinct_companies(self):
        """A verdict names the distinct companies behind the row it rests on: every table row has its count, a stage row too."""
        deals = [rec(1, dealstage="won", dealtype="a", createdate="2026-01-01", closedate="2026-02-01", **history(s1="2026-01-01T00:00:00Z")),
                 rec(2, dealstage="lost", dealtype="a", createdate="2026-01-01", closedate="2026-03-01", **history(s1="2026-01-01T00:00:00Z")),
                 rec(3, dealstage="won", dealtype="b", createdate="2026-02-01", closedate="2026-03-01", **history(s1="2026-02-01T00:00:00Z")),
                 rec(4, dealstage="lost", dealtype="a", createdate="2026-02-01", closedate="2026-04-01")]
        t = tables.build(raw(deals, COMPANIES, CONTACTS, dc={"1": link(10), "2": link(10), "3": link(11)},
                             dct={"1": link(20, 22, primary=False), "2": link(21, primary=False), "3": link(20, primary=False)}), SCOPE)
        c = t["companies"]
        for key in ("by_industry", "by_size_band", "by_country", "by_offer", "size_by_offer", "by_level", "by_function",
                    "contacts_per_deal", "repeat_companies", "first_offer_of_repeat"):
            self.assertEqual(set(c[key]), set(t[key]), key)
        self.assertEqual(c["by_offer"], {"Offer A": 1, "Offer B": 1})
        self.assertEqual(c["by_function"]["Finance"], 2)
        self.assertEqual(c["by_industry"]["(no company)"], 0)
        self.assertEqual(c["repeat_companies"], {"11-200": 1})
        self.assertEqual(c["last_stage_by_band"], {"(no company)": {"(none recorded)": 0}, "11-200": {"Meeting": 1}})
        st = {s["id"]: s for s in t["stages"]}
        self.assertEqual(st["s1"]["closed_companies"], 2)
        self.assertEqual(st["s2"]["closed_companies"], 0)


if __name__ == "__main__":
    unittest.main()
