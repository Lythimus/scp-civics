"""Offline tests for mdp_index.py and legistar_harvest.py:
python3 -m unittest discover -s skills/scp-master-drainage-plan/tests

Synthetic tables and titles are invented. One test reads the shipped corpus, which is read-only,
so a change in its counts means the parser changed. The status generators are not run here,
because they write tracked files.
"""
import argparse
import csv
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import legistar_harvest as lh  # noqa: E402
import mdp_index as mi  # noqa: E402

EAST = """# Invented East Bank Volume

East Bank drainage, invented for tests.

## Page 3

**Table 1: Phase 1 Projects**

| Phase 1 Projects | Cost |
|---|---|
| 1-1: Example Canal Widening<br>Clear 1,000 LF<br>Replace weir | $ 1,000,000.00 |
| 1-2: Sample Culvert | $ 500,000.00 |
| Phase 1 Subtotal | $ 1,500,000.00 |

> **Note:** 1-2 is printed with a cost that disagrees with the narrative.

![Figure](images/invented-east-p03-fig1.jpg)

> **Figure description:** A map of Example Canal and the Sample Culvert outfall.

## Page 4

**Table 2: Phase 2 Projects**

| Phase 2 Projects | Cost |
|---|---|
| 2-1: Example Pump Station | $ 300.00 |
| 2-2 (Alternative): Example Gravity Drain | $ 200.00 |
| Phase 2 Subtotal | $ 300.00 |

**Table 3: Phase 3 Projects**

| Phase 3 Projects | Cost |
|---|---|
| 3-1: Example Ditch | $ 4,000.00 |
| 3-2: Sample Ditch | $ 6,000.00 |
| Phase 3 Subtotal | $ 9,900.00 |

The Example Canal is named again in running text.
"""

WEST = """# Invented West Bank Watershed

West Bank drainage, invented for tests.

## Page 7

**Table 1: Improvement Groups**

| Priority | Group | Name | 25-yr Cost | 100-yr Cost |
|---|---|---|---|---|
| 2 | IG-2<br>IG-3<br>Subtotal | North Example Lateral<br>South Example Lateral | $10<br>$20<br>$30 | $1<br>$2<br>$3 |
| 3 | IG-4 | Example Pond | $5 | $6 |
| | | Total Cost | $35 | $9 |

## Page 8

**Table 2: Stacked Badly**

| Priority | Group | Name | 25-yr Cost | 100-yr Cost |
|---|---|---|---|---|
| 4 | IG-5<br>IG-6 | Only One Name | $5<br>$6 | $7<br>$8 |
"""


def corpus(tmp):
    Path(tmp, "invented-east.md").write_text(EAST)
    Path(tmp, "invented-west.md").write_text(WEST)
    Path(tmp, "STATUS.md").write_text("# not a plan document\n")
    return tmp


def run(fn, **kw):
    out = io.StringIO()
    with redirect_stdout(out):
        code = fn(argparse.Namespace(**kw))
    return code, out.getvalue()


class Parse(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = corpus(tmp.name)

    def test_parse_doc(self):
        doc, bank, tables, figures, pages = mi.parse_doc(str(Path(self.dir, "invented-east.md")))
        self.assertEqual((doc, bank), ("invented-east", "east"))
        self.assertEqual([t["table"] for t in tables], [1, 2, 3])
        self.assertEqual(tables[0]["page"], 3)
        self.assertEqual(len(tables[0]["notes"]), 1)
        self.assertEqual(figures[0]["figure"], "1")
        self.assertIn("Sample Culvert outfall", figures[0]["description"])
        self.assertIn(4, pages)

    def test_phase_rows(self):
        _, _, tables, _, _ = mi.parse_doc(str(Path(self.dir, "invented-east.md")))
        rows = mi.phase_rows(tables[0])
        self.assertEqual([r["row_kind"] for r in rows], ["project", "project", "subtotal"])
        self.assertEqual(rows[0]["project_id"], "1-1")
        self.assertEqual(rows[0]["scope"], "Clear 1,000 LF / Replace weir")
        self.assertEqual(rows[2]["cost"], 1500000.0)
        alt = mi.phase_rows(tables[1])[1]
        self.assertIn("alternative row", alt["needs_review"])

    def test_unlabelled_subtotal(self):
        t = {"rows": [["Phase 9 Projects", "Cost"], ["9-1: Example", "$ 100.00"], ["9-2: Sample", "$ 500.00"],
                      ["", "$ 600.00"], ["", "$ 700.00"]]}
        rows = mi.phase_rows(t)
        self.assertEqual(rows[2]["row_kind"], "subtotal")
        self.assertIn("label lost", rows[2]["name"])
        self.assertIn("no project ID", rows[3]["needs_review"])

    def test_group_rows_stacked_and_misaligned(self):
        _, bank, tables, _, _ = mi.parse_doc(str(Path(self.dir, "invented-west.md")))
        self.assertEqual(bank, "west")
        recs = mi.table_records(tables[0])
        projects = [r for r in recs if r["row_kind"] == "project"]
        self.assertEqual([(r["project_id"], r["name"]) for r in projects],
                         [("IG-2", "North Example Lateral"), ("IG-3", "South Example Lateral"), ("IG-4", "Example Pond")])
        self.assertEqual((projects[1]["cost_25yr"], projects[1]["cost_100yr"]), (20.0, 2.0))
        bad = mi.table_records(tables[1])
        self.assertEqual(len(bad), 1)
        self.assertEqual(bad[0]["project_id"], "IG-5; IG-6")
        self.assertIn("misaligned", bad[0]["needs_review"])
        self.assertIsNone(bad[0].get("cost_25yr"))

    def test_note_flags_named_row_and_totals(self):
        _, _, tables, _, _ = mi.parse_doc(str(Path(self.dir, "invented-east.md")))
        recs = mi.table_records(tables[0])
        self.assertEqual(recs[0]["needs_review"], "")
        self.assertIn("printed-value note", recs[1]["needs_review"])
        self.assertIn("printed-value note", recs[2]["needs_review"])

    def test_money_and_cost_cells(self):
        self.assertEqual(mi.money("about $ 1,234.50 total"), 1234.5)
        self.assertIsNone(mi.money("TBD"))
        self.assertEqual(mi.cell_cost("S 2,480,000.00"), 2480000.0, "an OCR'd dollar sign reads as S")
        self.assertIsNone(mi.cell_cost("12"), "two digits are a page or row number, not a cost")
        self.assertEqual(mi.cells(r"| a | b \| c |"), ["a", r"b \| c"])


class Commands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = corpus(tmp.name)

    def test_check(self):
        code, out = run(mi.cmd_check, mdp=self.dir)
        self.assertEqual(code, 1)
        self.assertIn("UNCHECKED invented-east p04 table 2", out)
        self.assertIn("UNCHECKED invented-west p08 table 2", out)
        self.assertIn("MISMATCH invented-east p04 table 3 [cost] Phase 3 Subtotal: printed 9,900.00, rows sum to 10,000.00", out)
        # Table 1 east (1 sum) and west table 1: subtotal and total, in both cost columns (4 sums).
        self.assertIn("5 sums match, 1 mismatch, 2 tables unchecked", out)

    def test_find_labels_evidence(self):
        code, out = run(mi.cmd_find, mdp=self.dir, terms=["Example Canal"])
        self.assertEqual(code, 0)
        self.assertIn("PROJECT  invented-east p03 table 1  1-1 Example Canal Widening  $1,000,000", out)
        self.assertIn("FIGURE   invented-east p03 fig 1", out)
        self.assertIn("TEXT     invented-east p04", out)
        code, _ = run(mi.cmd_find, mdp=self.dir, terms=["Nowhere Bayou"])
        self.assertEqual(code, 1)

    def test_build_writes_csvs(self):
        with tempfile.TemporaryDirectory() as out_dir:
            run(mi.cmd_build, mdp=self.dir, out=out_dir)
            rows = list(csv.DictReader(Path(out_dir, "projects.csv").read_text().splitlines()))
            figs = list(csv.DictReader(Path(out_dir, "figures.csv").read_text().splitlines()))
        self.assertEqual(rows[0]["cost"], "1000000")
        self.assertEqual(len(figs), 1)

    def test_federal_classes(self):
        with tempfile.TemporaryDirectory() as idx:
            with open(Path(idx, "status.csv"), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["project_no", "name", "notes", "links"])
                w.writerow(["P300001", "Example Canal", "HMGP grant; HMGP again; needs a USACE Section 404 permit",
                            "https://example.invalid/FEMA"])
                w.writerow(["P300002", "Sample Ditch", "GOMESA funds", ""])
                w.writerow(["P300003", "Quiet Ditch", "parish general fund", ""])
            hits = mi.federal_hits(idx)
        found = sorted((h[1], h[2], h[3]) for h in hits)
        self.assertIn(("P300001 Example Canal", "money", "HMGP"), found)
        self.assertIn(("P300001 Example Canal", "permit", "USACE"), found)
        self.assertIn(("P300002 Sample Ditch", "revenue-sharing", "GOMESA"), found)
        self.assertEqual(sum(1 for h in found if h[2] == "HMGP"), 1, "a marker counts once per row")
        self.assertFalse(any(h[2] == "FEMA" for h in found), "links are not searched")
        self.assertFalse(any("Quiet" in h[0] for h in found))


class ShippedCorpus(unittest.TestCase):
    def test_check_counts_are_stable(self):
        code, out = run(mi.cmd_check, mdp=mi.DEFAULT_MDP)
        # Five known printed-value mismatches; see references/known-discrepancies.md.
        self.assertIn("105 sums match, 5 mismatch, 3 tables unchecked", out)
        self.assertEqual(code, 1)


class Harvest(unittest.TestCase):
    def test_classify(self):
        cases = {
            "Final Change Order No. 3 for Example Canal": "final change order",
            "Change Order No. 1 for Example Canal": "change order",
            "Amendment No. 2 to the agreement": "amendment",
            "Agreement for professional services with Example Engineers": "services agreement",
            "Authorizing execution of a contract with Example Builders": "construction contract",
            "Acquisition of a drainage servitude": "land or servitude",
            "Application for federally funded mitigation": "funding",
            "Something else": "other",
        }
        for title, want in cases.items():
            self.assertEqual(lh.classify(title), want, title)

    def test_project_name(self):
        self.assertEqual(lh.project_name("Change Order No. 2 for the Example Canal Pump Station, Project No. P301234",
                                         "P301234"), "Example Canal Pump Station")
        self.assertEqual(lh.project_name("Final payment for Sample Ditch Improvements (P301235)", "P301235"),
                         "Sample Ditch Improvements")
        self.assertEqual(lh.project_name("Contract under P301236, Example Bank Stabilization, with Example Builders",
                                         "P301236"), "Example Bank Stabilization")
        self.assertEqual(lh.project_name("Item for P301237, Parish, things", "P301237"), "")

    def test_bare_no(self):
        self.assertEqual(lh.bare_no("P 301234-2A"), "P301234")
        self.assertEqual(lh.bare_no("none"), "")

    def test_drainage_filters(self):
        self.assertTrue(lh.DRAINAGE.search("Example Canal culvert"))
        self.assertTrue(lh.NOT_DRAINAGE.search("Example lift station rehabilitation"))
        self.assertEqual(lh.PROJ_NO.findall("P301234-1 and S301235"), ["P301234-1", "S301235"])

    def test_parish_report_keeps_dropped_and_renumbered(self):
        with tempfile.TemporaryDirectory() as d:
            current, prior = Path(d, "oct.csv"), Path(d, "jul.csv")
            with open(current, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["project", "project_no", "july_project", "status"])
                w.writerow(["Example Canal", "P309999", "Example Canal (July)", "Bid"])
                w.writerow([next(iter(lh.NOT_JOINED_BY_NUMBER)), "P300003", "", "Design"])
            with open(prior, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["project", "project_no", "status"])
                w.writerow(["Example Canal (July)", "P300001", "Design"])
                w.writerow(["Sample Ditch", "P300002", "Construction"])
            by_no, by_old = lh.parish_report(current, prior)
        self.assertEqual(by_no["P309999"][0]["project"], "Example Canal")
        self.assertEqual(by_old["P300001"][0]["project"], "Example Canal", "renumbered projects reach old matters")
        self.assertIn("not listed 10/8/2026", by_no["P300002"][0]["status"])
        self.assertNotIn("P300003", by_no, "an excepted line is not joined by number")

    def test_parish_report_missing_files(self):
        self.assertEqual(lh.parish_report("/nonexistent/a.csv", "/nonexistent/b.csv"), ({}, {}))


if __name__ == "__main__":
    unittest.main()
