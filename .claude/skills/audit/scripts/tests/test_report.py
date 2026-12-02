import copy, re, unittest
import scope
import kpis, report

SCOPE = scope.build({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                     "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused", "territories": ["Spain"],
                     "role_field": "buying_committee_role", "role_to_function": {"Board": "General management"},
                     "exclude_company_types": ["Supplier"], "out_of_scope_contact_values": ["press"]})


def wl(w, l):
    return {"won": w, "lost": l, "win_rate": round(w / (w + l), 2)}


def months(v):
    return {f"2025-{m:02d}": v + m % 3 for m in range(10, 13)} | {f"2026-{m:02d}": v + m % 4 for m in range(1, 10)}


def area(deals, open_n, stale_sum, stale=21, past=14):
    return {"deals": deals, "deals_without_country": 0, "closed": {"won": 48, "lost": 12},
            "open_pipeline": {"deals": open_n, "by_stage": {"Intro Call": open_n - 3, "Demo Done": 3},
                              "amount_sum": stale_sum, "deals_with_amount": 7, "stale": stale, "past_closedate": past, "currencies": {"EUR": 7}},
            "cycle_days": {"won_all_time": {"n": 40, "p25": 20, "median": 60, "p75": 120},
                           "lost_all_time": {"n": 25, "p25": 30, "median": 90, "p75": 200},
                           "won_in_window": {"n": 5, "median": 80}, "lost_in_window": {"n": 2, "median": 100},
                           "left_out_bulk_closed": 11, "left_out_negative": 3, "won_within_7_days_of_creation": 9},
            "win_rate_by_close_year": {"2025": wl(24, 14), "2026": wl(9, 13)},
            "cohorts_by_creation_year": {"2025": {"created": 70, "won": 20, "lost": 15, "open": 35},
                                         "2026": {"created": 30, "won": 3, "lost": 1, "open": 26}},
            "won_amount_sum": 500000, "won_with_amount": 30}


DERIVED = {
    "profile": {
        "today": "2026-10-16",
        "deals": {"total": 118, "properties_filled_on_any": 31, "properties_never_filled": 17,
                  "custom_properties": 9, "custom_never_filled": 4, "custom_filled_on_any": 5,
                  "key_fields": {"amount": 57, "closedate": 80},
                  "by_stage": {"New Business / Intro Call": 50, "New Business / Demo Done": 6, "New Business / Closed Won": 48,
                               "New Business / Closed Lost": 12, "Renewals / Closed Won": 2},
                  "by_year": {"2024": 40, "2025": 55, "2026": 23},
                  "by_country": {"Spain": 33, "Germany": 4, "(none)": 51, "(no company)": 5},
                  "without": {"amount": 56, "closedate": 38, "company": 5, "contact": 9},
                  "stale_open": 24, "open_past_closedate": 19,
                  "closed_won_without_reason": 49, "closed_lost_without_reason": 13,
                  "sales_pipeline": {"deals": 116, "open": 53, "stale_open": 21, "open_past_closedate": 14, "open_without_closedate": 17,
                                     "closed_won_without_reason": 48, "closed_lost_without_reason": 12,
                                     "by_country": {"Spain": 30, "Germany": 3, "(none)": 49, "(no company)": 4}}},
        "contacts": {"total": 900, "properties_filled_on_any": 20, "properties_never_filled": 5,
                     "key_fields": {"jobtitle": 310, "hs_seniority": 40, "hs_buying_role": 0, "buying_committee_role": 150},
                     "field_labels": {"buying_committee_role": "Committee role"},
                     "duplicate_emails": [], "without_company": 33,
                     "duplicate_name_company": [["1", "2"], ["3", "4", "5"]]},
        "companies": {"total": 400, "properties_filled_on_any": 18, "properties_never_filled": 4,
                      "key_fields": {"domain": 260, "numberofemployees": 120, "industry": 90, "annualrevenue": 70},
                      "duplicate_domains": [["7", "8"]], "duplicate_names": [["9", "10"], ["11", "12", "13"], ["14", "15"]],
                      "additional_domain_matches": 2, "by_country": {"Spain": 100}, "excluded_by_type": 12},
    },
    "baseline": {
        "crm": "hubspot", "sales_pipeline": "New Business", "territories": ["Spain"],
        "window": "2025-10 to 2026-09", "today": "2026-10-16", "year_to_date": "2026 runs to 2026-10-16",
        "sales_pipeline_owners": 4, "own_company_records": 1,
        "meetings": {"minimum_on_sales_deals / all": {"per_month": months(4), "average_12_months": 5.5},
                     "minimum_on_sales_deals / Spain": {"per_month": months(2), "average_12_months": 3.5},
                     "maximum_on_deals_or_client_companies / all": {"per_month": months(14), "average_12_months": 15.5},
                     "maximum_on_deals_or_client_companies / Spain": {"per_month": months(8), "average_12_months": 9.5}},
        "all": area(60, 53, 98000), "Spain": area(33, 20, 41000, 6, 4),
    },
    "winloss": {
        "closed": {"won": 48, "lost": 12},
        "by_type": {"Platform": wl(30, 6), "Services": wl(15, 5), "(none)": wl(3, 1)},
        "by_source": {"Offline Sources": wl(40, 9), "Direct Traffic": wl(8, 3)},
        "by_country": {"Spain": wl(30, 8)},
        "by_company_size": {"1000+": wl(30, 5), "201-1000": wl(3, 3), "(none)": wl(13, 4), "(no company)": wl(2, 1)},
        "by_industry": {"RETAIL": wl(20, 5)},
        "by_close_year": {"2025": wl(20, 14)},
        "lost_after_stage": {"Demo Done": 8, "Intro Call": 3, "Negotiation": 1},
        "won_amount_median_by_type": {"Platform": 7300.0, "Services": 9450.0, "null": None},
        "won_amount_currencies_by_type": {"Platform": {"EUR": 25}, "Services": {"EUR": 12}},
        "median_per_deal": {"contacts": {"won": 3.0, "lost": 2.0}, "meetings": {"won": 5.0, "lost": 4.0},
                            "emails": {"won": 23.0, "lost": 14.5}, "notes": {"won": 1.0, "lost": 0.0}},
        "deals_with_no_activity": {"won": 5, "lost": 2},
        "cycle_days_median": {"won": 60, "lost": 90},
        "repeat_companies": 9,
    },
    "people": {
        "population": {"closed_deals": {"won": 48, "lost": 12}, "links": 75, "contacts": 66, "open_deals": 53},
        "contacts_fill": {"jobtitle": 51, "buying_committee_role": 60, "hs_seniority": 2, "hs_role": 0},
        "deal_level": {"C-level": wl(21, 3), "Director or Head": wl(15, 4), "(no titled contact)": wl(4, 4), "(no contact)": wl(2, 1)},
        "function_carried": {"Finance": wl(12, 2), "Data, AI and Digital": wl(18, 3), "(no titled contact)": wl(4, 4)},
        "by_type": {"Platform": {"deals": {"won": 30, "lost": 6},
                                 "function_carried": {"Data, AI and Digital": wl(12, 1), "Finance": wl(7, 3)}},
                    "Services": {"deals": {"won": 15, "lost": 5},
                                 "function_carried": {"Finance": wl(6, 2), "Data, AI and Digital": wl(5, 2)}}},
        "role_function_agreement": {"contacts": 40, "agree": 25},
        "repeat_companies": {"companies": 9, "testable": 8, "same_contact_returns": 6},
        "open": {"role_carried": {"Board": 30, "(no contact)": 3}},
    },
    "tables": {
        "contacts_per_deal": {"1": wl(35, 9), "2": wl(8, 1), "3+": wl(3, 1), "(no contact)": wl(2, 1)},
        "stages": [
            {"id": "1001", "label": "Intro Call", "probability": 0.1, "entered": 52, "now": 47, "median_days": 8, "won": 19, "lost": 6,
             "measured_win_rate": 0.77},
            {"id": "1002", "label": "Demo Done", "probability": 0.5, "entered": 20, "now": 3, "median_days": 25, "won": 15, "lost": 2,
             "measured_win_rate": 0.88},
            {"id": "1003", "label": "Closed Won", "probability": 1.0, "entered": 48, "now": 48, "median_days": None, "won": 48, "lost": 0,
             "measured_win_rate": 1.0}],
        "by_industry": {"RETAIL": {"won": 20, "lost": 5}, "BANKING": {"won": 9, "lost": 3}},
        "repeat_companies": {"1000+": {"won": 17, "lost": 2}, "201-1000": {"won": 5, "lost": 1}},
        "by_size_band": {"1000+": {"won": 30, "lost": 5}},
        "cycle_by_band": {"1000+": {"won": 47, "lost": 100, "n_won": 22, "n_lost": 4}},
        "last_stage_by_band": {"1000+": {"Demo Done": 5}},
        "small_corpus": False,
    },
}

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
GRADE = re.compile(r"^  Reliability: (reliable|a bound, a (minimum|maximum)|not reliable|not measured)")


def distinct(d):
    """The same derived values with every numeric leaf replaced by its own five-digit number (10000 + 7k, a half added to floats),
    so that no small number in a render can be explained by a leaf."""
    k = [0]

    def walk(x):
        if isinstance(x, dict):
            return {key: walk(v) for key, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        if isinstance(x, bool) or x is None or isinstance(x, str):
            return x
        k[0] += 1
        return 10000 + 7 * k[0] + (0.5 if isinstance(x, float) else 0)
    return walk(d)


def numeric_leaves(x, out=None):
    out = [] if out is None else out
    if isinstance(x, dict):
        for v in x.values():
            numeric_leaves(v, out)
    elif isinstance(x, list):
        for v in x:
            numeric_leaves(v, out)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        out.append(x)
    return out


def computed(d):
    """The values a template derives from the derived ones, listed one by one:
    won plus lost and the share won of every won/lost pair; the sum per pipeline of the 'Pipeline / Stage' counts;
    the length and the record count of every list of duplicate groups; the fill percentages of the contact and company fields;
    the won deals of the companies that bought again."""
    out = set()

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("won"), (int, float)) and isinstance(x.get("lost"), (int, float)):
                w, l = x["won"], x["lost"]
                out.add(w + l)
                if w + l:
                    out.add(int(100 * w / (w + l) + 0.5))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    pipes = {}
    for key, v in d["profile"]["deals"]["by_stage"].items():
        pipes[key.split(" / ")[0]] = pipes.get(key.split(" / ")[0], 0) + v
    out.update(pipes.values())
    for kind, name in (("contacts", "duplicate_name_company"), ("contacts", "duplicate_emails"), ("companies", "duplicate_names"),
                       ("companies", "duplicate_domains")):
        groups = d["profile"][kind][name]
        out.update({len(groups), sum(len(g) for g in groups)})
    for kind in ("contacts", "companies"):
        o = d["profile"][kind]
        if o["total"]:
            out.update(int(100 * v / o["total"] + 0.5) for v in o["key_fields"].values())
    out.add(sum(v["won"] for v in d["tables"].get("repeat_companies", {}).values()))
    return out


def allowed(d):
    import json
    nums = {float(x) for x in numeric_leaves(d)} | {float(x) for x in computed(d)}
    nums |= {round(x, 1) for x in nums}
    text = json.dumps(d)
    nums |= {float(t) for t in re.findall(r"\d{4,}", text)}                   # years and ids written in strings
    nums |= {float(k) for k in d["tables"].get("contacts_per_deal", {}) if k.isdigit()}   # the keys 1 and 2 label their line
    for band in d["winloss"].get("by_company_size", {}):                                    # a size band names itself: 201-1000
        nums |= {float(x) for x in re.findall(r"\d+", band)}
    return nums


def undeclared(text, d):
    """Number tokens of the text that trace to no derived value or listed computation. Dates, section numbers and heading numbers are set aside."""
    body = ISO.sub(" ", text.split(report.RULES_HEADING)[0])       # the rule list holds the terms of people.py, no derived number
    body = re.sub(r"\b\d{2}-\d{2}\b", " ", body)
    body = re.sub(r"(?m)^#+ \d\. ", " ", body)
    body = re.sub(r"\bsections? \d\b", " ", body)
    ok = allowed(d)
    return [tok for tok in re.findall(r"\d[\d,]*(?:\.\d+)?", body)
            if float(tok.replace(",", "")) not in ok and round(float(tok.replace(",", "")), 1) not in ok]


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.text = report.audit_report(DERIVED, SCOPE)
        self.source = report.source(DERIVED, SCOPE)

    def test_audit_report_has_six_numbered_sections(self):
        heads = re.findall(r"(?m)^## (.+)$", self.text)
        self.assertEqual(heads, ["1. What this report covers", "2. The state of the data", "3. The starting numbers",
                                 "4. What the closed deals have in common", "5. Who sits on the deals", "6. Next: the data model"])
        for sub in ("### Deals", "### Contacts", "### Companies", "### Sales meetings per month", "### Open pipeline",
                    "### Cycle length", "### Win rate", "### Companies that buy again", "### By offer", "### Where lost deals stopped",
                    "### By company size, by employees of the main company", "### By source", "### Activity logged on the deals",
                    "### How many people per deal", "### The level that wins, by the most senior person on the deal",
                    "### The function that wins", "### The same person buys again"):
            self.assertIn(sub, self.text)
        self.assertNotIn("|", self.text, "the report becomes a document: no tables")
        self.assertTrue(self.source.startswith("---\nstatus: emergent\nscope: company\n"))
        self.assertIn('description: "HubSpot CRM analysis, read 2026-10-16"', self.source)
        self.assertIn("## 3. The starting numbers", self.source)

    def test_every_number_comes_from_derived(self):
        self.assertEqual(undeclared(self.text, DERIVED), [])
        self.assertEqual(undeclared(self.source, DERIVED), [])

    def test_a_number_no_derived_value_holds_is_caught(self):
        self.assertEqual(undeclared(self.text + "\n- 4,242 deals were lost.", DERIVED), ["4,242"])

    def test_the_guard_follows_the_derived_values(self):
        other = copy.deepcopy(DERIVED)
        other["winloss"]["repeat_companies"] = 7777
        text = report.audit_report(other, SCOPE)
        self.assertIn("7,777", text)
        self.assertEqual(undeclared(text, other), [])
        self.assertEqual(undeclared(text, DERIVED), ["7,777"])

    def test_reliability_line_on_every_starting_number(self):
        sec = self.text.split("## 3. The starting numbers")[1].split("## 4.")[0]
        lines = sec.split("\n")
        bullets = [i for i, l in enumerate(lines) if l.startswith("- **")]
        self.assertGreaterEqual(len(bullets), 8)
        for i in bullets:
            self.assertRegex(lines[i + 1], GRADE, lines[i])

    def test_the_grade_reads_the_data(self):
        self.assertIn("Reliability: not reliable. The two counts", self.text)
        near = copy.deepcopy(DERIVED)
        near["baseline"]["meetings"]["maximum_on_deals_or_client_companies / all"]["average_12_months"] = 6.5
        self.assertIn("Reliability: a bound, a minimum. Meetings", report.audit_report(near, SCOPE))
        clean = copy.deepcopy(DERIVED)
        clean["profile"]["deals"]["sales_pipeline"]["stale_open"] = 0
        self.assertIn("Reliability: reliable. No open deal has been silent", report.audit_report(clean, SCOPE))

    def test_dates_inline_dd_mm_yyyy(self):
        """Every date the report prints carries its year: no day and month stand alone."""
        self.assertIn("16-10-2026", self.text)
        self.assertIsNone(ISO.search(self.text))
        self.assertNotRegex(re.sub(r"\b\d{2}-\d{2}-\d{4}\b", " ", self.text), r"\b\d{2}-\d{2}\b")
        self.assertIn("Read on 2026-10-16", self.source)

    def test_source_dates_are_iso(self):
        """The source page under 09-sources/ is a durable page and carries YYYY-MM-DD; the report keeps its inline DD-MM-YYYY."""
        self.assertIn("Your HubSpot as it stood on 2026-10-16, the New Business pipeline", self.source)
        self.assertIn("Every number in this section is a count of your CRM on 2026-10-16.", self.source)
        self.assertNotRegex(ISO.sub(" ", self.source), r"\b\d{2}-\d{2}\b")
        self.assertIn("Your HubSpot as it stood on 16-10-2026, the New Business pipeline", self.text)
        self.assertEqual((report.iso_day("2026-10-16"), report.ddmmyyyy("2026-10-16")), ("2026-10-16", "16-10-2026"))
        self.assertEqual(report.ddmmyyyy("2025-03-12T09:30:00Z"), "12-03-2025")

    def test_window_months_are_named(self):
        self.assertIn("October 2025 to September 2026", self.text)

    def test_no_em_dash(self):
        for t in (self.text, self.source):
            self.assertNotIn(chr(0x2014), t)
            self.assertNotIn(chr(0x2013), t)

    def test_no_stage_history_reads_none_recorded(self):
        d = copy.deepcopy(DERIVED)
        d["winloss"]["lost_after_stage"] = {"(none recorded)": 12}
        for row in d["tables"]["stages"]:
            row.update(entered=0, median_days=None)
        text, src = report.audit_report(d, SCOPE), report.source(d, SCOPE)
        self.assertIn("(none recorded) 12", text)
        self.assertRegex(text, r"Reliability: not reliable\. [^\n]*stage history")
        self.assertEqual(len(re.findall(r"median days in stage: /", src)), len(d["tables"]["stages"]))
        self.assertEqual(undeclared(text, d), [])
        self.assertIn("median days in stage: 8", self.source)

    def test_minimal_derived_never_raises(self):
        d = copy.deepcopy(DERIVED)
        d["baseline"]["territories"] = []
        d["winloss"].update(closed={"won": 0, "lost": 0}, by_type={}, by_source={}, by_company_size={}, lost_after_stage={},
                            repeat_companies=0, won_amount_median_by_type={})
        d["people"].update(deal_level={}, function_carried={}, by_type={}, repeat_companies={"companies": 0, "testable": 0, "same_contact_returns": 0})
        d["people"]["population"]["closed_deals"] = {"won": 0, "lost": 0}
        d["tables"].update(contacts_per_deal={}, stages=[], small_corpus=True)
        for k in ("won_in_window", "lost_in_window"):
            d["baseline"]["all"]["cycle_days"][k] = {"n": 0, "p25": None, "median": None, "p75": None}
        for k in ("won_all_time", "lost_all_time"):
            d["baseline"]["all"]["cycle_days"][k] = {"n": 0, "p25": None, "median": None, "p75": None}
        d["baseline"]["all"]["win_rate_by_close_year"] = {}
        d["baseline"]["all"]["open_pipeline"] = {"deals": 0, "by_stage": {}, "amount_sum": 0, "deals_with_amount": 0}
        sc = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                          "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused"})
        d["baseline"]["meetings"] = {k: v for k, v in d["baseline"]["meetings"].items() if k.endswith("/ all")}
        text = report.audit_report(d, sc)
        self.assertIn("## 6. Next: the data model", text)
        self.assertIn("Fewer than ten", text)
        self.assertIsInstance(report.source(d, sc), str)
        self.assertNotRegex(text, r"(?m)^### .*\n\n(?=##)", "a sub-heading with nothing under it")
        self.assertNotIn("/ days", text)
        self.assertNotIn(" / ", text.replace("\n", " ").replace("New Business /", ""))
        self.assertNotRegex(text, r"has / |and / ")
        self.assertIn("No closed deal has a cycle to measure.", text)
        self.assertIn("Reliability: not reliable. 0 won deals measured is a small sample.", text)
        self.assertIn("No deal is closed yet, so there is no win rate.", text)
        self.assertIn("Reliability: not reliable. 0 closed deals is a small sample.", text)
        self.assertNotRegex(text, r"\d+% over all closed deals")
        self.assertEqual(text.count("Nothing to show here: no deal is closed in New Business."), 9)

    def test_every_number_traces_to_a_distinct_derived_value(self):
        d = distinct(DERIVED)
        leaves = numeric_leaves(d)
        self.assertEqual(len(leaves), len(set(leaves)), "every numeric leaf is its own number")
        self.assertTrue(all(x >= 10000 for x in leaves))
        text, src = report.audit_report(d, SCOPE), report.source(d, SCOPE)
        self.assertGreater(len(re.findall(r"\d[\d,]*", text)), 150)
        self.assertEqual(undeclared(text, d), [])
        self.assertEqual(undeclared(src, d), [])
        self.assertEqual(undeclared(text + "\n- 424,242 deals.", d), ["424,242"])

    def test_deals_with_no_company_are_not_a_size_band(self):
        self.assertIn("Deals with no company: 2 won, 1 lost.", self.text)
        self.assertNotIn("(no company)", self.text.replace("(no company)", "", 0).split("## 5.")[0].split("### By company size")[1])
        self.assertIn("No company is linked to 3 of the 60 closed deals.", self.text)

    def test_section_2_and_section_6_read_the_same_amount_gap(self):
        self.assertIn("the value of the open pipeline cannot be stated", self.text)
        self.assertIn("the amount on the open deals", self.text)
        full = copy.deepcopy(DERIVED)
        full["baseline"]["all"]["open_pipeline"]["deals_with_amount"] = full["baseline"]["all"]["open_pipeline"]["deals"]
        text = report.audit_report(full, SCOPE)
        self.assertNotIn("the value of the open pipeline cannot be stated", text)
        self.assertNotIn("the amount on the open deals", text)

    def test_the_gaps_of_section_6_are_the_consequences_of_section_2(self):
        d = copy.deepcopy(DERIVED)
        d["profile"]["contacts"]["key_fields"]["jobtitle"] = 800
        d["profile"]["contacts"]["key_fields"]["buying_committee_role"] = 800
        d["profile"]["contacts"].update(duplicate_name_company=[], duplicate_emails=[])
        d["profile"]["companies"].update(duplicate_names=[], duplicate_domains=[])
        text = report.audit_report(d, SCOPE)
        for stop in ("who to address in an account", "one person's activity is split", "one account shows up as several"):
            self.assertNotIn(stop, text)
        sec6 = text.split("## 6.")[1]
        for gap in ("job title", "Committee role", "entered twice"):
            self.assertNotIn(gap, sec6)

    def test_the_repeat_buyers_hold_a_share_of_the_won_deals(self):
        self.assertIn("9 companies have closed more than one deal, and they account for 22 of the 48 won deals.", self.text)

    def test_the_sales_pipeline_counts_grade_the_sales_pipeline(self):
        self.assertIn("21 have had no logged activity for more than ninety days", self.text)
        self.assertNotIn("24", self.text.split("## 3.")[1].split("## 4.")[0].replace("2024", ""))
        d = copy.deepcopy(DERIVED)
        d["profile"]["deals"]["sales_pipeline"].update(closed_won_without_reason=10, closed_lost_without_reason=3)
        text = report.audit_report(d, SCOPE)
        self.assertIn("10 of the 48 won deals and 3 of the 12 lost deals carry no reason.", text)
        self.assertNotIn("The CRM does not record why a deal was won or lost", text)

    def test_contact_fields_are_named_by_their_schema_label(self):
        self.assertIn("buying role on 0 of 900 (0%), Committee role on 150 of 900 (17%)", self.text)
        self.assertIn("### The Committee role field", self.text)
        self.assertNotIn("buying_committee_role", self.text)
        d = copy.deepcopy(DERIVED)
        d["profile"]["contacts"]["field_labels"] = {}
        self.assertIn("buying_committee_role on 150 of 900", report.audit_report(d, SCOPE))

    def test_the_small_sample_grade_comes_before_the_others(self):
        d = copy.deepcopy(DERIVED)
        d["baseline"]["all"]["cycle_days"]["won_all_time"] = {"n": 4, "median": 50}
        text = report.audit_report(d, SCOPE)
        self.assertIn("Reliability: not reliable. 4 won deals measured is a small sample.", text)
        d["winloss"]["closed"] = {"won": 5, "lost": 2}
        self.assertIn("Reliability: not reliable. 7 closed deals is a small sample.", report.audit_report(d, SCOPE))

    def test_no_label_of_the_source_company_is_named_in_the_module(self):
        with open(report.__file__, encoding="utf-8") as f:
            code = f.read()
        for label in ("Intro Call", "Demo Done", "Platform", "Services", "Spain"):
            self.assertNotIn(label, code)

    def test_section_6_names_the_data_model(self):
        sec = self.text.split("## 6. Next: the data model")[1]
        self.assertIn("data model", sec)
        self.assertIn("the reason a deal was won or lost", sec)


    def test_meetings_not_read_say_so(self):
        """A key that opens no meeting gives the report and the KPI file a sentence in place of a meeting count."""
        d = copy.deepcopy(DERIVED)
        d["baseline"].update(meetings={}, meetings_read=False)
        d["winloss"].update(not_read=["emails", "meetings", "notes"], deals_with_no_activity={"won": None, "lost": None})
        d["winloss"]["median_per_deal"].update(meetings={"won": None, "lost": None}, emails={"won": None, "lost": None},
                                               notes={"won": None, "lost": None})
        text = report.audit_report(d, SCOPE)
        self.assertIn("Meetings are not counted.", text)
        self.assertNotIn("/ a month", text)
        self.assertNotIn("/ meetings", text)
        self.assertIn("not read with the key the audit used: emails, meetings and notes", text)
        self.assertEqual(undeclared(text, d), [])
        k = kpis.render(d["baseline"], d["winloss"])
        self.assertIn("not counted, the CRM key opens no meeting", k)

    def test_kpis_and_report_agree_on_a_half(self):
        """One won and seven lost is 12.5%: the KPI file and the report both round it half up, to 13%."""
        d = copy.deepcopy(DERIVED)
        d["baseline"]["all"]["win_rate_by_close_year"] = {"2026": wl(1, 7)}
        d["winloss"]["closed"] = {"won": 1, "lost": 7}
        text, k = report.audit_report(d, SCOPE), kpis.render(d["baseline"], d["winloss"])
        self.assertIn("By year of close: 13% in 2026 up to 16-10-2026.", text)
        self.assertIn("13% over all closed deals", text)
        self.assertIn("2026 up to 2026-10-16 13% (1 won, 7 lost)", k)
        self.assertIn("1 won and 7 lost, 13% won", k)

    def test_section_1_country_counts_are_sales_pipeline(self):
        """The countries of section 1 are counted on the sales pipeline the report reads, and a deal whose companies are all out
        of scope is said to have no company in the scope of the audit."""
        sec1 = self.text.split("## 1.")[1].split("## 2.")[0]
        self.assertIn("In the New Business pipeline, 30 deals are in Spain, 49 deals have no country and 4 deals have no company in the scope of the audit.", sec1)
        self.assertNotIn("33 deals are in Spain", sec1)
        self.assertNotIn("5 have no company", sec1)

    def test_no_company_in_scope_in_section_1_and_section_2(self):
        """One rule in both places: a deal or a contact whose only company is excluded by type has no company in the scope of the audit."""
        sec1 = self.text.split("## 1.")[1].split("## 2.")[0]
        sec2 = self.text.split("## 2.")[1].split("## 3.")[0]
        self.assertIn("4 deals have no company in the scope of the audit", sec1)
        self.assertIn("33 contacts are linked to no company in the scope of the audit.", sec2)

    def test_a_zero_amount_is_said_to_count_as_none(self):
        sec2 = self.text.split("## 2.")[1].split("## 3.")[0]
        self.assertIn("57 of the 118 deals carry an amount.** An amount of 0 counts as no amount.", sec2)

    def test_meetings_name_the_mean_and_the_population(self):
        """The meeting figure is the mean of the twelve monthly counts, said so, and the wider series names the companies it counts."""
        sub = self.text.split("### Sales meetings per month")[1].split("###")[0]
        bullet, grade = [l for l in sub.split("\n") if l.startswith("- **")][0], [l for l in sub.split("\n") if "Reliability:" in l][0]
        self.assertIn("- **5.5 a month on New Business deals, 3.5 in Spain.**", bullet)
        self.assertIn("the twelve monthly counts added up and divided by twelve", bullet)
        self.assertIn("Counting every meeting on a deal of New Business or with a company that has one gives 15.5 a month, 9.5 in Spain.", bullet)
        self.assertIn("5.5 a month on deals, 15.5 a month on the deals of New Business or the companies that have one", grade)
        self.assertNotIn("median", sub)
        k = kpis.render(DERIVED["baseline"], DERIVED["winloss"])
        self.assertIn("- **Meetings a month on New Business deals**: 5.5, average of the 12 months 2025-10 to 2026-09;", k)
        self.assertIn("counting every meeting on a deal of New Business or with a company that has one gives 15.5", k)
        whole = copy.deepcopy(DERIVED)
        whole["baseline"]["meetings"]["minimum_on_sales_deals / Spain"]["average_12_months"] = 3.0
        self.assertIn("5.5 a month on New Business deals, 3 in Spain.", report.audit_report(whole, SCOPE))
        self.assertIn("## Spain\n\n- **Meetings a month on New Business deals**: 3, average", kpis.render(whole["baseline"], whole["winloss"]))

    def test_section_5_points_to_the_rules_the_source_page_lists(self):
        self.assertIn("by the rules the source page of this audit lists.", self.text.split("## 5.")[1])
        self.assertIn("by the rules listed at the end of this page.", self.source.split("## 5.")[1])
        rules = self.source.split(report.RULES_HEADING)[1]
        self.assertIn("C-level", rules)
        self.assertIn("HR and Talent", rules)
        self.assertTrue(self.source.rstrip().endswith(rules.rstrip()))

    def test_the_wider_meeting_series_names_both_halves(self):
        """A completed meeting on a sales-pipeline deal that has no company is in the wider series: the sentence, the reliability
        line and the KPI line name the deals and the companies both."""
        import baseline as B
        stages = [{"id": "o", "label": "Meeting Set"}]
        raw = {"pipelines": [{"label": "New Business", "stages": stages}],
               "deals": [{"id": "1", "properties": {"dealstage": "o", "createdate": "2026-01-01"}},
                         {"id": "2", "properties": {"dealstage": "o", "createdate": "2026-01-01"}}],
               "owners": [], "companies": {"records": [{"id": "c", "properties": {"country": "Spain"}}]},
               "meetings": [{"id": f"m{i}", "properties": {"hs_meeting_start_time": f"2026-0{i}-05T10:00:00Z", "hs_meeting_outcome": "COMPLETED"}}
                            for i in range(1, 4)],
               "assoc-deals-companies": {"1": [{"id": "c", "labels": ["Primary"]}]},
               "assoc-deals-meetings": {"2": [{"id": "m1", "labels": []}]},
               "assoc-companies-meetings": {"c": [{"id": "m2", "labels": []}, {"id": "m3", "labels": []}]}}
        b = B.baseline(raw, SCOPE)
        self.assertEqual(sum(b["meetings"]["maximum_on_deals_or_client_companies / all"]["per_month"].values()), 3,
                         "the meeting on deal 2, which has no company, counts with the two on the company")
        d = copy.deepcopy(DERIVED)
        d["baseline"]["meetings"]["maximum_on_deals_or_client_companies / all"]["average_12_months"] = 30.5
        text, k = report.audit_report(d, SCOPE), kpis.render(d["baseline"], d["winloss"])
        self.assertIn("Counting every meeting on a deal of New Business or with a company that has one gives 30.5 a month", text)
        self.assertIn("30.5 a month on the deals of New Business or the companies that have one", text)
        self.assertIn("counting every meeting on a deal of New Business or with a company that has one gives 30.5", k)
        self.assertNotIn("with a company that has a deal", text + k)

    def test_left_out_names_the_neq_values_of_the_contact_filter(self):
        sc = scope.build({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                          "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused", "territories": ["Spain"],
                          "contact_filter": [{"propertyName": "segment", "operator": "NEQ", "value": "student"}]})
        self.assertIn("- Left out: contacts marked student.", report.audit_report(DERIVED, sc))


class WordingTest(unittest.TestCase):
    def test_the_partial_year_is_marked(self):
        """The snapshot's own year has not ended: its close-year and creation-year figures say up to when."""
        text, src, k = report.audit_report(DERIVED, SCOPE), report.source(DERIVED, SCOPE), kpis.render(DERIVED["baseline"], DERIVED["winloss"])
        self.assertIn("By year of close: 63% in 2025, 41% in 2026 up to 16-10-2026.", text)
        self.assertIn("30 deals created in 2026 up to 16-10-2026, of which", text)
        self.assertIn("41% in 2026 up to 2026-10-16", src)
        self.assertIn("2026 up to 2026-10-16 41% (9 won, 13 lost)", k)

    def test_every_source_is_listed(self):
        d = copy.deepcopy(DERIVED)
        d["winloss"]["by_source"] = {"Offline Sources": wl(40, 9), "(none)": wl(5, 2), "Direct Traffic": wl(3, 1)}
        sub = report.audit_report(d, SCOPE).split("### By source")[1].split("###")[0]
        for line in ("- **Offline Sources: 40 won, 9 lost, 82% won.**", "- **No source recorded: 5 won, 2 lost.**",
                     "- **Direct Traffic: 3 won, 1 lost.**"):
            self.assertIn(line, sub)
        self.assertNotIn("(none)", sub)

    def test_singular_counts_and_thousands(self):
        d = copy.deepcopy(DERIVED)
        d["profile"]["contacts"].update(total=1234, without_company=1, duplicate_name_company=[["1", "2"]])
        d["profile"]["contacts"]["key_fields"]["jobtitle"] = 1100
        d["profile"]["companies"].update(duplicate_names=[["9", "10"]])
        d["profile"]["deals"]["sales_pipeline"].update(stale_open=1, open_past_closedate=1, open_without_closedate=1, by_country={"Spain": 1, "(none)": 1})
        d["baseline"]["all"]["open_pipeline"].update(deals=1, by_stage={"Intro Call": 1}, deals_with_amount=1, stale=1, past_closedate=1)
        d["baseline"]["all"]["cycle_days"].update(won_within_7_days_of_creation=1)
        d["winloss"]["repeat_companies"] = 1
        d["people"]["repeat_companies"] = {"companies": 1, "testable": 1, "same_contact_returns": 1}
        text = report.audit_report(d, SCOPE)
        for bad in (r"\b1 (deals|companies|contacts|groups|won deals|lost deals|open deals)\b", r"\b1 (have|are|share|carry)\b",
                    r"and they account", r"\b1234\b", r"\b1100\b"):
            self.assertNotRegex(text, bad)
        self.assertIn("1 group of contacts shares a name and a company", text)
        self.assertIn("1 contact is linked to no company", text)
        self.assertIn("1 company has closed more than one deal, and it accounts for", text)
        self.assertIn("1 deal is in Spain", text)
        self.assertIn("Job title on 1,100 of 1,234 (89%)", text)

    def test_section_1_reads_with_one_year_one_pipeline_no_territory(self):
        d = copy.deepcopy(DERIVED)
        d["profile"]["deals"]["by_year"] = {"2025": 118}
        d["profile"]["deals"]["by_stage"] = {"New Business / Intro Call": 118}
        sc = scope.build({"crm": "hubspot", "pipelines": ["New Business"], "sales_pipeline": "New Business",
                          "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused"})
        d["baseline"]["territories"] = []
        text, src = report.audit_report(d, sc), report.source(d, sc)
        sec1 = text.split("## 1.")[1].split("## 2.")[0]
        self.assertIn("They were all created in 2025.", sec1)
        self.assertIn("In the New Business pipeline, 49 deals have no country and 4 deals have no company in the scope of the audit.", sec1)
        self.assertNotRegex(sec1, r", \d+ have\b")
        self.assertIn("the 118 deals of the New Business pipeline,", src)
        self.assertNotIn("pipelines", src.split("## 1.")[0])

    def test_section_6_names_the_gap_section_2_measured(self):
        sec6 = report.audit_report(DERIVED, SCOPE).split("## 6.")[1]
        self.assertIn("the amount on the open deals", sec6)
        self.assertNotIn("the close date", sec6)


class WonThenLostTest(unittest.TestCase):
    def test_a_won_stage_as_last_stage_is_explained(self):
        d = copy.deepcopy(DERIVED)
        d["winloss"].update(lost_after_stage={"Demo Done": 9, "Closed Won": 1, "Intro Call": 2}, won_stage_labels=["Closed Won"])
        text = report.audit_report(d, SCOPE)
        self.assertIn("The deal under Closed Won was recorded as won and then moved to lost.", text)
        d["winloss"]["lost_after_stage"]["Closed Won"] = 2
        self.assertIn("The 2 deals under Closed Won were recorded as won and then moved to lost.", report.audit_report(d, SCOPE))
        self.assertNotIn("recorded as won and then moved", report.audit_report(DERIVED, SCOPE))


class CurrencyReportTest(unittest.TestCase):
    def test_one_currency_is_named(self):
        text, k = report.audit_report(DERIVED, SCOPE), kpis.render(DERIVED["baseline"], DERIVED["winloss"])
        self.assertIn("98,000 EUR across the 7 open deals that carry an amount.", text)
        self.assertIn("The median won deal is 7,300 EUR.", text)
        self.assertNotIn("in the deal currency", text + k)
        self.assertIn("**Open pipeline value**: 98,000 EUR,", k)

    def test_two_currencies_give_no_total(self):
        d = copy.deepcopy(DERIVED)
        d["baseline"]["all"]["open_pipeline"].update(amount_sum=None, currencies={"EUR": 5, "USD": 2})
        d["winloss"]["won_amount_median_by_type"]["Platform"] = None
        d["winloss"]["won_amount_currencies_by_type"]["Platform"] = {"EUR": 20, "USD": 5}
        text, k = report.audit_report(d, SCOPE), kpis.render(d["baseline"], d["winloss"])
        sub = text.split("### Open pipeline")[1].split("###")[0]
        self.assertIn("do not share one currency: 5 are in EUR and 2 are in USD, so no total is given.", sub)
        self.assertIn("Reliability: not measured.", sub)
        self.assertIn("Platform: 30 won, 6 lost, 83% won.** The won deals that carry an amount do not share one currency, so no median is given.", text)
        self.assertIn("no total, the amounts do not share one currency: 5 are in EUR and 2 are in USD", k)
        self.assertEqual(undeclared(text, d), [])


class CustomFieldReportTest(unittest.TestCase):
    def test_empty_fields_are_the_custom_ones(self):
        text = report.audit_report(DERIVED, SCOPE)
        self.assertIn("4 of the 9 custom deal fields are empty on every deal.", text)
        self.assertNotIn("17 deal fields", text)

    def test_every_custom_field_empty_reads_so(self):
        d = copy.deepcopy(DERIVED)
        d["profile"]["deals"].update(custom_properties=2, custom_never_filled=2, custom_filled_on_any=0)
        text = report.audit_report(d, SCOPE)
        self.assertIn("**All 2 custom deal fields are empty on every deal.** A custom field is one added to the CRM", text)
        self.assertNotIn("0 are filled", text)
        d["profile"]["deals"].update(custom_properties=1, custom_never_filled=1, custom_filled_on_any=0)
        self.assertIn("**The one custom deal field is empty on every deal.**", report.audit_report(d, SCOPE))


class KpiGradeTest(unittest.TestCase):
    """The KPI file grades each starting number with the report's own functions, so the two give one grade on one data."""

    def grades(self, text, head="## All"):
        sec = text.split(head + "\n")[1].split("\n## ")[0]
        return re.findall(r"Reliability: (.+?)(?=\n|$)", sec)

    def test_kpi_grades_are_the_report_grades(self):
        k, text = kpis.render(DERIVED["baseline"], DERIVED["winloss"]), report.audit_report(DERIVED, SCOPE)
        found = self.grades(k)
        self.assertGreaterEqual(len(found), 5)
        for g in found:
            self.assertIn("Reliability: " + g, text, g)
        head = k.split("## All")[0]
        self.assertIn("Reliability: " + report.grade_win_total(DERIVED["baseline"]["all"]["cycle_days"], 60), head)

    def test_kpi_grades_follow_the_data(self):
        """A fixed sentence is false on other data: no stale deal, no batch, no deal entered at signature."""
        d = copy.deepcopy(DERIVED)
        for area in ("all", "Spain"):
            d["baseline"][area]["open_pipeline"].update(stale=0, past_closedate=0)
            d["baseline"][area]["cycle_days"].update(left_out_bulk_closed=0, won_within_7_days_of_creation=0)
        k = kpis.render(d["baseline"], d["winloss"])
        self.assertNotIn("a ceiling", k)
        self.assertNotIn("batch clean-ups move losses", k.lower())
        self.assertNotIn("entered only at signature adds a win", k)
        self.assertIn("reliable. No open deal has been silent for more than ninety days.", k)

    def test_no_meeting_logged_is_not_measured(self):
        """Meetings readable and none logged: the report and the KPI file say so and grade it not measured."""
        d = copy.deepcopy(DERIVED)
        for key, m in d["baseline"]["meetings"].items():
            m.update(per_month={mo: 0 for mo in m["per_month"]}, average_12_months=0)
        text, k = report.audit_report(d, SCOPE), kpis.render(d["baseline"], d["winloss"])
        sub = text.split("### Sales meetings per month")[1].split("###")[0]
        self.assertIn("No meeting is logged", sub)
        self.assertIn("Reliability: not measured.", sub)
        self.assertNotIn("far apart", sub)
        self.assertNotIn("not reliable", k.split("## All")[1].split("Open deals")[0])
        self.assertIn("not measured", k.split("## All")[1].split("Open deals")[0])
        self.assertEqual(undeclared(text, d), [])

    def test_meetings_not_read_grade_the_same_in_both(self):
        d = copy.deepcopy(DERIVED)
        d["baseline"].update(meetings={}, meetings_read=False)
        text, k = report.audit_report(d, SCOPE), kpis.render(d["baseline"], d["winloss"])
        g = self.grades(k)[0]
        self.assertTrue(g.startswith("not measured"), g)
        self.assertIn("Reliability: " + g, text)

    def test_kpis_opens_its_files_as_utf8(self):
        import ast
        with open(kpis.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "open"]
        self.assertTrue(calls)
        for c in calls:
            self.assertIn("encoding", [kw.arg for kw in c.keywords], ast.unparse(c))


if __name__ == "__main__":
    unittest.main()
