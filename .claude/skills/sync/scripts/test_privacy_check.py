import contextlib, io, os, tempfile, unittest
import privacy_check as pc

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))

CLEAN_PAGE = """---
status: emergent
scope: company
description: "Head of Operations at Acme"
last-reviewed: 2026-12-02
tags: [entity, people]
related: []
id: mario-rossi
---

# Mario Rossi

<!-- ground-default: observed: 2026-12-02 | status: active | trust: candidate | weight: 0.9 | source: 09-sources/raw/linkedin-archive.zip#Connections.csv -->

## Summary
Head of Operations at [[03-entities/org/acme/acme.md]], owns the three warehouses since 2019-2023 and the shift plan.

## Anchors

    linkedin:  https://www.linkedin.com/in/mario-rossi-12345678
    org:       [[03-entities/org/acme/acme.md]]
    crm:       hubspot:123456789012
    email:     mario.rossi@acme.example
    phone:     switchboard +39 02 1234 5678

## State
As of 2026-12-02. Connected on LinkedIn, nobody wrote yet.

## History
- 2026-12-02 [fact] Runs a team of 12 people on two shifts. | src: aircall:call_84213#m12
- 2024-03-12 [outcome] Connected on LinkedIn at 09:30. | src: urn:li:member:12345678
"""


def kinds(text):
    return [(kind, value) for _, kind, value in pc.findings(text)]


class EmailTest(unittest.TestCase):
    def test_private_providers_are_flagged(self):
        for address in ("mario.rossi82@gmail.com", "m.rossi@hotmail.it", "mario@libero.it", "mario@yahoo.co.uk",
                        "mario@icloud.com", "mario@outlook.com", "mario@virgilio.it", "mario@tiscali.it", "mario@live.com"):
            self.assertEqual(kinds(f"email: {address}"), [("personal email", address)], address)

    def test_a_work_email_is_never_flagged(self):
        for address in ("mario.rossi@acme.example", "info@outlook-partners.com", "mario@live.nation.com",
                        "gianluca@trygaja.com"):
            self.assertEqual(kinds(f"email: {address}"), [], address)

    def test_a_source_pointer_is_not_an_email(self):
        self.assertEqual(kinds("- 2026-11-20 [action] Demo sent. | src: gmail:1a06b759f102149b"), [])


class PhoneTest(unittest.TestCase):
    def test_a_mobile_with_no_company_label_is_private(self):
        for line in ("mobile +39 333 123 4567", "cellulare 347 123 4567", "Tel: +393471234567",
                     "Head of back office operations, mobile 0039 347 1234567", "[call him](tel:+393471234567)",
                     "phone: (555) 123-4567"):
            found = kinds(line)
            self.assertEqual([k for k, _ in found], ["private phone"], line)

    def test_a_phone_labelled_as_the_company_is_not_flagged(self):
        for line in ("switchboard: +39 02 1234 5678", "| Company phone | +44 20 7946 0958 |", "**Office:** 0039 02 12345678",
                     "Main line (02) 1234 5678", "phone (switchboard): +39 02 1234 5678", "HQ tel. +33 1 23 45 67 89"):
            self.assertEqual(kinds(line), [], line)

    def test_numbers_that_are_not_phones(self):
        for line in ("<!-- observed: 2026-07-15 | status: active | trust: trusted | weight: 0.9 | source: aircall:call_84213#m12 -->",
                     "crm:       hubspot:123456789012", "linkedin:  urn:li:member:12345678",
                     "linkedin:  https://www.linkedin.com/in/mario-rossi-12345678",
                     "Joined in 2019-2023, then 2024 onward", "As of 2026-12-02 15 people work the night shift.",
                     "- 2026-11-03 [decision] Qualified in: 180 people. | src: crm:company-acme-001",
                     "[[09-sources/call-summaries/2026-11-20-acme-12345678.md]]", "Revenue 4.5M, 180 people, founded 1998",
                     "met at the fair, Milano 27.05.2026", "run id `35026522-c655-40eb-b74e-5cbf9f7dc0a1`"):
            self.assertEqual(kinds(line), [], line)

    def test_a_bare_long_id_reads_as_a_phone_until_it_carries_its_prefix(self):
        self.assertEqual([k for k, _ in kinds("live on portal 144239065")], ["private phone"])
        self.assertEqual(kinds("live on portal hubspot:144239065"), [])

    def test_the_value_and_the_line_are_named(self):
        self.assertEqual(pc.findings("# Mario\n\nmobile +39 333 123 4567\n"), [(3, "private phone", "+39 333 123 4567")])


class PageTest(unittest.TestCase):
    def test_a_contact_page_with_work_email_and_switchboard_passes(self):
        self.assertEqual(pc.findings(CLEAN_PAGE), [])

    def test_the_person_template_passes(self):
        with open(os.path.join(REPO, "03-entities", "people", "_TEMPLATE", "{slug}.md"), encoding="utf-8") as f:
            self.assertEqual(pc.findings(f.read()), [])


class CommandTest(unittest.TestCase):
    def run_check(self, *texts):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i, text in enumerate(texts):
                paths.append(os.path.join(tmp, f"page-{i}.md"))
                with open(paths[-1], "w", encoding="utf-8") as f:
                    f.write(text)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = pc.main(paths)
        return code, out.getvalue()

    def test_a_clean_page_exits_zero(self):
        self.assertEqual(self.run_check(CLEAN_PAGE), (0, ""))

    def test_a_finding_exits_one_naming_file_line_and_value(self):
        dirty = CLEAN_PAGE.replace("    email:     mario.rossi@acme.example", "    email:     mario.rossi82@gmail.com")
        code, out = self.run_check(CLEAN_PAGE, dirty + "mobile +39 347 123 4567\n")
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[0].endswith("page-1.md:23: personal email mario.rossi82@gmail.com"), lines[0])
        self.assertTrue(lines[1].endswith(": private phone +39 347 123 4567"), lines[1])

    def test_an_unreadable_file_exits_two(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(pc.main(["/nowhere/page.md"]), 2)


if __name__ == "__main__":
    unittest.main()
