"""Offline tests for meeting_record.py: python3 -m unittest discover -s skills/scp-meeting-record/tests

Network calls are patched. Every name, caption, board page and transcript line here is invented;
no appointee's contact details belong in this file, even made-up ones that look real.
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
import meeting_record as mr  # noqa: E402


def run(fn, **kw):
    out = io.StringIO()
    with redirect_stdout(out):
        fn(argparse.Namespace(**kw))
    return out.getvalue()


class Basics(unittest.TestCase):
    def test_squash_and_clock(self):
        self.assertEqual(mr.squash("  a \n b\t c "), "a b c")
        self.assertEqual(mr.squash(None), "")
        self.assertEqual(mr.clock(3725.9), "01:02:05")

    def test_title_dates_both_formats(self):
        days = mr.title_dates("Parish Council Regular Meeting Sept. 3rd, 2030 (replay of 9/10/2030)")
        self.assertEqual([d.isoformat() for d in days], ["2030-09-03", "2030-09-10"])

    def test_title_dates_skip_impossible(self):
        self.assertEqual(mr.title_dates("Agenda for 13/45/2030 and Smarch 3, 2030"), [])

    def test_title_term(self):
        self.assertEqual(mr.title_term("Zoning Board of Adjustment"), "Zoning Board")
        self.assertEqual(mr.title_term("IDB"), "Industrial")
        self.assertEqual(mr.title_term("Something New"), "Something New")

    def test_surname(self):
        self.assertEqual(mr.surname("Pat Example Jr."), "Example")
        self.assertEqual(mr.surname("Pat Q. Sample (Dist. 9)"), "Sample")
        self.assertEqual(mr.surname("Lee Sample Jr. (Div. Z)"), "Sample")
        self.assertEqual(mr.surname("Pat O’Example’"), "O’Example")
        self.assertEqual(mr.surname(""), "")

    def test_check_output_refuses_the_plugin(self):
        with self.assertRaises(SystemExit):
            mr.check_output(str(mr.PLUGIN_ROOT / "skills" / "out"))
        with tempfile.TemporaryDirectory() as d:
            mr.check_output(d)


class Captions(unittest.TestCase):
    VTT = """WEBVTT

00:00:01.000 --> 00:00:03.000
good evening <c>everyone</c>

00:00:03.000 --> 00:00:05.000
good evening everyone
we&#39;ll call the meeting to order

01:00:02.500 --> 01:00:04.000
motion by Mr. Example
"""

    def test_vtt_time_without_hour(self):
        self.assertEqual(mr.vtt_time("01:02.5"), 62.5)
        self.assertEqual(mr.vtt_time("01:00:02.500"), 3602.5)

    def test_rolling_repeats_and_tags_dropped(self):
        pairs = mr.parse_vtt(self.VTT)
        self.assertEqual([l for _, l in pairs],
                         ["good evening everyone", "we'll call the meeting to order", "motion by Mr. Example"])
        self.assertEqual(pairs[1][0], 3.0)

    def test_round_trip(self):
        pairs = mr.parse_vtt(self.VTT)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "t.timed.txt"
            mr.write_transcript(pairs, path, "# invented")
            back = mr.read_transcript(path)
        self.assertEqual(back, [(int(s), l) for s, l in pairs])


class Coverage(unittest.TestCase):
    def test_normalize_and_number_key_meet(self):
        spoken = "case twenty thirty 2030 dash 7-r ok"
        self.assertIn("2030 7 r", mr.normalize(spoken))
        # cmd_coverage builds its key this way, so a spoken "dash" can't hide a case number.
        key = mr.number_key(mr.normalize("we now take up 2030 dash 7 r"))
        self.assertEqual(mr.item_heard("Case 2030-7-R rezoning", key, set()), "yes, number 2030-7-R")

    def test_item_heard_by_number(self):
        key = mr.number_key("we now take up 2030-7-R")
        self.assertEqual(mr.item_heard("Case 2030-7-R rezoning request", key, set()), "yes, number 2030-7-R")

    def test_item_heard_by_words(self):
        words = set(mr.normalize("a resolution approving the drainage servitude agreement").split())
        verdict = mr.item_heard("Resolution approving drainage servitude agreement", "", words)
        self.assertEqual(verdict, "100% of the title's first words heard")
        self.assertTrue(mr.item_heard("Case 2030-8-R approving", "", words).startswith("number 2030-8-R not heard"))
        self.assertEqual(mr.item_heard("", "", words), "no title to compare")

    def test_sequence_falls_back(self):
        self.assertEqual(mr.sequence({"EventItemAgendaSequence": 0, "EventItemMinutesSequence": 4}), 4)
        self.assertEqual(mr.sequence({}), 0)


class Transcript(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.transcript = self.dir / "t.timed.txt"
        self.transcript.write_text(
            "# invented\n"
            "[00:00:05] the chairman called on councilman Exampel\n"
            "[00:01:10] motion by Mr. Sample, second by Ms. Nobody\n"
            "[00:02:00] Councilman Example said the pump station will be finished next spring\n")
        roster = self.dir / "officials.md"
        roster.write_text("# invented\n\n## Parish Council\n\n| Name |\n|---|\n| Pat Example (Dist. 9) |\n"
                          "| Lee Sample Jr. (Div. Z) |\n")
        patcher = mock.patch.object(mr, "ROSTER", roster)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_roster_people(self):
        self.assertEqual(mr.roster_people(), [("Parish Council", "Pat Example (Dist. 9)"),
                                              ("Parish Council", "Lee Sample Jr. (Div. Z)")])

    def test_names(self):
        out = run(mr.cmd_names, transcript=str(self.transcript), known=None)
        rows = {r.split("|")[1].strip(): r for r in out.splitlines() if r.startswith("| ") and "Heard" not in r}
        self.assertIn("likely garbled", rows["Exampel"])
        self.assertIn("Pat Example (Dist. 9), Parish Council", rows["Exampel"])
        self.assertIn("matches", rows["Sample"])
        self.assertIn("unresolved", rows["Nobody"])
        self.assertNotIn("chairman", rows, "titles are not names")

    def test_names_supplied(self):
        out = run(mr.cmd_names, transcript=str(self.transcript), known=["Sam Nobody"])
        self.assertIn("Sam Nobody, supplied | matches", out)

    def test_quote_found_and_not(self):
        out = run(mr.cmd_quote, transcript=str(self.transcript), text="the pump station will be finished next spring")
        self.assertTrue(out.startswith("close match"))
        self.assertIn("at 00:02:00", out)
        out = run(mr.cmd_quote, transcript=str(self.transcript), text="taxes will go down by half")
        self.assertTrue(out.startswith("not found"))


class Documents(unittest.TestCase):
    PAGE = ('<a href="View.ashx?M=M&amp;ID=9&amp;GUID=a">Minutes</a>'
            '<a href="View.ashx?M=AO&amp;ID=9&amp;GUID=b"><span>Sign In</span> Sheet</a>'
            '<a href="View.ashx?M=E2&amp;ID=9">not a file link</a>')

    def test_parse_documents(self):
        docs = mr.parse_documents(self.PAGE)
        self.assertEqual(docs[0], ("Minutes", "https://stcharlesgov.legistar.com/View.ashx?M=M&ID=9&GUID=a"))
        self.assertEqual(docs[1][0], "Sign In Sheet")
        self.assertEqual(len(docs), 2)

    def test_sign_in_sheets_are_never_saved(self):
        event = {"EventBodyName": "Invented Board ", "EventDate": "2030-01-02T00:00:00",
                 "EventInSiteURL": "https://example.invalid/m"}
        saved = []
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(mr, "legistar", lambda path, **p: event), \
                mock.patch.object(mr, "fetch", lambda url: self.PAGE.encode()), \
                mock.patch.object(mr, "save_document", lambda n, u, f: saved.append(n) or (Path(f) / n, 1)):
            out = run(mr.cmd_documents, event=9, dir=d)
        self.assertEqual(saved, ["Minutes"])
        self.assertIn("- Sign In Sheet: https://", out)


class Roster(unittest.TestCase):
    # Shaped like a Granicus board page. The contact lines use reserved example values.
    BOARD = """<html><head><script>var x = "a@b";</script><style>.x{}</style></head><body>
<div>Pat</div><div>Example</div><div>1st Term</div><div>01/01/2030 - 12/31/2033</div>
<div>Appointing Authority</div><div>Parish Council</div>
<div>Position</div><div>District 9</div>
<div>pat@example.invalid</div><div>(985) 555-0100</div><div>100 Example Street</div><div>P.O. Box 0</div>
<div>Lee</div><div>Sample</div><div>Current Term</div><div>02/01/2030 - 01/31/2034</div>
<div>Category</div><div>At Large</div>
<div>lee.sample@example.invalid</div><div>985.555.0199</div><div>9 Example Road</div>
</body></html>"""

    def test_contact_details_never_reach_the_rows(self):
        with mock.patch.object(mr, "fetch", lambda url: self.BOARD.encode()):
            rows = mr.board_members(1)
        self.assertEqual([r["name"] for r in rows], ["Pat Example", "Lee Sample"])
        self.assertEqual(rows[0]["term"], "01/01/2030 - 12/31/2033")
        self.assertEqual(rows[0]["seat"], "District 9")
        self.assertEqual(rows[0]["appointed"], "Parish Council")
        self.assertEqual(rows[1]["seat"], "At Large")
        flat = " ".join(v for r in rows for v in r.values())
        for leak in ("@", "555", "Street", "Road", "Box"):
            self.assertNotIn(leak, flat)

    def test_contact_pattern(self):
        for text in ("x@example.invalid", "(985) 555-0100", "985.555.0100", "1 Main Street", "PO Box 9", "Hwy Road"):
            self.assertTrue(mr.CONTACT.search(text), text)
        for text in ("Pat Example", "District 9", "01/01/2030 - 12/31/2033", "Parish President"):
            self.assertFalse(mr.CONTACT.search(text), text)


if __name__ == "__main__":
    unittest.main()
