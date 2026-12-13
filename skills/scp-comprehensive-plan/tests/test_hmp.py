"""Offline tests for hmp.py: python3 -m unittest discover -s skills/scp-comprehensive-plan/tests"""
import argparse
import importlib.util
import io
import json
import pathlib
import tempfile
import unittest
from contextlib import redirect_stdout

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "hmp.py"
spec = importlib.util.spec_from_file_location("hmp", SCRIPT)
hmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hmp)

ROWS = [
    {"id": "S-40", "group": "new", "category": "S", "pages": [130], "printed_pages": ["4-22"],
     "status": "NEW", "priority": "Medium", "target": "1-5 years", "goals": "1,3",
     "title": "Norco Drainage Area (2021 East Bank Master Drainage Plan)", "description": "Evaluate drainage.",
     "funding": "Parish Budget, BRIC, HMGP Grant Funding", "responsible": "St. Charles Parish Public Works",
     "hazards": "Flooding", "comments": "Projects including but not limited to the following: • Norco - Clayton Pond"},
    {"id": "ES-3", "group": "deleted", "category": "ES", "pages": [146], "printed_pages": ["4-38"],
     "status": "Deleted - Not a profiled hazard", "priority": "High", "target": "N/A", "goals": "1,2,3",
     "title": "Hazardous Materials Sites", "description": "Coordinate with the Coast Guard.",
     "funding": "Staff Time", "responsible": "St. Charles Parish DHSEP, U.S. Coast Guard",
     "hazards": "Hazardous Materials", "comments": ""},
]


def args(**kw):
    base = dict(group=None, category=None, hazard=None, status=None, lead=None, funding=None, text=None)
    base.update(kw)
    return argparse.Namespace(**base)


class Filters(unittest.TestCase):
    def test_group_and_category(self):
        self.assertTrue(hmp.matches(ROWS[0], args(group="new", category="s")))
        self.assertFalse(hmp.matches(ROWS[1], args(group="new")))

    def test_substring_fields_are_case_insensitive(self):
        self.assertTrue(hmp.matches(ROWS[0], args(funding="bric", lead="public works", hazard="flood")))
        self.assertFalse(hmp.matches(ROWS[1], args(hazard="flood")))

    def test_text_searches_comments(self):
        self.assertTrue(hmp.matches(ROWS[0], args(text="clayton")))
        self.assertFalse(hmp.matches(ROWS[1], args(text="clayton")))


class Output(unittest.TestCase):
    def test_where_gives_pdf_and_printed_page(self):
        self.assertEqual(hmp.where(ROWS[0]), "PDF p130 (printed 4-22)")

    def test_show_marks_missing_comment(self):
        self.assertIn("2025 comment: (none printed)", hmp.show(ROWS[1]))

    def test_summary_counts(self):
        text = hmp.summary(ROWS)
        self.assertIn("| S Structural Projects | 0 | 1 | 0 | 0 | 1 |", text)
        self.assertIn("| all | 0 | 1 | 0 | 1 | 2 |", text)


class Cli(unittest.TestCase):
    def test_show_by_id_through_main(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(ROWS, f)
        saved = hmp.load.__defaults__
        hmp.load.__defaults__ = (pathlib.Path(f.name),)
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                hmp.main(["show", "s-40:"])
            self.assertIn("## S-40: Norco Drainage Area", buf.getvalue())
        finally:
            hmp.load.__defaults__ = saved


class ShippedData(unittest.TestCase):
    """Checks the committed data file, when present, against what the conversion verified."""

    def setUp(self):
        if not hmp.DATA.exists():
            self.skipTest("data file not in this checkout")
        self.actions = hmp.load()

    def test_counts_match_the_plan(self):
        groups = {g: sum(1 for a in self.actions if a["group"] == g) for g in hmp.GROUPS}
        self.assertEqual(groups, {"previous": 50, "new": 51, "completed": 28, "deleted": 9})

    def test_ids_unique_and_fields_present(self):
        ids = [a["id"] for a in self.actions]
        self.assertEqual(len(ids), len(set(ids)))
        for a in self.actions:
            for f in ("title", "description", "status", "priority", "responsible"):
                self.assertTrue(a[f], (a["id"], f))
            self.assertIn(a["priority"], {"High", "Medium", "Low"})


if __name__ == "__main__":
    unittest.main()
