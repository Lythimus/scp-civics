"""Offline tests for code_search.py: python3 -m unittest discover -s skills/scp-ordinances/tests

The code's text is never shipped (Municode's terms), so every passage here is invented, and the
build runs on synthetic word boxes in place of a PDF. Legistar is patched or skipped.
"""
import argparse
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import code_search as cs  # noqa: E402


def row(text, y, x=72.0):
    """One line of words at height y, 6 points a character with a space between words."""
    words = []
    for w in text.split():
        words.append((x, y, x + 6 * len(w), y + 10, w))
        x += 6 * len(w) + 6
    return words


def page(*lines, top=60):
    return [w for i, line in enumerate(lines) for w in row(line, top + 14 * i)]


PAGES = [
    page("SUPPLEMENT NO. 99", "Update pages for the invented code.",
         "This supplement includes Ordinance No. 30-1-5, adopted January 7, 2030."),
    page("ARTICLE I. ESTABLISHMENT OF THE INVENTED PARISH",
         "Section A. Name.", "The invented parish keeps its invented name.", "Supp. No. 99 3"),
    [],  # a blank verso
    page("Chapter 2 *", "Sec. 2-1. Definitions.", "Servitude means an invented strip of land for this test.",
         "Sec. 2-2. Culverts.", "Every culvert shall be inspected by an invented direc-",
         "tor each spring.", "Supp. No. 98 12"),
    page("ZONING ORDINANCE OF 1981 *", "Section I. Purpose.", "Invented purposes of zoning.",
         "Section II. Districts.", "R-1A districts allow invented uses only.", "Supp. No. 99 401"),
    page("SUBDIVISION REGULATIONS OF 1981 *", "I. General.", "Invented plats need invented approval."),
]


def build(tmp, **extra):
    pdf = Path(tmp) / "invented-code.pdf"
    pdf.write_bytes(b"")
    args = argparse.Namespace(pdf=str(pdf), dir=str(Path(tmp) / "index"),
                              supplement=None, through=None, through_date=None, **extra)
    out = io.StringIO()
    with mock.patch.object(cs, "page_words", lambda p: PAGES), \
            mock.patch.object(cs, "page_ink", lambda p, n: 0.0), redirect_stdout(out):
        cs.cmd_build(args)
    return out.getvalue(), args.dir


def run(fn, **kw):
    out = io.StringIO()
    with redirect_stdout(out):
        fn(argparse.Namespace(**kw))
    return out.getvalue()


class Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.report, cls.dir = build(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_report(self):
        self.assertIn("Text from Supplement 99, codified through Ord. 30-1-5 (2030-01-07)", self.report)
        self.assertIn("blank 1", self.report)
        for part in ("Home Rule Charter: 2", "Chapter 2: 2", "Appendix A: 3", "Appendix C: 2"):
            self.assertIn(part, self.report)

    def test_search_finds_section_with_page_facts(self):
        out = run(cs.cmd_search, terms="culvert", chapter=None, limit=25, no_legistar=True, dir=self.dir)
        self.assertIn("Legistar check skipped", out)
        self.assertIn("Sec. 2-2. Culverts (Chapter 2)", out)
        self.assertIn("PDF p. 4; printed p. 12; page last changed Supp. 98", out)
        self.assertIn("[culvert]", out)

    def test_search_hyphen_rejoined(self):
        out = run(cs.cmd_search, terms="director", chapter=None, limit=25, no_legistar=True, dir=self.dir)
        self.assertIn("Sec. 2-2", out)

    def test_search_prefix_fallback_and_chapter_filter(self):
        out = run(cs.cmd_search, terms="servitu", chapter=None, limit=25, no_legistar=True, dir=self.dir)
        self.assertIn("prefix matches", out)
        self.assertIn("Sec. 2-1", out)
        out = run(cs.cmd_search, terms="invented", chapter="A", limit=25, no_legistar=True, dir=self.dir)
        self.assertIn("Appendix A Sec. II", out)
        self.assertNotIn("Sec. 2-", out)

    def test_get_each_section_form(self):
        for asked, label in (("2-2", "Sec. 2-2. Culverts"), ("Sec. 2-1", "Sec. 2-1. Definitions"),
                             ("App. A II", "Appendix A Sec. II. Districts"), ("App. C I", "Appendix C Sec. I. General"),
                             ("Charter I A", "Charter Art. I Sec. A")):
            out = run(cs.cmd_get, section=asked, page=None, max_chars=12000, no_legistar=True, dir=self.dir)
            self.assertIn(label, out, asked)
            self.assertIn("Unverified PDF text", out)
        out = run(cs.cmd_get, section="2-2", page=None, max_chars=12000, no_legistar=True, dir=self.dir)
        self.assertIn("inspected by an invented director each spring", out)

    def test_get_unknown_section(self):
        with self.assertRaises(SystemExit) as e:
            run(cs.cmd_get, section="2", page=None, max_chars=100, no_legistar=True, dir=self.dir)
        self.assertIn("no section '2'", str(e.exception))
        self.assertIn("Close: 2-1, 2-2", str(e.exception))

    def test_missing_vintage_stops_the_build(self):
        with tempfile.TemporaryDirectory() as d:
            pdf = Path(d) / "x.pdf"
            pdf.write_bytes(b"")
            args = argparse.Namespace(pdf=str(pdf), dir=d, supplement=None, through=None, through_date=None)
            with mock.patch.object(cs, "page_words", lambda p: PAGES[1:]), \
                    mock.patch.object(cs, "page_ink", lambda p, n: 0.0), redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as e:
                    cs.cmd_build(args)
        self.assertIn("An index needs a vintage", str(e.exception))


class Layout(unittest.TestCase):
    def test_split_page_strips_heads_and_footer(self):
        words = page("APPENDIX A—ZONING", "§ 2-2", "Body line stays.", "Supp. No. 7 12")
        heads, body, printed, supp = cs.split_page(words)
        self.assertEqual(heads, ["APPENDIX A—ZONING", "§ 2-2"])
        self.assertEqual(" ".join(w[4] for w in body), "Body line stays.")
        self.assertEqual((printed, supp), ("12", 7))

    def test_two_columns_read_left_then_right(self):
        words = []
        for i in range(12):
            words += row(f"left{i} aa bb cc", 60 + 14 * i, x=60)
            words += row(f"right{i} dd ee ff", 60 + 14 * i, x=340)
        self.assertIsNotNone(cs.find_gutter(words))
        lines = cs.reading_order(words)
        self.assertEqual(lines[0], "left0 aa bb cc")
        self.assertEqual(lines[12], "right0 dd ee ff")

    def test_short_page_is_one_column(self):
        self.assertIsNone(cs.find_gutter(row("too few words", 60)))

    def test_join_hyphens(self):
        self.assertEqual(cs.join_hyphens(["an invented direc-", "tor"]), ["an invented director"])
        self.assertEqual(cs.join_hyphens(["the right-of-", "way"]), ["the right-of-way"])
        self.assertEqual(cs.join_hyphens(["ends with A-", "Next"]), ["ends with A-", "Next"])

    def test_cover_vintage_bad_month(self):
        self.assertIsNone(cs.cover_vintage([page("SUPPLEMENT NO. 1", "Ordinance No. 1-1-1, adopted Smarch 1, 2030.")]))


class Sections(unittest.TestCase):
    def test_normalize_section(self):
        cases = {"2-2": "2-2", "Sec. 2-2": "2-2", "§ 20.5-3.1.": "20.5-3.1", "Section 2-2": "2-2",
                 "App. A XV": "App-A-XV", "Appendix C, Sec. II": "App-C-II", "app a section iv": "App-A-IV",
                 "Charter III C": "Charter-III-C", "Art. II": "Charter-II", "Charter Art. IV, Sec. B": "Charter-IV-B",
                 "nonsense": "nonsense"}
        for asked, want in cases.items():
            self.assertEqual(cs.normalize_section(asked), want, asked)

    def test_display_sid(self):
        self.assertEqual(cs.display_sid("App-A"), "Appendix A front matter")
        self.assertEqual(cs.display_sid("Charter-III-C"), "Charter Art. III Sec. C")
        self.assertEqual(cs.display_sid("Ch-2"), "Chapter 2 front matter")
        self.assertEqual(cs.display_sid("Index"), "Index")
        self.assertEqual(cs.display_sid("2-2"), "Sec. 2-2")

    def test_fts_query_neutralises_operators(self):
        self.assertEqual(cs.fts_query('culvert OR "public works" NEAR(x'), '"culvert" "OR" "public works" "NEARx"')
        self.assertEqual(cs.fts_query("culv", prefix=True), '"culv"*')
        self.assertEqual(cs.fts_query("*** ()"), "")


def ordinance(num, title, status="Enacted", passed="2030-03-01"):
    return {"MatterEnactmentNumber": num, "MatterTitle": title, "MatterStatusName": status,
            "MatterPassedDate": f"{passed}T00:00:00", "MatterFile": "2030-0001", "MatterId": 1}


class Amendments(unittest.TestCase):
    def test_targets(self):
        t = cs.targets("An ordinance to amend Secs. 2-2 and 20-14, Chapter 6, and Appendix A, Section XV; "
                       "precincts 1-1 and 2-3 unaffected")
        self.assertEqual(t["sections"], {"2-2", "20-14"})
        self.assertEqual(t["chapters"], {"2", "6", "20"})
        self.assertEqual(t["appendices"], {"A"})
        self.assertEqual(t["romans"], {"XV"})

    def test_classify(self):
        self.assertEqual(cs.classify({"MatterTitle": "An ordinance to change the zoning classification of a lot"}), "map")
        self.assertEqual(cs.classify({"MatterTitle": "An ordinance to amend the Code of Ordinances, Sec. 2-2"}), "text")
        self.assertEqual(cs.classify({"MatterTitle": "An ordinance amending the Zoning Ordinance, Section XV"}), "text")
        self.assertEqual(cs.classify({"MatterTitle": "An ordinance to approve a lease"}), "other")

    def test_already_codified(self):
        self.assertTrue(cs.already_codified(ordinance("30-1-3", ""), "30-1-5"))
        self.assertFalse(cs.already_codified(ordinance("30-1-6", ""), "30-1-5"))
        self.assertFalse(cs.already_codified(ordinance("30-2-1", ""), "30-1-5"))
        self.assertFalse(cs.already_codified(ordinance(None, ""), "30-1-5"))

    def test_flags_for_ranks_section_before_chapter(self):
        ams = [ordinance("30-3-1", "An ordinance to amend Chapter 2 of the Code of Ordinances"),
               ordinance("30-3-2", "An ordinance to amend Sec. 2-2 of the Code of Ordinances"),
               ordinance("30-3-3", "An ordinance to amend Appendix A, Section II")]
        flags = cs.flags_for("2-2", "Chapter 2", ams)
        self.assertEqual(len(flags), 2)
        self.assertTrue(flags[0].startswith("AMENDMENT LEAD (this section): Ord. 30-3-2"))
        self.assertIn("(this chapter): Ord. 30-3-1", flags[1])
        self.assertIn("(this section)", cs.flags_for("App-A-II", "Appendix A", ams)[0])
        self.assertIn("(this appendix)", cs.flags_for("App-A-IX", "Appendix A", ams)[0])

    def test_later_amendments_failure_is_said(self):
        meta = {"through_date": "2030-01-07", "through": "30-1-5"}
        with mock.patch.object(cs, "api", side_effect=OSError("403")):
            rows, status = cs.later_amendments(meta)
        self.assertEqual(rows, [])
        self.assertTrue(status.startswith("LEGISTAR CHECK FAILED"))

    def test_later_amendments_counts_enacted_text_only(self):
        meta = {"through_date": "2030-01-07", "through": "30-1-5"}
        rows = [ordinance("30-1-4", "An ordinance to amend the Code of Ordinances, Sec. 2-2"),  # codified
                ordinance("30-2-1", "An ordinance to amend the Code of Ordinances, Sec. 2-2"),
                ordinance(None, "An ordinance to amend the Code of Ordinances, Sec. 2-1", status="Pending"),
                ordinance("30-2-2", "An ordinance to change the zoning classification of a lot")]
        with mock.patch.object(cs, "api", lambda path, params=None: rows):
            found, status = cs.later_amendments(meta)
        self.assertEqual([m["MatterEnactmentNumber"] for m in found], ["30-2-1"])
        self.assertIn("1 enacted text amendments since 2030-01-07", status)

    def test_attachment_url_uses_file_name(self):
        self.assertEqual(cs.attachment_url({"MatterAttachmentFileName": "abc.pdf", "MatterAttachmentHyperlink": "x"}),
                         cs.ATTACH + "abc.pdf")
        self.assertEqual(cs.attachment_url({"MatterAttachmentHyperlink": "x"}), "x")


if __name__ == "__main__":
    unittest.main()
