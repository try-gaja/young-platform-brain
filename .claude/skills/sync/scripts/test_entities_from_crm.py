import datetime, json, os, subprocess, sys, tempfile, unittest
import entities_from_crm as ef

SNAP = datetime.date(2026, 11, 2)
HERE = os.path.dirname(os.path.abspath(__file__))
SCOPE = {"crm": "hubspot", "snapshot_date": SNAP, "sales_pipeline": "New Business", "pipelines": ["New Business", "Renewals"],
         "own_domains": ["ownco.example"], "territories": ["Spain", "Germany"], "role_field": "buying_role", "role_prefixes": ["Committee."],
         "data_dir": "/nowhere"}


def rec(i, **p):
    return {"id": str(i), "properties": p}


def stage(sid, label, closed=None):
    meta = {} if closed is None else {"isClosed": "true", "probability": "1.0" if closed == "won" else "0.0"}
    return {"id": sid, "label": label, "metadata": meta}


PIPES = [{"label": "New Business", "stages": [stage("s1", "Qualified"), stage("s2", "Proposal"), stage("s3", "Signed", "won"),
                                               stage("s4", "Dropped", "lost")]},
         {"label": "Renewals", "stages": [stage("r1", "Scheduled")]}]


def raw(deals, companies, dco, dc=None, contacts=None, owners=None):
    return {"pipelines": PIPES, "deals": deals, "companies": {"records": companies}, "assoc-deals-companies": dco,
            "assoc-deals-contacts": dc or {}, "contacts": contacts or [],
            "owners": owners or [{"id": "1", "firstName": "Ada", "lastName": "Quill"}],
            "dealtypes": {"training": "Team Training", "audit": "Data Audit"}, "industries": {"INSURANCE": "Insurance"}}


class SlugTest(unittest.TestCase):
    def test_names(self):
        cases = {"Café Lumière": "cafe-lumiere", "L'Atelier": "latelier", "NORDWIND (Nord) S.A. ": "nordwind-nord", "ZEPHYR SAS": "zephyr",
                 "Brightfield Holdings Limited": "brightfield-holdings", "Tessellate SE": "tessellate", "Groupe Orion": "groupe-orion"}
        for name, want in cases.items():
            self.assertEqual(ef.slug(name), want, name)

    def test_italian_legal_forms_whole_or_dotted(self):
        cases = {"Rossi Srl": "rossi", "Rossi S.r.l.": "rossi", "Bianchi SRLS": "bianchi", "Bianchi S.r.l.s.": "bianchi",
                 "Verdi snc": "verdi", "Verdi S.n.c.": "verdi", "Neri sas": "neri", "Neri S.a.s.": "neri", "Gialli S.p.A.": "gialli",
                 "Plan B S.r.l.": "plan-b"}
        for name, want in cases.items():
            self.assertEqual(ef.slug(name), want, name)

    def test_nameless_company_takes_its_domain_then_the_crm_id(self):
        self.assertEqual(ef.slug(None, "acme-test.fr"), "acme-test")
        self.assertEqual(ef.slug("  ", "https://www.zinc.example/"), "zinc")
        self.assertEqual(ef.slug(None, None, "123", "hubspot"), "hubspot-123")


class StatusTest(unittest.TestCase):
    def test_default_mapping_is_a_win_in_the_window(self):
        self.assertEqual(ef.status(["2025-11-02"], SNAP), "client")
        self.assertEqual(ef.status(["2025-11-01"], SNAP), "former")
        self.assertEqual(ef.status([], SNAP), "prospect")

    def test_window_is_a_parameter(self):
        self.assertEqual(ef.status(["2025-11-01"], SNAP, active_days=400), "client")
        self.assertEqual(ef.status(["2026-10-01"], SNAP, active_days=10), "former")

    def test_operator_list_replaces_the_window_and_needs_a_win(self):
        self.assertEqual(ef.status(["2020-01-01"], SNAP, active_company=True), "client")
        self.assertEqual(ef.status(["2026-10-01"], SNAP, active_company=False), "former")
        self.assertEqual(ef.status([], SNAP, active_company=True), "prospect")


class StagesTest(unittest.TestCase):
    def test_closed_stages_come_from_the_metadata_not_the_label(self):
        self.assertEqual(ef.closed_kinds(PIPES), {"s3": "won", "s4": "lost"})
        renamed = [{"label": "P", "stages": [stage("a", "Gone", "won"), stage("b", "Closed Won")]}]
        self.assertEqual(ef.closed_kinds(renamed), {"a": "won"})

    def test_main_company_primary_first(self):
        self.assertEqual(ef.main_company("d", {"d": [{"id": "1", "labels": []}, {"id": "2", "labels": ["Primary"]}]}), "2")
        self.assertEqual(ef.main_company("d", {"d": [{"id": "1", "labels": []}]}), "1")
        self.assertIsNone(ef.main_company("d", {}))


class CleaningTest(unittest.TestCase):
    def test_company_names(self):
        cases = {"NORDWIND (Nord) S.A. ": "Nordwind (Nord)", "ZEPHYR SAS": "Zephyr", "NORTHBAY ADVISORY": "Northbay Advisory",
                 "Brightfield Holdings Limited": "Brightfield Holdings", "Café Lumière": "Café Lumière", "LE COMPTOIR": "Le Comptoir",
                 "qzX Partners": "qzX Partners"}
        for name, want in cases.items():
            self.assertEqual(ef.display_name(name), want, name)

    def test_italian_company_names(self):
        cases = {"BIANCHI SRLS": "Bianchi", "Bianchi S.r.l.s.": "Bianchi", "Verdi Mario & C. snc": "Verdi Mario & C.",
                 "Verdi Mario & C. S.n.c.": "Verdi Mario & C.", "Neri S.a.s.": "Neri"}
        for name, want in cases.items():
            self.assertEqual(ef.display_name(name), want, name)

    def test_deal_label_drops_a_dotted_italian_legal_form(self):
        rossi = ef.company_tokens(["Rossi Srl"], "rossi.example")
        self.assertEqual(ef.deal_label("Rossi S.r.l. - Consulenza 2026", rossi, None), "Consulenza 2026")
        self.assertEqual(ef.deal_label("Rossi S.n.c. - Consulenza 2026", rossi, None), "Consulenza 2026")

    def test_person_names_put_the_surname_typed_in_capitals_last(self):
        self.assertEqual(ef.person_name("Odile", "BRANT"), "Odile Brant")
        self.assertEqual(ef.person_name("VOSS", "Ilka"), "Ilka Voss")
        self.assertEqual(ef.person_name("Jean-Luc", "Du Rivage"), "Jean-Luc Du Rivage")
        self.assertEqual(ef.person_name(None, None), "")

    def test_cities(self):
        cases = {"Port Verel cedex": "Port Verel", "Veltria-4E-Arrondissement": "Veltria", "KORVIN TPO 0001": "Korvin", "Estmark 2": "Estmark",
                 "LE MARDOUX": "Le Mardoux", "Saint-Orvane": "Saint-Orvane"}
        for name, want in cases.items():
            self.assertEqual(ef.city_name(name), want, name)

    def test_about_and_employees(self):
        self.assertEqual(ef.about("Nordwind runs regional ferries. It has 12 vessels."), "Nordwind runs regional ferries.")
        self.assertEqual(ef.about("x" * 300), "")
        self.assertEqual(ef.about(None), "")
        self.assertEqual(ef.employees_phrase("25000"), "more than 10,000 employees")
        self.assertEqual(ef.employees_phrase("1450"), "about 1,450 employees")
        self.assertEqual(ef.employees_phrase(""), "")

    def test_deal_label_drops_the_company_and_the_offer(self):
        nw = ef.company_tokens(["Nordwind"], "nordwind.example")
        self.assertEqual(ef.deal_label("Nordwind - SUPPLY CHAIN FOR REGIONAL LEADS (Wave 2)", nw, "Team Training"), "Supply Chain for Regional Leads (Wave 2)")
        self.assertEqual(ef.deal_label("Nordwind - Team Training Lisbon 25", nw, "Team Training"), "Lisbon 25")
        self.assertEqual(ef.deal_label("Team Training Nordwind", nw, "Team Training"), "")
        self.assertEqual(ef.deal_label(" Team Training", nw, "Team Training"), "")
        self.assertEqual(ef.deal_label("Nordwind - Invoice 2 of 3", nw, None), "")

    def test_a_label_naming_a_private_person_is_left_out_by_the_scope_pattern(self):
        nw = ef.company_tokens(["Nordwind"], "nordwind.example")
        label = "Nordwind - KIT ARDENT - Enrolment 2026"
        self.assertEqual(ef.deal_label(label, nw, None, r"(?i)\benrolment\b"), "")
        self.assertIn("Enrolment", ef.deal_label(label, nw, None))


class AccountsTest(unittest.TestCase):
    def setUp(self):
        deals = [rec(10, dealname="Brightfield - Data Audit", dealstage="s3", dealtype="audit", amount="8400", closedate="2025-11-01T00:00:00Z",
                     createdate="2025-06-01T00:00:00Z", hubspot_owner_id="1", deal_currency_code="EUR"),
                 rec(11, dealname="Brightfield - Route Planner", dealstage="s1", dealtype="training", createdate="2026-01-10T00:00:00Z",
                     closedate="2026-03-01T00:00:00Z", hubspot_owner_id="1"),
                 rec(12, dealname="Ownco - New Deal", dealstage="s1", createdate="2026-01-10T00:00:00Z"),
                 rec(13, dealname="Lumen Finance - Team Training", dealstage="s4", dealtype="training", createdate="2025-01-01T00:00:00Z",
                     closedate="2025-05-01T00:00:00Z", hs_v2_date_entered_s2="2025-03-01T00:00:00Z", hs_v2_date_entered_s4="2025-05-01T00:00:00Z", hubspot_owner_id="1"),
                 rec(14, dealname="Renewal", dealstage="r1", createdate="2026-02-01T00:00:00Z")]
        companies = [rec(1, name="BRIGHTFIELD SE", domain="brightfield.example", linkedin_company_page="https://www.linkedin.com/company/brightfield-uk-branch",
                         description="Brightfield is a regional freight operator. It has 900 depots."),
                     rec(2, name="BRIGHTFIELD SCA"), rec(3, name="Ownco", domain="ownco.example"),
                     rec(4, name="LUMEN FINANCE SA", industry="INSURANCE", numberofemployees="25000", city="Port Verel cedex", country="Spain"),
                     rec(7, name="Quartz", domain="quartz.example")]
        dco = {"10": [{"id": "1", "labels": ["Primary"]}], "11": [{"id": "2", "labels": ["Primary"]}], "12": [{"id": "3", "labels": ["Primary"]}],
               "13": [{"id": "4", "labels": []}], "14": [{"id": "7", "labels": ["Primary"]}]}
        dc = {"10": [{"id": "100", "labels": []}, {"id": "101", "labels": []}, {"id": "103", "labels": []}], "11": [{"id": "100", "labels": []}],
              "13": [{"id": "102", "labels": []}]}
        contacts = [rec(100, firstname="Mira", lastname="VANTREE", jobtitle="Head of Learning", buying_role="Committee.L&D", email="mira@brightfield.example",
                        phone="+00 1 00 00 00 00"),
                    rec(101, firstname="Ravi", lastname="Teller", jobtitle="Sales", email="ravi@ownco.example"),
                    rec(102, firstname="Tom", lastname="Ibarra", jobtitle="Chief Data Officer", email="tom@lumen.example"),
                    rec(103, firstname="Pia", lastname="Hollin", buying_role="Committee.Data")]
        self.raw = raw(deals, companies, dco, dc, contacts)
        self.accs = {a["slug"]: a for a in ef.accounts(self.raw, SCOPE, reviewed="2026-11-03")}

    def test_colliding_slugs_merge_and_own_company_drops(self):
        self.assertEqual(sorted(self.accs), ["brightfield", "lumen-finance", "quartz"])
        self.assertEqual(self.accs["brightfield"]["company_ids"], ["1", "2"])
        self.assertEqual(len(self.accs["brightfield"]["deals"]), 2)
        self.assertEqual(self.accs["brightfield"]["status"], "former")
        self.assertEqual(self.accs["lumen-finance"]["status"], "prospect")

    def test_every_company_left_out_is_counted_by_reason(self):
        deals = self.raw["deals"] + [rec(30, dealname="x", dealstage="s1", createdate="2026-02-01T00:00:00Z"),
                                     rec(31, dealname="y", dealstage="s1", createdate="2026-02-01T00:00:00Z"),
                                     rec(32, dealname="z", dealstage="s1", createdate="2026-02-01T00:00:00Z")]
        companies = self.raw["companies"]["records"] + [rec(9, name="Inbox Label", domain="yahoo.co.uk")]
        dco = dict(self.raw["assoc-deals-companies"], **{"30": [{"id": "9", "labels": []}], "31": [{"id": "999", "labels": []}]})
        out = ef.excluded(dict(self.raw, deals=deals, companies={"records": companies}, **{"assoc-deals-companies": dco}), SCOPE)
        self.assertEqual(out["the company's own record"], {"companies": 1, "deals": 1})
        self.assertEqual(out["personal mail domain"], {"companies": 1, "deals": 1})
        self.assertEqual(out["main company not in the snapshot"], {"companies": 1, "deals": 1})
        self.assertEqual(out["deal with no company"], {"companies": 0, "deals": 1})

    def test_a_personal_mail_domain_is_no_organisation(self):
        deals = self.raw["deals"] + [rec(20, dealname="Label", dealstage="s1", createdate="2026-02-01T00:00:00Z")]
        companies = self.raw["companies"]["records"] + [rec(9, name="Inbox Label", domain="yahoo.co.uk")]
        dco = dict(self.raw["assoc-deals-companies"], **{"20": [{"id": "9", "labels": []}]})
        accs = {a["slug"] for a in ef.accounts(dict(self.raw, deals=deals, companies={"records": companies}, **{"assoc-deals-companies": dco}), SCOPE)}
        self.assertNotIn("inbox-label", accs)

    def test_own_domains_come_from_the_scope(self):
        other = dict(SCOPE, own_domains=[])
        self.assertIn("ownco", {a["slug"] for a in ef.accounts(self.raw, other)})

    def test_page_reads_like_an_account_page(self):
        page = ef.render_page(self.accs["lumen-finance"])
        self.assertIn('description: "Lumen Finance: prospect for Team Training"', page)
        self.assertIn("## Summary\nInsurance, more than 10,000 employees. Based in Port Verel, Spain.\n", page)
        self.assertIn("## Relevance\nWorked between 2025-01-01 and 2025-05-01 for Team Training: one deal lost, none won.", page)
        self.assertIn("## State\nAs of 2026-11-02. A prospect, never won, nothing open.", page)
        self.assertIn("Waiting for:\n- /\n", page)
        bf = ef.render_page(self.accs["brightfield"])
        self.assertIn('## Summary\n"Brightfield is a regional freight operator."\n\n## Relevance', bf)
        self.assertIn('description: "Brightfield: former client, Data Audit"', bf)
        self.assertIn("A former client: a Data Audit deal won on 2025-11-01, 8,400 EUR where an amount is recorded, and nothing won since.", bf)

    def test_page_has_the_four_sections_of_the_template_and_nothing_else(self):
        for a in self.accs.values():
            page = ef.render_page(a)
            self.assertEqual([l for l in page.splitlines() if l.startswith("## ")], ["## Summary", "## Relevance", "## Anchors", "## State"])
            for gone in ("What we know", "Identity anchors", "Who they are", "Why they matter", "latest.md"):
                self.assertNotIn(gone, page)

    def test_state_carries_no_crm_field(self):
        """State rule 3 of 03-entities/CLAUDE.md: no owner, amount or close date, a stage in words at most."""
        page = ef.render_page(self.accs["brightfield"])
        state = page[page.index("## State"):]
        for field in ("Owner", "Ada Quill", "EUR", "close date"):
            self.assertNotIn(field, state)

    def test_location_outside_the_territories_is_left_out(self):
        acc = dict(self.accs["lumen-finance"], country="Brazil", in_territory=False)
        self.assertNotIn("Brazil", ef.render_page(acc))
        self.assertNotIn("Port Verel", ef.render_page(acc))
        self.assertIn("Insurance", ef.render_page(acc))

    def test_anchors_follow_the_template_and_carry_no_social_url(self):
        page = ef.render_page(self.accs["brightfield"])
        self.assertIn("## Anchors\n\n    linkedin:\n    domain:    brightfield.example\n    crm:       hubspot:1\n    crm:       hubspot:2\n", page)
        self.assertNotIn("linkedin.com", page)
        other = ef.accounts(self.raw, dict(SCOPE, crm="pipedrive"))
        self.assertIn("    crm:       pipedrive:1\n    crm:       pipedrive:2\n", ef.render_page({a["slug"]: a for a in other}["brightfield"]))

    def test_source_page_is_built_from_the_scope_date_and_crm(self):
        page = ef.render_page(self.accs["lumen-finance"])
        self.assertIn("source: hubspot:company_4, [[09-sources/research/2026-11-02-hubspot-crm-analysis.md]] -->", page)
        self.assertIn("observed: 2026-11-02", page)
        self.assertIn("last-reviewed: 2026-11-03", page)

    def test_archived_company_owner_gives_way_to_the_newest_deal_owner(self):
        r = dict(self.raw, owners=self.raw["owners"] + [{"id": "9", "firstName": "Sol", "lastName": "Marrow", "archived": True}])
        r["companies"] = {"records": [dict(c, properties=dict(c["properties"], hubspot_owner_id="9")) for c in r["companies"]["records"]]}
        self.assertEqual({a["slug"]: a for a in ef.accounts(r, SCOPE)}["lumen-finance"]["owner"], "Ada Quill")

    def test_history_carries_a_fact_row_for_what_summary_says(self):
        text = ef.render_history(self.accs["lumen-finance"])
        self.assertIn("- 2026-11-02 [fact] Insurance, more than 10,000 employees. Based in Port Verel, Spain. | src: hubspot:company_4", text)
        self.assertLess(text.index("[fact]"), text.index("[outcome]"))
        self.assertIn('- 2026-11-02 [fact] "Brightfield is a regional freight operator." | src: hubspot:company_1, hubspot:company_2',
                      ef.render_history(self.accs["brightfield"]))
        self.assertIn("six typed kinds", text)

    def test_every_history_row_is_one_of_the_six_kinds_with_a_pointer(self):
        import re
        for a in self.accs.values():
            for line in ef.render_history(a).splitlines():
                if line.startswith("- 2"):
                    self.assertRegex(line, r"^- \d{4}-\d{2}-\d{2} \[(signal|action|feedback|outcome|decision|fact)\] .* \| src: \S")

    def test_history_lines_are_events_in_words(self):
        text = ef.render_history(self.accs["brightfield"])
        self.assertIn("- 2026-01-10 [action] Opened a Team Training deal, Route Planner. Owner Ada Quill. | src: hubspot:deal_11", text)
        self.assertIn("- 2025-11-01 [outcome] Won a Data Audit deal, 8,400 EUR, opened 2025-06-01. Owner Ada Quill. | src: hubspot:deal_10", text)
        self.assertLess(text.index("2026-01-10 [action]"), text.index("2025-11-01 [outcome]"))
        self.assertIn("[outcome] Lost a Team Training deal, last at Proposal, opened 2025-01-01.", ef.render_history(self.accs["lumen-finance"]))

    def test_a_deal_in_another_pipeline_of_the_scope_is_not_a_sale(self):
        q = self.accs["quartz"]
        self.assertEqual(q["status"], "prospect")
        self.assertIn("[action] Opened a deal in the Renewals pipeline for Renewal.", ef.render_history(q))
        self.assertIn("- A deal in the Renewals pipeline for Renewal: its next step, not recorded, from its owner in the CRM.", ef.render_page(q))

    def test_waiting_for_names_each_open_deal_and_no_file_holds_a_fourth_layer(self):
        page = ef.render_page(self.accs["brightfield"])
        self.assertIn("Waiting for:\n- The Team Training deal Route Planner: a next step or a close as lost, from its owner, silent since 2026-01-10.\n", page)
        self.assertIn("A former client, one deal open, the most advanced at Qualified.", page)
        for st in ef.STATUSES:
            self.assertEqual(sorted(ef.files(dict(self.accs["brightfield"], status=st))), ["brightfield.md", "history.md", "org-chart.md"])

    def test_waiting_for_holds_two_lines_at_most(self):
        deals = [rec(40 + i, dealname=f"Quartz - Pilot {i}", dealstage="s1", createdate=f"2026-10-0{i + 1}T00:00:00Z") for i in range(4)]
        r = raw(deals, [rec(7, name="Quartz", domain="quartz.example")], {str(40 + i): [{"id": "7", "labels": ["Primary"]}] for i in range(4)})
        page = ef.render_page(ef.accounts(r, SCOPE)[0])
        lines = page[page.index("Waiting for:"):].splitlines()[1:]
        self.assertEqual(len([l for l in lines if l.startswith("- ")]), 2)
        self.assertIn("- The three other open deals: their next steps, from their owners in the CRM.", lines)

    def test_an_active_client_links_its_delivery_report_when_it_exists(self):
        acc = dict(self.accs["brightfield"], status="client")
        with tempfile.TemporaryDirectory() as brain:
            self.assertNotIn("04-customers", ef.files(acc, brain)["brightfield.md"])
            os.makedirs(os.path.join(brain, "04-customers", "brightfield", "management"))
            open(os.path.join(brain, "04-customers", "brightfield", "management", "latest.md"), "w").close()
            self.assertIn("Delivery: [[04-customers/brightfield/management/latest.md]].", ef.files(acc, brain)["brightfield.md"])

    def test_org_chart_from_the_second_person_and_never_a_contact_detail(self):
        self.assertIsNone(ef.render_org_chart(self.accs["lumen-finance"]))
        text = ef.render_org_chart(self.accs["brightfield"])
        self.assertIn("- Mira Vantree (Head of Learning), HR and talent, director level, on 2 of its 2 deals.", text)
        self.assertIn("- Pia Hollin, no job title in the CRM, filed under Data, on 1 of its 2 deals.", text)
        self.assertNotIn("Ravi Teller", text)
        for leak in ("@", "+00", "linkedin.com/in"):
            self.assertNotIn(leak, text)

    def test_pages_carry_ground_and_no_em_dash(self):
        for a in self.accs.values():
            page = ef.render_page(a)
            self.assertIn("<!-- ground-default: observed: 2026-11-02 | status: active | trust: candidate | weight: 0.9 | source: hubspot:company_", page)
            for text in (page, ef.render_history(a), ef.render_org_chart(a) or ""):
                self.assertNotRegex(text, "[\u2014\u2013]")

    def test_judgment_rules_on_what_the_crm_holds(self):
        deals = self.raw["deals"] + [rec(21, dealname="Training", dealstage="s1", dealtype="training", createdate="2026-02-01T00:00:00Z")]
        companies = self.raw["companies"]["records"] + [
            rec(5, name="Pallas Stores", domain="pallas.example", city="Lima", country="Peru", description="We keep every team moving forward, every single day, for everyone.")]
        dco = dict(self.raw["assoc-deals-companies"], **{"21": [{"id": "5", "labels": []}]})
        accs = {a["slug"]: a for a in ef.accounts(dict(self.raw, deals=deals, companies={"records": companies}, **{"assoc-deals-companies": dco}), SCOPE)}
        page = ef.render_page(accs["pallas-stores"])
        self.assertNotIn("Lima", page)
        self.assertNotIn("We keep every team", page)

    def test_description_fits_sixty_chars(self):
        for a in self.accs.values():
            for text in filter(None, (ef.render_page(a), ef.render_history(a), ef.render_org_chart(a))):
                desc = [l for l in text.splitlines() if l.startswith("description: ")][0]
                self.assertLessEqual(len(desc[len('description: "'):-1]), 60, desc)

    def test_mapping_parameters_move_the_status(self):
        by = lambda **k: {a["slug"]: a["status"] for a in ef.accounts(self.raw, SCOPE, **k)}
        self.assertEqual(by()["brightfield"], "former")
        self.assertEqual(by(active_days=400)["brightfield"], "client")
        self.assertEqual(by(active_ids={"2"})["brightfield"], "client")
        self.assertEqual(by(active_ids={"4"})["lumen-finance"], "prospect")

    def test_three_first_is_one_per_status_where_it_exists(self):
        picked = ef.three_first(list(self.accs.values()))
        self.assertEqual([a["status"] for a in picked], ["former", "prospect"])
        self.assertEqual(picked[1]["slug"], "lumen-finance")


class RenamedStagesTest(unittest.TestCase):
    def test_the_closed_kinds_are_the_audits_and_read_the_metadata(self):
        import crmprofile
        self.assertIs(ef.closed_kinds, crmprofile.closed_kinds)

    def test_a_lost_stage_with_a_non_default_id_is_not_the_stage_before_the_loss(self):
        pipes = [{"label": "New Business", "stages": [stage("a1", "Intro"), stage("k77", "Signed", "won"), stage("k78", "Gone cold", "lost")]}]
        deals = [rec(1, dealname="Zinc - Pilot", dealstage="k78", createdate="2026-01-01T00:00:00Z", closedate="2026-03-01T00:00:00Z",
                     hs_v2_date_entered_a1="2026-01-01T00:00:00Z", hs_v2_date_entered_k78="2026-03-01T00:00:00Z"),
                 rec(2, dealname="Ember - Pilot", dealstage="k78", createdate="2026-01-01T00:00:00Z", closedate="2026-03-01T00:00:00Z",
                     hs_v2_date_entered_a1="2026-01-01T00:00:00Z", hs_v2_date_entered_k77="2026-02-01T00:00:00Z", hs_v2_date_entered_k78="2026-03-01T00:00:00Z")]
        r = dict(raw(deals, [rec(1, name="Zinc", domain="zinc.example"), rec(2, name="Ember", domain="ember.example")],
                     {"1": [{"id": "1", "labels": ["Primary"]}], "2": [{"id": "2", "labels": ["Primary"]}]}), pipelines=pipes)
        accs = {a["slug"]: a for a in ef.accounts(r, SCOPE)}
        self.assertIn("Lost a deal, Pilot, last at Intro, opened 2026-01-01.", ef.render_history(accs["zinc"]))
        self.assertIn("recorded as won and then moved to lost", ef.render_history(accs["ember"]))


class WriteTest(unittest.TestCase):
    def test_a_status_never_moves_the_folder(self):
        """One home per company, 03-entities/org/{slug}/: a prospect that becomes a client keeps its folder."""
        acc = {a["slug"]: a for a in ef.accounts(raw(
            [rec(1, dealname="Zinc - Pilot", dealstage="s1", createdate="2026-01-01T00:00:00Z")], [rec(1, name="Zinc", domain="zinc.example")],
            {"1": [{"id": "1", "labels": ["Primary"]}]}), SCOPE)}["zinc"]
        with tempfile.TemporaryDirectory() as brain:
            ef.write(acc, brain)
            for st in ef.STATUSES:
                self.assertEqual(ef.home(dict(acc, status=st), brain), os.path.join(brain, "03-entities", "org", "zinc"))
            with self.assertRaises(FileExistsError):
                ef.write(acc, brain)
            ef.write(acc, brain, replace=True)
            self.assertEqual(sorted(os.listdir(os.path.join(brain, "03-entities/org"))), ["zinc"])
            self.assertFalse(os.path.exists(os.path.join(brain, "03-entities/org/accounts")))

    def test_write_refuses_an_existing_page_and_replace_rewrites_it(self):
        acc = {a["slug"]: a for a in ef.accounts(raw(
            [rec(1, dealname="Zinc - Pilot", dealstage="s1", createdate="2026-01-01T00:00:00Z")], [rec(1, name="Zinc", domain="zinc.example")],
            {"1": [{"id": "1", "labels": ["Primary"]}]}), SCOPE)}["zinc"]
        with tempfile.TemporaryDirectory() as brain:
            paths = ef.write(acc, brain)
            self.assertIn("03-entities/org/zinc/zinc.md", paths)
            with self.assertRaises(FileExistsError):
                ef.write(acc, brain)
            self.assertEqual(ef.write(acc, brain, replace=True), paths)


class SharedLogicTest(unittest.TestCase):
    def test_the_audit_modules_are_imported_not_copied(self):
        import scope, crmprofile, people
        audit = os.path.realpath(ef.AUDIT_SCRIPTS)
        self.assertTrue(os.path.isfile(os.path.join(audit, "scope.py")))
        for mod in (scope, crmprofile, people):
            self.assertEqual(os.path.dirname(os.path.realpath(mod.__file__)), audit, mod.__name__)
        for name in ("scope.py", "crmprofile.py", "people.py"):
            self.assertFalse(os.path.exists(os.path.join(HERE, name)))


def snapshot_files():
    return {"pipelines": PIPES,
            "deals": [rec(1, dealname="Zinc - Pilot", dealstage="s1", dealtype="training", createdate="2026-01-01T00:00:00Z"),
                      rec(2, dealname="Ember", dealstage="s2", createdate="2026-01-02T00:00:00Z")],
            "companies": {"records": [rec(1, name="Zinc", domain="zinc.example"), rec(2, name="Ember", domain="ember.example")]},
            "contacts": [], "owners": [],
            "assoc-deals-companies": {"1": [{"id": "1", "labels": ["Primary"]}], "2": [{"id": "2", "labels": []}]},
            "assoc-deals-contacts": {}}


def cli_snapshot(d: str, with_source: bool = True):
    """A snapshot, its scope and a brain in d; the brain holds the audit's source page unless with_source is false.
    Returns the brain path and a runner of the script on them."""
    day = os.path.join(d, "snap")
    os.makedirs(os.path.join(day, "raw"))
    os.makedirs(os.path.join(day, "schema"))
    for name, data in snapshot_files().items():
        with open(os.path.join(day, "raw", f"{name}.json"), "w") as f:
            json.dump(data, f)
    with open(os.path.join(day, "schema", "schema.json"), "w") as f:
        json.dump({"objects": {"deals": {"properties": [{"name": "dealtype", "options": [{"value": "training", "label": "Team Training"}]}]},
                               "companies": {"properties": []}}}, f)
    sc = os.path.join(d, "scope.json")
    with open(sc, "w") as f:
        json.dump({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                   "snapshot_date": "2026-11-02", "data_dir": day, "own_domains": []}, f)
    brain = os.path.join(d, "brain")
    os.makedirs(os.path.join(brain, "09-sources", "research"))
    if with_source:
        with open(os.path.join(brain, "09-sources", "research", "2026-11-02-hubspot-crm-analysis.md"), "w") as f:
            f.write("# The audit source\n")
    run = lambda *x: subprocess.run([sys.executable, os.path.join(HERE, "entities_from_crm.py"), sc, "--brain", brain, *x],
                                    capture_output=True, text=True)
    return brain, run


class CliTest(unittest.TestCase):
    def test_write_refuses_without_source(self):
        """No audit source page for the snapshot date: STOP: no source, and nothing is written, whatever the write flag."""
        with tempfile.TemporaryDirectory() as d:
            brain, run = cli_snapshot(d, with_source=False)
            self.assertEqual(run("--first-three").returncode, 0)
            for flags in (("--first-three", "--write"), ("--write-all",), ("--write", "ember")):
                out = run(*flags)
                self.assertNotEqual(out.returncode, 0, flags)
                self.assertIn("STOP: no source", out.stderr, flags)
                self.assertIn("09-sources/research/2026-11-02-hubspot-crm-analysis.md", out.stderr, flags)
            self.assertFalse(os.path.exists(os.path.join(brain, "03-entities")))

    def test_cli_lists_then_writes_three_first_then_the_rest(self):
        with tempfile.TemporaryDirectory() as d:
            brain, run = cli_snapshot(d)
            first = run("--first-three")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn("prospect   ember", first.stdout)
            self.assertIn("2 accounts", first.stdout)
            self.assertIn("excluded, no page:", first.stdout)
            self.assertFalse(os.path.exists(os.path.join(brain, "03-entities")))
            self.assertEqual(run("--first-three", "--write").returncode, 0)
            self.assertTrue(os.path.exists(os.path.join(brain, "03-entities/org/ember/ember.md")))
            refused = run("--write-all", "--replace")
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("never --write-all", refused.stderr)
            rest = run("--write-all")
            self.assertIn("skipped, a page already exists: ['ember']", rest.stderr)
            self.assertTrue(os.path.exists(os.path.join(brain, "03-entities/org/zinc/zinc.md")))


class PerAccountGuardTest(unittest.TestCase):
    def test_one_account_that_fails_does_not_stop_the_others(self):
        """The render of one account raises: its failure is reported with the reason, it leaves no folder, the others are written."""
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            brain, _ = cli_snapshot(d)
            real = ef.files

            def files(acc, *rest):
                if acc["slug"] == "ember":
                    raise ValueError("a field the render cannot read")
                return real(acc, *rest)
            err = io.StringIO()
            ef.files = files
            try:
                with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaises(SystemExit) as e:
                        ef.main(["entities_from_crm.py", os.path.join(d, "scope.json"), "--brain", brain, "--write-all"])
            finally:
                ef.files = real
            self.assertEqual(e.exception.code, 1)
            self.assertIn("FAILED: ember, ValueError: a field the render cannot read", err.getvalue())
            self.assertIn("1 failed", err.getvalue())
            self.assertTrue(os.path.exists(os.path.join(brain, "03-entities/org/zinc/zinc.md")))
            self.assertFalse(os.path.exists(os.path.join(brain, "03-entities/org/ember")))


class StageRankTest(unittest.TestCase):
    def test_the_most_advanced_stage_reads_display_order(self):
        """The stages come in a list order unlike their display order: the most advanced open deal is read from displayOrder."""
        pipes = [{"label": "New Business", "stages": [dict(stage("s2", "Proposal"), displayOrder=2), dict(stage("s1", "Qualified"), displayOrder=0),
                                                       dict(stage("s5", "Demo"), displayOrder=1), dict(stage("s3", "Signed", "won"), displayOrder=3)]}]
        deals = [rec(1, dealname="Ember - Pilot", dealstage="s1", createdate="2026-01-01T00:00:00Z"),
                 rec(2, dealname="Ember - Rollout", dealstage="s2", createdate="2026-01-02T00:00:00Z")]
        r = dict(raw(deals, [rec(1, name="Ember", domain="ember.example")], {"1": [{"id": "1", "labels": ["Primary"]}], "2": [{"id": "1", "labels": ["Primary"]}]}),
                 pipelines=pipes)
        page = ef.render_page(ef.accounts(r, SCOPE, reviewed="2026-11-03")[0])
        self.assertIn("the most advanced at Proposal", page)


class OutOfScopeContactTest(unittest.TestCase):
    def test_an_out_of_scope_contact_never_reaches_the_org_chart(self):
        """A job seeker sits on a closed deal beside the buyer: marked out of scope, it is listed nowhere and does not count as the
        second person that gives birth to org-chart.md."""
        deals = [rec(13, dealname="Lumen Finance - Team Training", dealstage="s4", dealtype="training", createdate="2025-01-01T00:00:00Z",
                     closedate="2025-05-01T00:00:00Z", hubspot_owner_id="1")]
        companies = [rec(4, name="LUMEN FINANCE SA", country="Spain")]
        r = raw(deals, companies, {"13": [{"id": "4", "labels": ["Primary"]}]},
                {"13": [{"id": "102", "labels": []}, {"id": "104", "labels": []}]},
                [rec(102, firstname="Tom", lastname="Ibarra", jobtitle="Chief Data Officer", contact_segment="buyer"),
                 rec(104, firstname="Noa", lastname="Pell", jobtitle="Applicant", contact_segment="job_seeker")])
        unmarked = ef.accounts(r, SCOPE, reviewed="2026-11-03")[0]
        self.assertIsNotNone(ef.render_org_chart(unmarked))
        marked = dict(SCOPE, contact_filter=[{"propertyName": "contact_segment", "operator": "EQ", "value": "buyer"}],
                      out_of_scope_contact_values=["job_seeker"])
        a = ef.accounts(r, marked, reviewed="2026-11-03")[0]
        self.assertEqual([p["name"] for p in a["people"]], ["Tom Ibarra"])
        self.assertIsNone(ef.render_org_chart(a))
        self.assertNotIn("Noa Pell", "".join(ef.files(a).values()))


if __name__ == "__main__":
    unittest.main()
