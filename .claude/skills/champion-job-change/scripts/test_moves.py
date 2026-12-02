import contextlib, csv, io, os, sys, tempfile, unittest
from unittest import mock
import moves

BASE = {"name": "Giulia Rossi", "linkedin": "linkedin.com/in/giulia-rossi-acme", "source": "customer",
        "old_company": "Acme Freight", "old_domain": "acmefreight.example", "old_title": "Head of Operations",
        "new_company": "", "new_domain": "", "new_title": "", "start_date": "", "source_url": "", "tool": "enrichment",
        "confirmed_by": ""}


def row(**changes):
    out = dict(BASE)
    out.update(changes)
    return out


class ClassifyTest(unittest.TestCase):
    def test_a_new_employer_read_on_their_own_profile_is_a_move(self):
        r = row(new_company="Acme Rail", new_domain="acmerail.example", new_title="COO",
                source_url="https://www.linkedin.com/in/giulia-rossi-acme/")
        self.assertEqual(moves.classify(r), "moved")

    def test_a_different_domain_alone_is_to_check(self):
        r = row(new_domain="verdilogistica.example")
        self.assertEqual(moves.classify(r), "to check")
        self.assertEqual(moves.what_confirms(r), "no employer named, only a domain")

    def test_a_named_employer_from_one_tool_page_is_to_check(self):
        r = row(new_company="Acme Rail", new_domain="acmerail.example", source_url="https://vendor.example/p/123")
        self.assertEqual(moves.classify(r), "to check")
        self.assertEqual(moves.what_confirms(r), "the employer on the profile, or a second source")

    def test_a_second_source_confirms_the_move(self):
        r = row(new_company="Acme Rail", new_domain="acmerail.example", source_url="https://vendor.example/p/123",
                confirmed_by="https://acmerail.example/news/new-coo")
        self.assertEqual(moves.classify(r), "moved")

    def test_the_same_page_twice_is_not_a_second_source(self):
        r = row(new_company="Acme Rail", new_domain="acmerail.example", source_url="https://vendor.example/p/123",
                confirmed_by="https://vendor.example/p/123/")
        self.assertEqual(moves.classify(r), "to check")

    def test_a_domain_change_under_the_same_name_is_to_check(self):
        r = row(new_company="Acme Freight S.r.l.", new_domain="acmefreight.com",
                source_url="https://linkedin.com/in/giulia-rossi-acme")
        self.assertEqual(moves.classify(r), "to check")
        self.assertEqual(moves.what_confirms(r), "only the domain changed, the company name did not")

    def test_promotion_same_and_not_found_are_unchanged(self):
        self.assertEqual(moves.classify(row(new_company="Acme Freight", new_domain="acmefreight.example",
                                            new_title="COO")), "promoted")
        self.assertEqual(moves.classify(row(new_company="Acme Freight", new_domain="acmefreight.example",
                                            new_title="Head of Operations")), "same")
        self.assertEqual(moves.classify(row()), "not found")


class MainTest(unittest.TestCase):
    def test_a_csv_without_confirmed_by_still_runs_and_prints_to_check(self):
        cols = list(moves.COLUMNS)
        rows = [row(new_company="Acme Rail", new_domain="acmerail.example", source_url="https://linkedin.com/in/giulia-rossi-acme"),
                row(name="Sara Verdi", linkedin="linkedin.com/in/sara-verdi-acme", new_domain="verdilogistica.example")]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "job-changes.csv")
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
            out = io.StringIO()
            with mock.patch.object(sys, "argv", ["moves.py", path]), contextlib.redirect_stdout(out):
                moves.main()
        text = out.getvalue()
        self.assertIn("Checked: 1 moved, 1 to check, 0 promoted, 0 same, 0 not found, 2 in all", text)
        to_check = text.split("### To check")[1].split("###")[0]
        self.assertIn("Sara Verdi", to_check)
        self.assertNotIn("Giulia Rossi", to_check)


if __name__ == "__main__":
    unittest.main()
