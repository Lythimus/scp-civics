"""Offline tests for eop.py: python3 -m unittest discover -s skills/scp-comprehensive-plan/tests"""
import importlib.util
import io
import pathlib
import tempfile
import unittest
from contextlib import redirect_stdout

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "eop.py"
spec = importlib.util.spec_from_file_location("eop", SCRIPT)
eop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eop)

# A cut-down corpus in the converted file's shape: page headings, the siren table split
# across pages with its header repeated, the pick-up list, the reception centers, the
# industrial test schedule with its spanning row, and Annex H's facility table.
FIXTURE = """# test

## Page 63 (printed 57)

| Siren # | PRA | Parish | Town | Street Address | Siren Model | Horn Type | Siren Installed | Pole Installed |
|---|---|---|---|---|---|---|---|---|
| #5 | B3 | St. Charles | Destrehan | Pelican Street | WS-3000 | R | 9/82 | 9/82 |
| #35 | D3* | St. Charles | Ama | LA 18 at Vidal St. | WS-3000 | R | N/A | N/A |

## Page 65 (printed 59)

| Siren # | PRA | Parish | Town | Street Address | Siren Model | Horn Type | Siren Installed | Pole Installed |
|---|---|---|---|---|---|---|---|---|
| #73 | D3 | St. Charles | Luling |  | WS-2908 | F | 12/07 | 12/07 |

## Page 66 (printed 60)

| Industry | Mon. | Tues. | Wed. | Thurs. | Fri. | Sat. | Sun. |
|---|---|---|---|---|---|---|---|
| Plant One | 11:55AM |  |  |  |  |  |  |
| **Sirens Tested the 1st Week of the Month** | | | | | | | |
| Plant Two |  |  |  | 12:05PM |  |  |  |

## Page 74 (printed 68)

### APPENDIX 2

1) Example School (D3)

2) Example Hall (B3)

## Page 75 (printed 69)

1) Example Center; 1 Main St.; Kenner, LA; Serves sections B2, B3 and B4

2) Other Center; 2 Main St.; Westwego, LA; Serves section D3

## Page 99 (printed 93)

| Industry | Address | City, State |
|---|---|---|
| Plant One Works | 1 River Rd | Norco, LA |
"""


class Parse(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        self.tmp.write(FIXTURE)
        self.tmp.close()
        self.d = eop.load(self.tmp.name)

    def tearDown(self):
        pathlib.Path(self.tmp.name).unlink()

    def test_sirens_skip_repeated_header_and_keep_star(self):
        self.assertEqual([r["Siren #"] for r in self.d["sirens"]], ["#5", "#35", "#73"])
        ama = self.d["sirens"][1]
        self.assertEqual((ama["code"], ama["starred"], ama["_page"]), ("D3", True, 63))
        self.assertEqual(self.d["sirens"][2]["Street Address"], "")

    def test_pickups_and_reception(self):
        self.assertEqual([(p["name"], p["code"]) for p in self.d["pickups"]],
                         [("Example School", "D3"), ("Example Hall", "B3")])
        self.assertEqual(self.d["reception"][0]["codes"], ["B2", "B3", "B4"])
        self.assertEqual(self.d["reception"][1]["codes"], ["D3"])

    def test_schedule_spanning_row_becomes_note(self):
        sch = {s["name"]: s for s in self.d["schedule"]}
        self.assertEqual(sch["Plant One"]["times"], ["Mon. 11:55AM"])
        self.assertEqual(sch["Plant One"]["note"], "")
        self.assertEqual(sch["Plant Two"]["note"], "Sirens Tested the 1st Week of the Month")
        self.assertEqual(len(self.d["facilities"]), 1)

    def test_section_output(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            eop.cmd_section(self.d, "d3")
        out = buf.getvalue()
        self.assertIn("#35", out)
        self.assertIn("(no address printed)", out)
        self.assertIn("Example School", out)
        self.assertIn("Other Center", out)
        self.assertNotIn("Example Hall", out)

    def test_industry_lists_both_appendices(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = eop.cmd_industry(self.d, "plant one")
        self.assertEqual(rc, 0)
        self.assertIn("Plant One Works: 1 River Rd", buf.getvalue())
        self.assertIn("Plant One: Mon. 11:55AM", buf.getvalue())
        self.assertEqual(eop.cmd_industry(self.d, "nothing like this"), 1)


@unittest.skipUnless(eop.CORPUS.exists(), "corpus file not present")
class ShippedCorpus(unittest.TestCase):
    """Counts read from the 2026 plan's pages (PDF 63-66, 74, 75, 99)."""

    def test_counts(self):
        d = eop.load()
        self.assertEqual(len(d["sirens"]), 37)
        self.assertEqual(len(d["pickups"]), 33)
        self.assertEqual(len(d["reception"]), 5)
        self.assertEqual(len(d["schedule"]), 16)
        self.assertEqual(len(d["facilities"]), 31)

    def test_known_rows(self):
        d = eop.load()
        s71 = next(r for r in d["sirens"] if r["Siren #"] == "#71")
        self.assertEqual(s71["Street Address"], "Mark and 2nd Streets")
        dow = next(s for s in d["schedule"] if s["name"].startswith("Dow"))
        self.assertEqual(len(dow["times"]), 7)
        self.assertEqual({p["code"] for p in d["pickups"] if p["n"] in (1, 18, 19)}, {"A1", "C1", "D1"})


if __name__ == "__main__":
    unittest.main()
