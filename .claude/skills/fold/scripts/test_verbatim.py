import os
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verbatim  # noqa: E402

BEFORE = """---
last-reviewed: 2026-11-01
---

## Recent learnings

- 2026-10-02 Acme buys on the warehouse calendar, not on ours.
- 2026-10-09 A pilot with no owner on their side stalls by week three.
- 2026-10-09 A pilot with no owner on their side stalls by week three.

## Open questions

- Who signs above the head of operations at Acme?
"""


class VerbatimTest(unittest.TestCase):
    def test_a_pure_cut_passes(self):
        after = BEFORE.replace("- 2026-10-09 A pilot with no owner on their side stalls by week three.\n", "", 1)
        self.assertEqual(verbatim.new_lines(BEFORE, after), [])

    def test_an_emptied_section_keeps_its_marker(self):
        after = BEFORE.replace("- Who signs above the head of operations at Acme?", "_(empty)_")
        self.assertEqual(verbatim.new_lines(BEFORE, after), [])

    def test_the_date_of_the_fold_is_allowed(self):
        after = BEFORE.replace("last-reviewed: 2026-11-01", "last-reviewed: 2026-11-22")
        self.assertEqual(verbatim.new_lines(BEFORE, after), [])

    def test_a_paraphrase_fails(self):
        after = BEFORE.replace("- 2026-10-02 Acme buys on the warehouse calendar, not on ours.",
                               "- Acme follows its own calendar.")
        self.assertEqual(verbatim.new_lines(BEFORE, after), [(7, "- Acme follows its own calendar.")])

    def test_a_summary_line_fails(self):
        after = BEFORE.replace("## Open questions\n", "## Open questions\n\nIn short, ownership matters.\n")
        self.assertEqual([line for _, line in verbatim.new_lines(BEFORE, after)], ["In short, ownership matters."])

    def test_the_cross_link_to_the_archive_is_allowed(self):
        link = "Older rows: [[07-memory/archive/learnings-archive.md]]"
        after = BEFORE.replace("## Open questions\n", link + "\n\n## Open questions\n")
        self.assertEqual(len(verbatim.new_lines(BEFORE, after)), 1)
        self.assertEqual(verbatim.new_lines(BEFORE, after, ["07-memory/archive/learnings-archive.md"]), [])

    def test_main_with_a_saved_original(self):
        with tempfile.TemporaryDirectory() as d:
            b, a = os.path.join(d, "before.md"), os.path.join(d, "after.md")
            pathlib.Path(b).write_text(BEFORE, encoding="utf-8")
            pathlib.Path(a).write_text(BEFORE + "A new sentence.\n", encoding="utf-8")
            self.assertEqual(verbatim.main([a, "--before", b]), 1)
            pathlib.Path(a).write_text(BEFORE, encoding="utf-8")
            self.assertEqual(verbatim.main([a, "--before", b]), 0)


if __name__ == "__main__":
    unittest.main()
