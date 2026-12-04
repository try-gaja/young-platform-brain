import argparse, contextlib, csv, io, os, tempfile, unittest
import triage

FOOTER = "Rispondi 'unsubscribe' per non ricevere altre email."
OURS = "Ciao Giulia, quanti ritorni a vuoto avete avuto a ottobre?\n" + FOOTER


class SplitQuotedTest(unittest.TestCase):
    def test_gmail_attribution_in_english(self):
        body = f"How much is the audit?\n\nOn Mon, 30 Nov 2026 at 10:02, Sara Verdi <sara@ourco.example> wrote:\n> {OURS}"
        own, quoted = triage.split_quoted(body)
        self.assertEqual(own, "How much is the audit?")
        self.assertIn("unsubscribe", quoted)

    def test_attribution_wrapped_on_two_lines(self):
        body = "Send me the deck.\nOn Mon, 30 Nov 2026 at 10:02, Sara Verdi <\nsara@ourco.example> wrote:\n> " + OURS
        own, quoted = triage.split_quoted(body)
        self.assertEqual(own, "Send me the deck.")
        self.assertTrue(quoted.startswith("On Mon"))

    def test_italian_attribution(self):
        body = "Quanto costa l'audit?\n\nIl giorno lun 30 nov 2026 alle 10:02 Sara Verdi <sara@ourco.example> ha scritto:\n" + OURS
        own, quoted = triage.split_quoted(body)
        self.assertEqual(own, "Quanto costa l'audit?")
        self.assertIn(FOOTER, quoted)

    def test_outlook_header_block(self):
        body = "Not for us, thanks.\n\nFrom: Sara Verdi <sara@ourco.example>\nSent: Monday, November 30, 2026 10:02\nSubject: return trips\n\n" + OURS
        own, quoted = triage.split_quoted(body)
        self.assertEqual(own, "Not for us, thanks.")
        self.assertIn("From: Sara Verdi", quoted)

    def test_original_message_separator(self):
        own, quoted = triage.split_quoted("No grazie.\n-----Original Message-----\n" + OURS)
        self.assertEqual(own, "No grazie.")
        self.assertIn("Original Message", quoted)

    def test_reply_written_below_the_quote_keeps_its_words(self):
        body = "On Mon, 30 Nov 2026 Sara Verdi wrote:\n> " + OURS.replace("\n", "\n> ") + "\nDove avete preso il mio indirizzo?"
        own, quoted = triage.split_quoted(body)
        self.assertIn("Dove avete preso il mio indirizzo?", own)
        self.assertNotIn("unsubscribe", own)
        self.assertIn("unsubscribe", quoted)

    def test_no_quote_leaves_the_body_whole(self):
        self.assertEqual(triage.split_quoted("  Possiamo sentirci giovedi?  "), ("Possiamo sentirci giovedi?", ""))


class TriageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.csv = os.path.join(self.tmp.name, "2026-12-02-replies.csv")
        rows = [
            ("m1", "Giulia Rossi", "Quanto costa l'audit?\n\nIl giorno lun 30 nov 2026 Sara Verdi ha scritto:\n" + OURS),
            ("m2", "Paolo Neri", "Please remove me from your list.\n\nOn Mon, 30 Nov 2026 Sara Verdi wrote:\n> " + OURS),
            ("m3", "Sara Gialli", "No grazie."),
        ]
        with open(self.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(triage.COLUMNS)
            for rid, name, body in rows:
                w.writerow([rid, name, f"{rid}@acme.example", "Acme", "2026-12-01", "Re: return trips", body])

    def tearDown(self):
        self.tmp.cleanup()

    def run_triage(self):
        with contextlib.redirect_stdout(io.StringIO()):
            triage.triage(argparse.Namespace(csv=self.csv, seen=[], limit=30))
        with open(self.csv, newline="", encoding="utf-8") as f:
            return {r["id"]: r for r in csv.DictReader(f)}

    def test_an_opt_out_in_our_quoted_footer_is_not_theirs(self):
        row = self.run_triage()["m1"]
        self.assertEqual(row["auto_class"], "")
        self.assertEqual(row["body"], "Quanto costa l'audit?")
        self.assertIn(FOOTER, row["quoted"])

    def test_their_own_opt_out_still_wins(self):
        self.assertEqual(self.run_triage()["m2"]["auto_class"], "unsubscribe")

    def test_a_second_pass_keeps_the_quoted_thread(self):
        self.run_triage()
        self.assertIn(FOOTER, self.run_triage()["m1"]["quoted"])

    def test_count_lists_the_new_classes(self):
        rows = self.run_triage()
        rows["m1"]["class"], rows["m3"]["class"] = "question", "not interested"
        with open(self.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows["m1"].keys()))
            w.writeheader()
            w.writerows(rows.values())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            triage.count(argparse.Namespace(csv=self.csv))
        table = out.getvalue()
        for line in ("| question | 1 |", "| not interested | 1 |", "| data source | 0 |", "| unsubscribe | 1 |"):
            self.assertIn(line, table)

class SeenIdsTest(unittest.TestCase):
    def test_trailing_period_of_the_declared_shape_is_dropped(self):
        import tempfile, os
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write("- 2026-11-30 | Acme | interested | id: m1.\n- id: m2, handled\n")
        try:
            self.assertEqual(triage.seen_ids([f.name]), {"m1", "m2"})
        finally:
            os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()
