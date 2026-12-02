import contextlib, io, json, os, tempfile, unittest, zipfile
import linkedin_connections as lc

PREAMBLE = ('Notes:\n"When exporting your connection data, you may notice that some of the email addresses are missing. '
            'You will only see email addresses for connections who have allowed their connections to see or download it."\n\n')
HEADER = "First Name,Last Name,URL,Email Address,Company,Position,Connected On\n"
ROWS = ("Mario,Rossi,https://www.linkedin.com/in/mario-rossi-0a1b2c,mario.rossi82@gmail.com,Acme S.p.A.,Head of Operations,12 Mar 2024\n"
        "Lucia,Bianchi,https://www.linkedin.com/in/lucia-bianchi,,ACME SRL,CFO,03 Jan 2025\n"
        "Paolo,Verdi,https://www.linkedin.com/in/paolo-verdi,,Self-employed,Consultant,01 Feb 2023\n"
        "Anna,Neri,https://www.linkedin.com/in/anna-neri,,,,15 Jun 2022\n"
        'Carlo,Blu,https://www.linkedin.com/in/carlo-blu,carlo@gamma-magazzini.example,"Gamma Magazzini, S.r.l.",COO,20 Oct 2024\n'
        "Sara,Gialli,https://www.linkedin.com/in/sara-gialli,,Omega Ventures,Partner,05 May 2021\n"
        "Luca,Viola,https://www.linkedin.com/in/luca-viola,,Delta,Engineer,07 Jul 2020\n")


def write(folder, name, text):
    path = os.path.join(folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = lc.main(argv)
    return code, buf.getvalue()


class NameKeyTest(unittest.TestCase):
    def test_legal_forms_and_punctuation_are_stripped(self):
        cases = {"Acme S.p.A.": "acme", "ACME SRL": "acme", "Acme, Inc.": "acme", "Acme S. p. A.": "acme", "Acme A/S": "acme",
                 "Acme GmbH & Co. KG": "acme", "Brightfield Holdings Limited": "brightfield holdings",
                 "The Coca-Cola Company": "coca cola", "L'Oréal": "loreal", "Café Lumière": "cafe lumiere",
                 "Gamma Magazzini, S.r.l.": "gamma magazzini"}
        for name, want in cases.items():
            self.assertEqual(lc.norm_company(name), want, name)

    def test_a_name_is_never_stripped_to_nothing(self):
        self.assertEqual(lc.norm_company("S.A."), "sa")
        self.assertEqual(lc.norm_company("Company"), "company")
        self.assertEqual(lc.norm_company("  "), "")

    def test_an_ampersand_inside_a_name_stays(self):
        self.assertEqual(lc.norm_company("Ernst & Young"), "ernst and young")
        self.assertEqual(lc.norm_company("Procter & Gamble Co."), "procter and gamble")

    def test_domains(self):
        self.assertEqual(lc.norm_domain("https://www.Acme.example/it/"), "acme.example")
        self.assertEqual(lc.norm_domain("acme.example:443"), "acme.example")


class ReadTest(unittest.TestCase):
    def test_the_notes_above_the_header_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = lc.read_rows(write(tmp, "Connections.csv", PREAMBLE + HEADER + ROWS))
        self.assertEqual(len(rows), 7)
        self.assertEqual(rows[0]["first"], "Mario")
        self.assertEqual(rows[0]["company"], "Acme S.p.A.")
        self.assertEqual(rows[0]["connected_on"], "2024-03-12")
        self.assertEqual(rows[4]["company"], "Gamma Magazzini, S.r.l.")

    def test_a_file_with_no_notes_reads_the_same(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(len(lc.read_rows(write(tmp, "c.csv", HEADER + ROWS))), 7)

    def test_the_email_never_leaves_the_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = lc.read_rows(write(tmp, "c.csv", PREAMBLE + HEADER + ROWS))
        self.assertFalse(any("@" in v for r in rows for v in r.values()))

    def test_the_archive_is_read_in_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "Basic_LinkedInDataExport.zip")
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("Connections.csv", PREAMBLE + HEADER + ROWS)
                z.writestr("messages.csv", "FROM,TO\n")
            self.assertEqual(len(lc.read_rows(path)), 7)
            self.assertEqual(sorted(os.listdir(tmp)), ["Basic_LinkedInDataExport.zip"])

    def test_no_header_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "c.csv", PREAMBLE + "Name,Title\nMario,CFO\n")
            with self.assertRaises(ValueError):
                lc.read_rows(path)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(run([path])[0], 2)


class MatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.src = write(self.tmp.name, "Connections.csv", PREAMBLE + HEADER + ROWS)
        self.org = os.path.join(self.tmp.name, "org")
        write(self.org, "acme/acme.md", "---\nid: acme\n---\n\n# Acme\n\n## Anchors\n\n    linkedin:  urn:li:organization:1\n    domain:    acme.example\n")
        write(self.org, "_TEMPLATE/{slug}.md", "# {Organization name}\n\n    domain:    <example.com>\n")
        self.crm = write(self.tmp.name, "crm.csv", "name,domain\nGamma Magazzini srl,https://gamma-magazzini.example/\n"
                                                  "Delta,delta.example\nDelta S.A.,delta.io\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_spellings_of_one_company_are_one_company(self):
        companies, out = lc.group(lc.read_rows(self.src))
        self.assertEqual(len(companies["acme"]["rows"]), 2)
        self.assertEqual(out, {"no company": 1, "not a company": 1})

    def test_known_pages_skip_the_template(self):
        self.assertEqual(lc.known_from_entities(self.org), [("Acme", "acme.example")])

    def test_one_domain_matches_two_are_ambiguous_none_stays_out(self):
        companies, out = lc.group(lc.read_rows(self.src))
        known = lc.known_from_entities(self.org) + lc.known_from_csv(self.crm)
        result = lc.match(companies, out, known)
        self.assertEqual([(c["name"], c["domain"], c["connections"]) for c in result["companies"]],
                         [("Acme S.p.A.", "acme.example", 2), ("Gamma Magazzini, S.r.l.", "gamma-magazzini.example", 1)])
        self.assertEqual(result["ambiguous"][0]["domains"], ["delta.example", "delta.io"])
        self.assertEqual([c["name"] for c in result["unmatched"]], ["Omega Ventures"])
        self.assertEqual(result["out"], {"no company": 1, "not a company": 1, "ambiguous name": 1, "no domain by name": 1})

    def test_every_row_is_matched_or_counted(self):
        code, text = run([self.src, "--entities", self.org, "--known", self.crm])
        result = json.loads(text)
        self.assertEqual(code, 0)
        self.assertEqual(sum(c["connections"] for c in result["companies"]) + sum(result["out"].values()), result["rows"])
        self.assertNotIn("@", text)

    def test_the_people_at_one_company(self):
        code, text = run([self.src, "--people", "ACME S.p.A"])
        found = json.loads(text)
        self.assertEqual(code, 0)
        self.assertEqual([p["name"] for p in found], ["Mario Rossi", "Lucia Bianchi"])
        self.assertEqual(found[0]["linkedin"], "https://www.linkedin.com/in/mario-rossi-0a1b2c")
        self.assertNotIn("@", text)


if __name__ == "__main__":
    unittest.main()
