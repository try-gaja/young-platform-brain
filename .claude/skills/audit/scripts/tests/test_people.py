import unittest
import scope
from people import roles, seniority, function, deal_level, carried_table, combos, agreement, deal_keys, repeat_contacts, people, summary

def rec(i, **p):
    return {"id": str(i), "properties": p}

PREFIXES = ["North.Committee.", "South.Committee.", "Committee."]
ROLE_TO_FUNCTION = {"L&D": "HR and Talent", "Platform": "Data, AI and Digital", "Board": "General management"}

class PeopleTest(unittest.TestCase):
    def test_roles_split_and_strip(self):
        self.assertEqual(roles("Committee.Platform;Committee.L&D", PREFIXES), ["Platform", "L&D"])
        self.assertEqual(roles("North.Committee.Field-Operations", PREFIXES), ["Field Operations"])
        self.assertEqual(roles("South.Committee.Regional Buyer Sponsor", PREFIXES), ["Regional Buyer Sponsor"])
        self.assertEqual(roles(None, PREFIXES), [])
        self.assertEqual(roles("Committee.Platform", []), ["Committee.Platform"])

    def test_seniority_from_title(self):
        cases = {
            "Chief Revenue Officer (Vice President)": "C-level",
            "Founder & CFO": "C-level",
            "Directeur général délégué": "C-level",
            "Président Région Sud": "C-level",
            "Managing Director and Partner": "C-level",
            "SVP Operations": "VP",
            "Vice President Supply Chain EMEA": "VP",
            "DRH groupe": "Director or Head",
            "Head of Analytics / Dir. Analytics": "Director or Head",
            "Directeur de la logistique": "Director or Head",
            "Responsable achats": "Manager or Lead",
            "Lead Platform Team": "Manager or Lead",
            "Chef de projet budget": "Manager or Lead",
            "Payroll specialist": "Individual contributor",
        }
        for title, want in cases.items():
            self.assertEqual(seniority(title, None), want, title)
        self.assertEqual(seniority("", "director"), "Director or Head")
        self.assertEqual(seniority(None, None), "(no title)")

    def test_function_from_title(self):
        cases = {
            "Directeur des relations sociales RH": "HR and Talent",
            "HR systems & analytics manager": "HR and Talent",
            "Head of talent acquisition Iberia": "HR and Talent",
            "Responsable plan de formation": "HR and Talent",
            "Directeur innovation data & IA": "Data, AI and Digital",
            "Chief data & AI officer": "Data, AI and Digital",
            "Directrice du numerique": "Data, AI and Digital",
            "Directeur des ressources humaines": "HR and Talent",
            "Lead, artificial intelligence": "Data, AI and Digital",
            "IS portfolio manager": "Data, AI and Digital",
            "IT support expert": "Data, AI and Digital",
            "Founder & CFO": "Finance",
            "Chef de projet budget": "Finance",
            "CMO": "Marketing and Sales",
            "Directeur business development export": "Marketing and Sales",
            "CEO": "General management",
            "Directeur général": "General management",
            "Project manager": "Other",
            "Facility planning lead": "Other",
        }
        for title, want in cases.items():
            self.assertEqual(function(title), want, title)
        self.assertEqual(function(None), "(no title)")

    def test_deal_level_takes_highest(self):
        self.assertEqual(deal_level(["Manager or Lead", "VP", "(no title)"]), "VP")
        self.assertEqual(deal_level(["(no title)"]), "(no titled contact)")
        self.assertEqual(deal_level([]), "(no contact)")

    def test_carried_table_counts_a_deal_once_per_value(self):
        deals = [(["L&D", "L&D", "Platform"], "won"), (["L&D"], "lost"), ([], "won")]
        t = carried_table(deals)
        self.assertEqual(t["L&D"], {"won": 1, "lost": 1, "win_rate": 0.5})
        self.assertEqual(t["Platform"], {"won": 1, "lost": 0, "win_rate": 1.0})
        self.assertEqual(t["(none)"], {"won": 1, "lost": 0, "win_rate": 1.0})

    def test_combos_only_on_multi_contact_deals(self):
        deals = [([["L&D"], ["Board"]], "won"), ([["Board"], ["L&D"]], "lost"), ([["L&D"]], "won")]
        self.assertEqual(combos(deals), {"Board + L&D": {"won": 1, "lost": 1, "win_rate": 0.5}})

class ReviewFixTest(unittest.TestCase):
    """One test per finding of the review of the people phase."""

    def test_1_department_names_are_unclassified_and_partner_is_c_level(self):
        self.assertEqual(seniority("Partner", None), "C-level")
        self.assertEqual(seniority("Partner development manager, Spain", None), "Manager or Lead")
        for t in ("Data", "ops", "L&D", "x7c19e0", "Relations écoles", "Data & strategy @ Kestrel"):
            self.assertEqual(seniority(t, None), "(unclassified)", t)
        for t in ("Payroll specialist", "Account executive", "Programme management officer",
                  "International logistics coordinator", "Analyste de données", "Ingénieur civil", "IT support expert", "HRBP"):
            self.assertEqual(seniority(t, None), "Individual contributor", t)
        self.assertEqual(deal_level(["(unclassified)", "(no title)"]), "(unclassified)")

    def test_2_agreement_counts_contacts_and_maps_the_scope_roles(self):
        ppl = [{"roles": ["L&D", "Platform"], "function": "Data, AI and Digital"},
               {"roles": ["Board"], "function": "General management"},
               {"roles": ["Others"], "function": "Other"},
               {"roles": ["L&D"], "function": "(no title)"},
               {"roles": ["L&D"], "function": "Finance"}]
        self.assertEqual(agreement(ppl, ROLE_TO_FUNCTION), {"contacts": 3, "agree": 2})
        self.assertEqual(agreement(ppl, {}), {"contacts": 0, "agree": 0})

    def test_3_role_combos_keep_contacts_with_no_role(self):
        deals = [([["L&D"], []], "won"), ([["Platform"]], "lost"), ([[], []], "lost")]
        self.assertEqual(combos(deals), {"(none) + L&D": {"won": 1, "lost": 0, "win_rate": 1.0},
                                         "(none)": {"won": 0, "lost": 1, "win_rate": 0.0}})

    def test_4_marketing_before_digital_and_vice_president_out_of_management(self):
        self.assertEqual(function("Directrice marketing, clients et digital"), "Marketing and Sales")
        self.assertEqual(function("Responsable marketing digital"), "Marketing and Sales")
        self.assertEqual(function("Data lead, marketing and sales"), "Data, AI and Digital")
        self.assertEqual(function("Chief digital officer"), "Data, AI and Digital")
        self.assertEqual(function("Vice President Supply Chain EMEA"), "Other")

    def test_6_titles_missed_on_open_deals(self):
        self.assertEqual((seniority("CDO", None), function("CDO")), ("C-level", "Data, AI and Digital"))
        self.assertEqual((seniority("DG", None), function("DG")), ("C-level", "General management"))
        self.assertEqual((seniority("DSI", None), function("DSI")), ("Director or Head", "Data, AI and Digital"))
        self.assertEqual(function("HRBP"), "HR and Talent")
        self.assertEqual(function("Head of human resources"), "HR and Talent")
        self.assertEqual(seniority("Présidente", None), "C-level")
        self.assertEqual(function("Directrice financière"), "Finance")
        self.assertEqual(function("Chief executive officer"), "General management")
        self.assertEqual(function("CTO"), "Data, AI and Digital")
        self.assertEqual(seniority("Vice-president sales", None), "VP")

    def test_7_placeholder_rows_say_what_they_count(self):
        self.assertEqual(deal_keys([], 0, "(no role on any contact)"), ["(no contact)"])
        self.assertEqual(deal_keys(["(no title)", "(no title)"], 2, "(no titled contact)"), ["(no titled contact)"])
        self.assertEqual(deal_keys(["HR and Talent", "(no title)"], 2, "(no titled contact)"), ["HR and Talent"])

    def test_8_repeat_companies_report_the_testable_ones(self):
        cd = {"a": [["1"], ["1"]], "b": [["2"], []], "c": [["3"], ["4"]], "d": [["5"]]}
        self.assertEqual(repeat_contacts(cd), {"companies": 3, "testable": 2, "same_contact_returns": 1})

    def test_5_9_open_deals_in_sales_pipeline_and_role_mix_by_type_in_summary(self):
        raw = {"pipelines": [{"label": "New Business", "stages": [{"id": "w", "label": "Closed Won", "metadata": {"isClosed": "true", "probability": "1.0"}}, {"id": "l", "label": "Closed Lost", "metadata": {"isClosed": "true", "probability": "0.0"}},
                                                                  {"id": "m", "label": "Meeting Set"}]},
                             {"label": "Renewals", "stages": [{"id": "b", "label": "Invoicing"}]}],
               "deals": [rec("d1", dealstage="w", dealtype="x"), rec("d2", dealstage="l", dealtype="x"),
                         rec("d3", dealstage="m"), rec("d4", dealstage="b")],
               "contacts": [rec("c1", jobtitle="CEO", buying_committee_role="Committee.Board"),
                            rec("c2", jobtitle="Responsable RH", buying_committee_role="Committee.L&D")],
               "assoc-deals-contacts": {"d1": [{"id": "c1", "labels": []}, {"id": "c2", "labels": []}], "d2": [{"id": "c2", "labels": []}],
                                        "d3": [{"id": "c1", "labels": []}]},
               "assoc-deals-companies": {"d1": [{"id": "k", "labels": ["Primary"]}], "d2": [{"id": "k", "labels": ["Primary"]}]},
               "deal_properties": [{"name": "dealtype", "options": [{"value": "x", "label": "Starter Pack"}]}]}
        s = scope.build({"crm": "hubspot", "pipelines": ["New Business", "Renewals"], "sales_pipeline": "New Business",
                         "snapshot_date": "2026-10-16", "data_dir": "/tmp/unused", "role_field": "buying_committee_role",
                         "role_prefixes": PREFIXES, "role_to_function": ROLE_TO_FUNCTION})
        out, _ = people(raw, s)
        self.assertEqual(out["population"]["open_deals"], 1)
        self.assertEqual(out["repeat_companies"], {"companies": 1, "testable": 1, "same_contact_returns": 1})
        self.assertEqual(out["contacts_by_role"], {"Board": 1, "L&D": 1})
        self.assertEqual(out["role_function_agreement"], {"contacts": 2, "agree": 2})
        self.assertIn("Starter Pack, role carried", summary(out))

class ItalianTitleTest(unittest.TestCase):
    """The titles a small Italian company's CRM holds read into the same levels and functions as the English and French ones."""

    def test_italian_titles_read_level_and_function(self):
        cases = {
            "Titolare": ("C-level", "General management"),
            "Socio fondatore": ("C-level", "General management"),
            "Socia e titolare": ("C-level", "General management"),
            "Amministratore delegato": ("C-level", "General management"),
            "Amministratore Unico": ("C-level", "General management"),
            "Presidente": ("C-level", "General management"),
            "Direttore generale": ("C-level", "General management"),
            "Vicepresidente": ("VP", "Other"),
            "Direttore commerciale": ("Director or Head", "Marketing and Sales"),
            "Direttore vendite": ("Director or Head", "Marketing and Sales"),
            "Direttrice marketing": ("Director or Head", "Marketing and Sales"),
            "Direttore amministrativo": ("Director or Head", "Finance"),
            "Direttore finanziario": ("Director or Head", "Finance"),
            "Responsabile commerciale": ("Manager or Lead", "Marketing and Sales"),
            "Responsabile vendite": ("Manager or Lead", "Marketing and Sales"),
            "Responsabile marketing": ("Manager or Lead", "Marketing and Sales"),
            "Responsabile acquisti": ("Manager or Lead", "Other"),
            "Responsabile IT": ("Manager or Lead", "Data, AI and Digital"),
            "Resp. risorse umane": ("Manager or Lead", "HR and Talent"),
            "Capo area": ("Manager or Lead", "Marketing and Sales"),
            "Area manager": ("Manager or Lead", "Marketing and Sales"),
            "Key account": ("Individual contributor", "Marketing and Sales"),
            "Commerciale": ("Individual contributor", "Marketing and Sales"),
            "Venditore": ("Individual contributor", "Marketing and Sales"),
            "Agente di commercio": ("Individual contributor", "Marketing and Sales"),
            "Impiegata amministrativa": ("Individual contributor", "Finance"),
            "Addetto": ("Individual contributor", "Other"),
        }
        for title, want in cases.items():
            self.assertEqual((seniority(title, None), function(title)), want, title)

    def test_department_names_and_lookalikes_stay_unclassified(self):
        """An office is a department, not a level; a system administrator and a care worker are no owner."""
        self.assertEqual((seniority("Ufficio acquisti", None), function("Ufficio acquisti")), ("(unclassified)", "Other"))
        self.assertEqual((seniority("Ufficio commerciale", None), function("Ufficio commerciale")), ("(unclassified)", "Marketing and Sales"))
        self.assertEqual((seniority("Amministratore di sistema", None), function("Amministratore di sistema")), ("(unclassified)", "Other"))
        self.assertEqual(seniority("Operatore socio-sanitario", None), "(unclassified)")
        self.assertEqual(function("Presidente del consiglio di amministrazione"), "General management")

    def test_case_accents_and_typed_apostrophes(self):
        self.assertEqual(seniority("TITOLARE", None), "C-level")
        self.assertEqual(seniority("Direttrice Generale", None), "C-level")
        self.assertEqual(function("Responsabile dell’amministrazione"), "Finance")
        self.assertEqual(function("Responsabile dell'amministrazione"), "Finance")

    def test_a_deal_with_an_owner_carries_a_level(self):
        self.assertEqual(deal_level([seniority("Titolare", None), seniority("Impiegato", None)]), "C-level")


class RuleListTest(unittest.TestCase):
    """The words the source page lists are rendered by code from the rules, never retyped: each one, read back through the
    rules, lands on the line it is listed under."""

    def test_rule_lines_render_every_rule_and_read_back(self):
        import people as P
        lines = P.rule_lines()
        text = "\n".join(lines)
        self.assertNotRegex(text, r"\\[bdws]|\(\?|[\[\]|^$]")
        levels = [l for l in lines if l.startswith("- **Level")]
        functions = [l for l in lines if l.startswith("- **Function")]
        self.assertEqual([l.split("**")[1] for l in levels], [f"Level, {label}" for label, _ in P.SENIORITY_RULES])
        self.assertEqual([l.split("**")[1] for l in functions], [f"Function, {label}" for label, _ in P.FUNCTION_RULES])
        for line, read in [(l, P.seniority) for l in levels] + [(l, P.function) for l in functions]:
            label = line.split("**")[1].split(", ", 1)[1]
            terms = [x.strip() for x in line.split("**: ", 1)[1].rstrip(".").split("; ")]
            self.assertGreater(len(terms), 0)
            for term in terms:
                word = term.split(" (")[0].replace("\u2026", "")
                self.assertEqual(read(word) if read is P.function else read(word, None), label, term)
        self.assertIn("chief", levels[0])
        self.assertIn("president (not after vice)", levels[0])
        self.assertIn("directeur general", levels[0])
        self.assertIn("\u2026fondat\u2026", levels[0])
        self.assertIn("partner (the whole title)", levels[0])
        self.assertTrue(any(l.startswith("A title no level rule matches") and "executive" in l for l in lines))


if __name__ == "__main__":
    unittest.main()
