import contextlib, io, os, tempfile, unittest
import renewals

TODAY = "2026-12-02"
HEADER = "customer,name,owner,value,end_date,notice_days,last_touch\n"
ROWS = ("acme-logistics,Acme Logistics,Giulia Neri,24000,2027-01-21,60,2026-11-20\n"
        "acme-foods,Acme Foods,Giulia Neri,12000,2026-11-15,30,2026-09-01\n"
        "acme-port,Acme Port,Marco Verdi,9000,2026-10-01,30,\n"
        "acme-retail,Acme Retail,Marco Verdi,18000,2027-06-20,90,2026-11-28\n"
        "acme-pharma,Acme Pharma,Marco Verdi,30000,,,2026-11-25\n")


def run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = renewals.main(argv)
    return code, buf.getvalue()


def section(text, heading):
    start = text.index(heading)
    rest = text[start + len(heading):]
    end = rest.find("\n## ")
    return rest if end < 0 else rest[:end]


class PastEndDateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.csv = os.path.join(self.tmp.name, "customers.csv")
        with open(self.csv, "w", encoding="utf-8") as f:
            f.write(HEADER + ROWS)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_past_end_date_is_listed_in_its_own_group(self):
        code, out = run([self.csv, "--today", TODAY])
        self.assertEqual(code, 0)
        past = section(out, "## Past end date, no renewal recorded")
        self.assertIn("| Acme Foods | Giulia Neri | 12,000 | 2026-11-15 | 17 | 92 |", past)
        self.assertIn("| Acme Port | Marco Verdi | 9,000 | 2026-10-01 | 62 | / |", past)
        self.assertIn("2 past their end date, 21,000 in value.", past)

    def test_the_past_group_runs_oldest_first(self):
        _, out = run([self.csv, "--today", TODAY])
        past = section(out, "## Past end date, no renewal recorded")
        self.assertLess(past.index("Acme Port"), past.index("Acme Foods"))

    def test_a_past_contract_stays_out_of_the_window(self):
        _, out = run([self.csv, "--today", TODAY])
        window = section(out, "## Renewals in the window")
        self.assertIn("Acme Logistics", window)
        self.assertNotIn("Acme Foods", window)
        self.assertNotIn("Acme Port", window)
        self.assertIn("1 renewals, 24,000 in value.", window)

    def test_beyond_the_window_and_unknown_are_unchanged(self):
        _, out = run([self.csv, "--today", TODAY])
        self.assertNotIn("Acme Retail", out)
        self.assertIn("Acme Pharma", section(out, "## End date unknown"))

    def test_no_past_contract_prints_no_group(self):
        with open(self.csv, "w", encoding="utf-8") as f:
            f.write(HEADER + "acme-logistics,Acme Logistics,Giulia Neri,24000,2027-01-21,60,2026-11-20\n")
        _, out = run([self.csv, "--today", TODAY])
        self.assertNotIn("Past end date", out)

    def test_an_end_date_of_today_is_still_in_the_window(self):
        with open(self.csv, "w", encoding="utf-8") as f:
            f.write(HEADER + f"acme-rail,Acme Rail,Giulia Neri,5000,{TODAY},,\n")
        _, out = run([self.csv, "--today", TODAY])
        self.assertIn("Acme Rail", section(out, "## Renewals in the window"))
        self.assertNotIn("Past end date", out)


if __name__ == "__main__":
    unittest.main()
