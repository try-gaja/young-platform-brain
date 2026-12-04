"""sends.py on a tiny synthetic mailbox and a tiny synthetic LinkedIn messages.csv, both in tests/fixtures/."""
import contextlib, io, json, os, re, tempfile, unittest, zipfile
import sends

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
MBOX = os.path.join(FIXTURES, "sends.mbox")
CSV = os.path.join(FIXTURES, "messages.csv")


def by_source(found: list) -> dict:
    return {c["source"]: c for c in found}


class MailTest(unittest.TestCase):
    def setUp(self):
        self.counts, found = sends.mail([MBOX], ["@team.example"])
        self.found = by_source(found)

    def test_counts(self):
        self.assertEqual(self.counts, {"messages": 14, "received": 7, "threads": 6, "replied": 3, "no_reply": 2,
                                       "inbound": 1, "automatic_answers": 1})

    def test_the_opener_that_got_the_reply(self):
        c = self.found["mbox:sends.mbox#a1@team.example"]
        self.assertEqual((c["channel"], c["sent"], c["touch"]), ("email", "2026-10-05", 1))
        self.assertEqual((c["reply"]["date"], c["reply"]["days_after"]), ("2026-10-06", 1))

    def test_the_follow_up_is_credited_with_its_touch(self):
        self.assertNotIn("mbox:sends.mbox#b1@team.example", self.found)
        c = self.found["mbox:sends.mbox#b2@team.example"]
        self.assertEqual(c["touch"], 2)
        self.assertEqual(c["body"], "Hi {{name}},\n\none line on the picking lists, then I stop.")

    def test_gmail_thread_id_links_a_reply_without_references(self):
        self.assertIn("mbox:sends.mbox#e1@team.example", self.found)

    def test_automatic_answer_and_a_stranger_are_no_reply(self):
        self.assertNotIn("mbox:sends.mbox#c1@team.example", self.found)
        self.assertNotIn("mbox:sends.mbox#f1@team.example", self.found)

    def test_a_thread_they_opened_is_not_a_send(self):
        self.assertFalse(any("d2@team.example" in s for s in self.found))

    def test_redacted_as_sent(self):
        c = self.found["mbox:sends.mbox#a1@team.example"]
        self.assertEqual(c["subject"], "{{company}} and the third warehouse")
        self.assertTrue(c["body"].startswith("Hi {{name}},\n\nsaw that {{company}} opened a third warehouse in Verona.\n"))
        self.assertTrue(c["body"].endswith("Pietro"), "the signature after `-- ` is cut")
        for text in (c["body"], c["reply"]["excerpt"]):
            self.assertNotRegex(text, r"@|\d{3} \d{3}|Giulia|Rossi|Acme")
        self.assertIn("call me on {{phone}}.", c["reply"]["excerpt"])
        self.assertNotIn("wrote:", c["reply"]["excerpt"])

    def test_own_read_from_gmail_sent_label(self):
        counts, found = sends.mail([MBOX], [])
        self.assertEqual(counts["replied"], 3)
        self.assertEqual(len(found), 3)

    def test_two_exports_of_one_mailbox_count_once(self):
        counts, found = sends.mail([MBOX, MBOX], ["@team.example"])
        self.assertEqual((counts["messages"], len(found)), (14, 3))


class LinkedInTest(unittest.TestCase):
    def test_owner_inferred_and_threads_read(self):
        counts, found = sends.linkedin([CSV], [])
        self.assertEqual(counts, {"messages": 8, "received": 3, "threads": 4, "replied": 2, "no_reply": 1, "inbound": 1})
        found = by_source(found)
        dm = found["linkedin:messages.csv#2-DDD@2026-09-12T10:00:00Z"]
        self.assertEqual((dm["channel"], dm["touch"], dm["body"]), ("dm", 2, "{{name}}, one more try: who plans the picking?"))
        first = found["linkedin:messages.csv#2-AAA@2026-09-01T10:00:00Z"]
        self.assertIn("call me at {{phone}}", first["reply"]["excerpt"].lower())
        self.assertNotIn("Luca", first["body"])

    def test_read_inside_the_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = os.path.join(tmp, "Basic_LinkedInDataExport.zip")
            with zipfile.ZipFile(archive, "w") as z:
                z.write(CSV, "messages.csv")
                z.writestr("Connections.csv", "First Name,Last Name\n")
            counts, found = sends.linkedin([archive], [])
            self.assertEqual(counts["replied"], 2)
            self.assertTrue(all(c["source"].startswith("linkedin:Basic_LinkedInDataExport.zip/messages.csv#") for c in found))

    def test_owner_not_readable_from_one_conversation(self):
        with tempfile.TemporaryDirectory() as tmp:
            one = os.path.join(tmp, "messages.csv")
            with open(CSV, encoding="utf-8") as f:
                lines = f.read().splitlines(True)
            with open(one, "w", encoding="utf-8") as f:
                f.writelines(lines[:2])
            with self.assertRaises(ValueError):
                sends.linkedin([one], [])
            counts, _ = sends.linkedin([one], ["https://www.linkedin.com/in/pietro-example/"])
            self.assertEqual(counts["no_reply"], 1)


class TextTest(unittest.TestCase):
    def test_phone_and_date(self):
        self.assertEqual(sends.redact("call +39 02 1234 5678 or 333.123.4567"), "call {{phone}} or {{phone}}")
        self.assertEqual(sends.redact("on 2026-12-02 10:30, 1,500 units, 15 minutes"), "on 2026-12-02 10:30, 1,500 units, 15 minutes")

    def test_company_from_the_address(self):
        self.assertEqual(set(sends.company_words("a@mail.acme-logistics.co.uk")), {"acme-logistics", "acme logistics", "acmelogistics"})
        self.assertEqual(sends.company_words("someone@gmail.com"), [])

    def test_outlook_quote_cut(self):
        text = "Thanks, yes.\n\nFrom: Pietro Example\nSent: Monday\nTo: Giulia\n\nHi Giulia"
        self.assertEqual(sends.clean(text), "Thanks, yes.")


class MainTest(unittest.TestCase):
    def test_writes_outside_the_repository_with_no_address(self):
        with tempfile.TemporaryDirectory() as out:
            with contextlib.redirect_stdout(io.StringIO()):
                sends.main(["--out", out, "--own", "@team.example", "--mbox", MBOX, "--linkedin", CSV])
            with open(os.path.join(out, "sends.json"), encoding="utf-8") as f:
                result = json.load(f)
            with open(os.path.join(out, "sends-summary.md"), encoding="utf-8") as f:
                text = f.read()
            self.assertEqual(len(result["candidates"]), 5)
            self.assertEqual([c["sent"] for c in result["candidates"]], sorted((c["sent"] for c in result["candidates"]), reverse=True))
            bodies = json.dumps([c["body"] for c in result["candidates"]] + [c["reply"]["excerpt"] for c in result["candidates"]])
            self.assertIsNone(re.search(sends.EMAIL, bodies))
            self.assertIn("with a reply 3", text)

    def test_refuses_an_out_folder_inside_the_repository(self):
        inside = os.path.join(sends.REPO, "09-sources", "sends-out")
        with self.assertRaises(SystemExit) as e:
            sends.main(["--out", inside, "--mbox", MBOX])
        self.assertIn("inside the repository", str(e.exception))
        self.assertFalse(os.path.exists(inside))

    def test_nothing_to_read(self):
        with tempfile.TemporaryDirectory() as out:
            with self.assertRaises(SystemExit):
                sends.main(["--out", out])


if __name__ == "__main__":
    unittest.main()
