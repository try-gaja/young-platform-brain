import contextlib, csv, io, os, tempfile, unittest
import rates

COLUMNS = ["campaign", "contact", "company", "segment", "signal", "angle", "touch", "status", "reply_date", "class"]


def sends(campaign, count, segment="Seg", signal="hub", angle=lambda n: "a", replies=None, bounced=()):
    """One row per contact at touch 1, a reply on the touch the dict names: {n: (touch, class)}."""
    replies = replies or {}
    rows = []
    for n in range(1, count + 1):
        status = "bounced" if n in bounced else "sent"
        touch, kind = replies.get(n, (None, None))
        last = touch or 1
        for t in range(1, last + 1):
            reply = n in replies and t == last
            rows.append({"campaign": campaign, "contact": f"{campaign}-{n}@x.example", "company": f"{campaign} co {n}",
                         "segment": segment, "signal": signal(n) if callable(signal) else signal, "angle": angle(n),
                         "touch": str(t), "status": status,
                         "reply_date": f"2026-11-{10 + t:02d}" if reply else "", "class": kind if reply else ""})
    return rows


def run(rows, *flags, columns=COLUMNS):
    tmp = tempfile.TemporaryDirectory()
    path = os.path.join(tmp.name, "sends.csv")
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = rates.main([path, *flags])
    tmp.cleanup()
    return code, out.getvalue(), err.getvalue()


def campaign_row(text, name):
    return next(line for line in text.splitlines() if line.startswith(f"| {name} |"))


def section(text, heading):
    rest = text[text.index(heading) + len(heading):]
    end = rest.find("\n## ")
    return rest if end < 0 else rest[:end]


class VerdictTest(unittest.TestCase):
    def test_keep_on_positive_per_account(self):
        rows = sends("Logistics", 40, replies={1: (1, "interested"), 3: (2, "referral"), 7: (3, "objection")})
        code, out, _ = run(rows)
        self.assertEqual(code, 0)
        row = campaign_row(out, "Logistics")
        self.assertIn("| keep |", row)
        self.assertIn("5.0% (2/40)", row)

    def test_stop_on_opt_outs(self):
        rows = sends("Retail", 40, replies={2: (1, "unsubscribe"), 11: (1, "unsubscribe"), 25: (2, "unsubscribe")})
        row = campaign_row(run(rows)[1], "Retail")
        self.assertIn("| stop |", row)
        self.assertIn("opt-outs at 7.5% (3/40)", row)

    def test_stop_on_delivery_before_anything_else(self):
        rows = sends("Bounce", 40, replies={1: (1, "interested"), 2: (1, "interested")}, bounced=range(3, 6))
        row = campaign_row(run(rows)[1], "Bounce")
        self.assertIn("| stop |", row)
        self.assertIn("delivery: 7.5% (3/40) bounced", row)

    def test_keep_too_early_under_the_floor(self):
        rows = sends("Small", 12)
        row = campaign_row(run(rows)[1], "Small")
        self.assertIn("| keep |", row)
        self.assertIn("too early: 12 of 30 accounts touched", row)

    def test_stop_on_no_positive_from_twice_the_floor(self):
        rows = sends("Dead", 60, replies={4: (1, "objection")})
        self.assertIn("no positive reply from 60 accounts touched", campaign_row(run(rows)[1], "Dead"))

    def test_change_names_the_segment_when_they_answer_no(self):
        replies = {n: (1, "objection") for n in range(1, 6)}
        replies[9] = (2, "interested")
        rows = sends("Mixed", 60, replies=replies)
        row = campaign_row(run(rows)[1], "Mixed")
        self.assertIn("| change |", row)
        self.assertIn("test the segment or the signal", row)

    def test_questions_are_not_a_no(self):
        replies = {n: (1, "question") for n in range(1, 6)}
        replies[9] = (2, "interested")
        row = campaign_row(run(sends("Curious", 60, replies=replies))[1], "Curious")
        self.assertIn("test the angle or the offer", row)

    def test_a_class_added_later_counts_as_a_reply(self):
        rows = sends("C", 40, replies={1: (1, "asks for a case study")})
        code, out, _ = run(rows)
        self.assertIn("| 1 | 0 | 0.0% (0/40)", campaign_row(out, "C"))
        self.assertIn("| asks for a case study | 1 |", section(out, "## Classes"))

    def test_change_names_the_angle_when_few_answer(self):
        rows = sends("Quiet", 60, replies={9: (2, "interested")})
        self.assertIn("test the angle or the offer", campaign_row(run(rows)[1], "Quiet"))

    def test_thresholds_come_from_the_flags(self):
        rows = sends("Logistics", 40, replies={1: (1, "interested")})
        self.assertIn("| change |", campaign_row(run(rows, "--keep-at", "0.05")[1], "Logistics"))


class ScoringTest(unittest.TestCase):
    def test_out_of_office_is_not_the_first_reply(self):
        rows = sends("C", 40, replies={1: (1, "out of office")})
        rows += [dict(rows[0], touch="2", reply_date="2026-11-20", **{"class": "interested"})]
        code, out, _ = run(rows)
        self.assertIn("| 1 | 1 | 2.5% (1/40)", campaign_row(out, "C"))
        self.assertIn("| interested | 1 |", section(out, "## Classes"))

    def test_only_the_first_reply_is_scored(self):
        rows = sends("C", 40, replies={1: (1, "objection")})
        rows += [dict(rows[0], touch="2", reply_date="2026-11-20", **{"class": "interested"})]
        self.assertIn("| 1 | 0 | 0.0% (0/40)", campaign_row(run(rows)[1], "C"))

    def test_unclassed_reply_counts_and_is_never_positive(self):
        rows = sends("C", 40, replies={1: (1, "")})
        rows[0]["reply_date"] = "2026-11-11"
        code, out, _ = run(rows)
        self.assertIn("| 1 | 0 |", campaign_row(out, "C"))
        self.assertIn("Unclassed replies: 1", out)

    def test_angle_counts_the_reply_on_the_row_it_sits_on(self):
        rows = sends("C", 40, angle=lambda n: "kilometres" if n % 2 else "overtime",
                     replies={1: (1, "interested"), 3: (1, "interested"), 2: (1, "objection")})
        angle = section(run(rows)[1], "## By angle")
        self.assertIn("| kilometres | 20 | 20 | 2 | 2 | 10.0% (2/20)", angle)
        self.assertIn("| overtime | 20 | 20 | 1 | 0 | 0.0% (0/20)", angle)

    def test_small_cell_is_marked(self):
        rows = sends("C", 40, signal=lambda n: "hub" if n <= 30 else "hiring")
        signal = section(run(rows)[1], "## By signal")
        self.assertIn("| hiring | 10 | 10 | 0 | 0 | 0.0% (0/10) | 0.0% (0/10) | 0.0% (0/10) | small |", signal)
        self.assertIn("| hub | 30 |", signal)

    def test_touch_sorts_by_number(self):
        rows = sends("C", 40, replies={1: (3, "interested")})
        touch = section(run(rows)[1], "## By touch")
        self.assertLess(touch.index("| 1 |"), touch.index("| 3 |"))


class InputTest(unittest.TestCase):
    def test_missing_column_exits_two(self):
        code, _, err = run(sends("C", 3), columns=["campaign", "contact", "company", "touch"])
        self.assertEqual(code, 2)
        self.assertIn("missing column status", err)

    def test_campaign_filter_with_no_row_exits_two(self):
        code, _, err = run(sends("C", 3), "--campaign", "Other")
        self.assertEqual(code, 2)
        self.assertIn("no row for campaign Other", err)

    def test_campaign_filter_keeps_one(self):
        code, out, _ = run(sends("A", 3) + sends("B", 3), "--campaign", "b")
        self.assertNotIn("| A |", out)
        self.assertIn("| B |", out)

    def test_unknown_dimension_exits_two(self):
        self.assertEqual(run(sends("C", 3), "--by", "mood")[0], 2)


if __name__ == "__main__":
    unittest.main()
