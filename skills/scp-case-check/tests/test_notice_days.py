"""Offline tests for notice_days.py: python3 -m unittest discover -s skills/scp-case-check/tests

Dates are invented. Nothing here refers to a real hearing.
"""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import notice_days as nd  # noqa: E402

D = dt.date.fromisoformat
HEARING = D("2030-03-21")  # a Thursday


class Thursdays(unittest.TestCase):
    def test_on_a_thursday_is_that_day(self):
        self.assertEqual(nd.last_thursday_on_or_before(HEARING), HEARING)

    def test_other_days_step_back(self):
        self.assertEqual(nd.last_thursday_on_or_before(D("2030-03-20")), D("2030-03-14"))
        self.assertEqual(nd.last_thursday_on_or_before(D("2030-03-22")), HEARING)

    def test_every_result_is_a_thursday(self):
        for offset in range(14):
            day = nd.last_thursday_on_or_before(HEARING + dt.timedelta(days=offset))
            self.assertEqual(day.weekday(), nd.THURSDAY)


class Deadlines(unittest.TestCase):
    def test_rezoning_has_publication_sign_and_mail(self):
        lines = nd.deadlines(nd.RULES["rezoning"], HEARING)
        self.assertEqual(len(lines), 4)
        # 15 days before 3/21 is 3/6 (a Wednesday), so the latest Thursday is 2/28.
        self.assertIn("2030-02-28", lines[0])
        self.assertIn("(21 days ahead)", lines[0])
        self.assertIn("at least 3 in separate weeks", lines[1])
        self.assertIn("Thu 2030-02-28, Thu 2030-03-07, Thu 2030-03-14", lines[1])
        self.assertIn("sign posting: Mon 2030-03-11", lines[2])
        self.assertIn("abutting owners: Mon 2030-03-11", lines[3])

    def test_plan_has_only_publication(self):
        lines = nd.deadlines(nd.RULES["plan"], HEARING)
        self.assertEqual(len(lines), 1)
        self.assertIn("2030-03-07", lines[0])

    def test_every_rule_cites_a_source(self):
        for name, rule in nd.RULES.items():
            self.assertTrue(rule["cite"], name)


class Audit(unittest.TestCase):
    rule = nd.RULES["rezoning"]

    def questions(self, published):
        return [l for l in nd.audit(self.rule, HEARING, [D(p) for p in published]) if l.startswith("QUESTION")]

    def test_three_weeks_in_time_raises_nothing(self):
        self.assertEqual(self.questions(["2030-02-28", "2030-03-07", "2030-03-14"]), [])

    def test_duplicates_collapse(self):
        lines = nd.audit(self.rule, HEARING, [D("2030-02-28"), D("2030-02-28")])
        self.assertEqual(lines[0].count("2030-02-28"), 1)

    def test_after_the_hearing_is_not_counted(self):
        qs = self.questions(["2030-02-28", "2030-03-07", "2030-03-14", "2030-03-28"])
        self.assertEqual(len(qs), 1)
        self.assertIn("after the hearing", qs[0])

    def test_nothing_on_or_before(self):
        qs = self.questions(["2030-03-28"])
        self.assertTrue(any("no publication on or before" in q for q in qs))

    def test_on_the_hearing_day_is_noted(self):
        lines = nd.audit(self.rule, HEARING, [D("2030-02-28"), D("2030-03-07"), HEARING])
        self.assertIn("Note: one publication ran on the hearing date itself", lines)

    def test_short_lead_is_a_question_not_a_defect(self):
        qs = self.questions(["2030-03-07", "2030-03-14", "2030-03-21"])
        self.assertTrue(any("lead time is 14 days" in q and "Ask staff" in q for q in qs))

    def test_too_few_publications(self):
        qs = self.questions(["2030-02-28", "2030-03-07"])
        self.assertTrue(any("2 publications found; rule is at least 3" in q for q in qs))

    def test_same_week_counts_once(self):
        # Three dates, two of them in one ISO week.
        qs = self.questions(["2030-02-28", "2030-03-04", "2030-03-07"])
        self.assertTrue(any("2 separate weeks" in q for q in qs))

    def test_plan_rule_skips_week_check(self):
        lines = nd.audit(nd.RULES["plan"], HEARING, [D("2030-03-07")])
        self.assertFalse([l for l in lines if l.startswith("QUESTION")])


if __name__ == "__main__":
    unittest.main()
