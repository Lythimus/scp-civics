"""Offline tests for flum.py: python3 -m unittest discover -s skills/scp-comprehensive-plan/tests"""
import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "flum.py"
spec = importlib.util.spec_from_file_location("flum", SCRIPT)
flum = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flum)


class Fields(unittest.TestCase):
    def test_private_fields_never_requested(self):
        for f in ("hyperlink", "lgl_desc", "created_user", "last_edited_user", "acres_3j"):
            self.assertNotIn(f, flum.FLUM_FIELDS + flum.ZONING_FIELDS)


class Lines(unittest.TestCase):
    def test_base_polygon(self):
        a = {"dev_type": "Commercial", "ordinance": " ", "pzr": " ", "notes": " ", "last_edited_date": None}
        self.assertEqual(flum.flum_line(a), "FLUM: Commercial")
        self.assertFalse(flum.amended(a))

    def test_changed_polygon(self):
        a = {"dev_type": "Heavy Industrial", "ordinance": "24-7-10 ", "pzr": "2024-11-R ", "notes": " ",
             "last_edited_date": 1743798242000}
        line = flum.flum_line(a)
        self.assertIn("ordinance 24-7-10 (P&Z case 2024-11-R)", line)
        self.assertIn("last edited 2025-04-04", line)
        self.assertTrue(flum.amended(a))

    def test_note_only_counts_as_change(self):
        self.assertTrue(flum.amended({"ordinance": None, "pzr": " ", "notes": "reshaped extent"}))


if __name__ == "__main__":
    unittest.main()
