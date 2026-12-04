import contextlib, io, os, tempfile, unittest
import charter

GOOD = """---
status: emergent
scope: company
description: "Acme Freight, the engagement terms"
last-reviewed: 2026-12-02
tags: [client, contract]
related: []
---

# Charter, Acme Freight

## Terms

- Signed: 2026-12-01
- Start: 2026-12-15
- End: 2027-12-14
- Notice: 60 days before the end, by 2027-10-15
- Renewal: automatic for 12 months
- Value: 18,000 per year
- Billing: quarterly, EUR
- Owner: Giulia Neri
- Executive sponsor: Elena Galli, COO

## Scope

Included: route planning for the Verona and Bologna depots. Excluded: the Naples depot.

## Success criteria

| Criterion | Measured by | Target | By |
|---|---|---|---|
| Empty kilometres down | the monthly fleet report | minus 15% | 2027-06-15 |

## Stakeholders

| Seat | Name | Title | Side |
|---|---|---|---|
| Champion | Marco Rossi | Head of Operations | Acme Freight |

## Ramp

| Milestone | Owner | Due |
|---|---|---|
| Kickoff | Giulia Neri | 2026-12-22 |

## Commitments and special terms

| Commitment | Agreed in |
|---|---|
| A weekly check-in for the first 60 days | the order form |

## Definition of done

Both depots plan every route in the product.
"""


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = charter.main(argv)
    return code, out.getvalue(), err.getvalue()


def check(text):
    tmp = tempfile.TemporaryDirectory()
    path = os.path.join(tmp.name, "charter.md")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    result = run(["check", path])
    tmp.cleanup()
    return result


class DatesTest(unittest.TestCase):
    def test_end_is_start_plus_term_minus_one_day(self):
        code, out, _ = run(["dates", "--start", "2026-12-15", "--months", "12", "--notice", "60"])
        self.assertEqual(code, 0)
        self.assertIn("end: 2027-12-14", out)
        self.assertIn("notice deadline: 2027-10-15, 60 days before the end", out)

    def test_month_end_is_clamped(self):
        self.assertIn("end: 2027-02-27", run(["dates", "--start", "2026-08-31", "--months", "6"])[1])

    def test_end_given_wins(self):
        out = run(["dates", "--start", "2026-12-15", "--end", "2027-06-30", "--months", "12"])[1]
        self.assertIn("end: 2027-06-30", out)

    def test_no_term_says_not_stated(self):
        out = run(["dates", "--start", "2026-12-15", "--notice", "30"])[1]
        self.assertIn("end: not stated", out)
        self.assertIn("notice deadline: /, no end date", out)

    def test_working_days_skip_the_weekend(self):
        out = run(["dates", "--start", "2026-12-04", "kickoff=+5wd", "first-value=+30d"])[1]
        self.assertIn("kickoff: 2026-12-11", out)
        self.assertIn("first-value: 2027-01-03", out)

    def test_bad_offset_exits_two(self):
        self.assertEqual(run(["dates", "--start", "2026-12-04", "kickoff=next week"])[0], 2)

    def test_missing_start_exits_two(self):
        self.assertEqual(run(["dates", "--months", "12"])[0], 2)


class CheckTest(unittest.TestCase):
    def test_good_charter_is_clean(self):
        code, out, _ = check(GOOD)
        self.assertEqual((code, out.strip()), (0, "check: clean"))

    def test_missing_term_line(self):
        code, out, _ = check(GOOD.replace("- Executive sponsor: Elena Galli, COO\n", ""))
        self.assertEqual(code, 2)
        self.assertIn("Terms: missing line - Executive sponsor:", out)

    def test_notice_in_words_is_refused(self):
        out = check(GOOD.replace("60 days before the end, by 2027-10-15", "two months"))[1]
        self.assertIn("Notice is not 'N days before the end'", out)

    def test_notice_deadline_must_match_the_end(self):
        out = check(GOOD.replace("by 2027-10-15", "by 2027-10-01"))[1]
        self.assertIn("notice deadline 2027-10-01 is not End minus 60 days", out)

    def test_value_must_be_a_number_per_period(self):
        out = check(GOOD.replace("18,000 per year", "eighteen thousand"))[1]
        self.assertIn("Value is not a number", out)

    def test_end_not_stated_is_legal(self):
        text = GOOD.replace("- End: 2027-12-14", "- End: not stated in the signed order form") \
            .replace("60 days before the end, by 2027-10-15", "not stated")
        self.assertEqual(check(text)[0], 0)

    def test_end_before_start(self):
        self.assertIn("is not after Start", check(GOOD.replace("End: 2027-12-14", "End: 2026-12-01"))[1])

    def test_impossible_date(self):
        self.assertIn("2026-02-30 is not a real date", check(GOOD.replace("2026-12-22", "2026-02-30"))[1])

    def test_no_success_criterion(self):
        text = GOOD.replace("| Empty kilometres down | the monthly fleet report | minus 15% | 2027-06-15 |\n", "")
        self.assertIn("Success criteria: no criterion written", check(text)[1])

    def test_missing_section(self):
        self.assertIn("missing section: ## Ramp", check(GOOD.replace("## Ramp", "## Plan"))[1])

    def test_dash_is_a_finding(self):
        self.assertIn("an em-dash or en-dash", check(GOOD.replace("Excluded:", "\u2014 Excluded:"))[1])


if __name__ == "__main__":
    unittest.main()
