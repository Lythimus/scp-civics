"""Offline tests for incentives.py: python3 -m unittest discover -s skills/scp-incentives/tests

Legistar is patched at meeting_record's boundary. Companies, titles and audit text are invented.
"""
import argparse
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import incentives as inc  # noqa: E402

mr = inc.mr


def matter(mid, file, title, intro="2030-01-15"):
    return {"MatterId": mid, "MatterFile": file, "MatterIntroDate": f"{intro}T00:00:00",
            "MatterBodyName": "Parish Council ", "MatterStatusName": "Enacted",
            "MatterEnactmentNumber": f"30-1-{mid}", "MatterTitle": title}


def run(fn, **kw):
    out = io.StringIO()
    with redirect_stdout(out):
        fn(argparse.Namespace(**kw))
    return out.getvalue()


class TextHelpers(unittest.TestCase):
    def test_hits_ignore_case(self):
        self.assertEqual(inc.hits("Lease to Example Widgets LLC", ["widgets", "Acme"]), ["widgets"])

    def test_matching_lines_squash_and_limit(self):
        text = "\n".join(f"line {i}  about   Widgets" for i in range(10)) + "\nnothing here"
        lines = inc.matching_lines(text, ["widgets"], limit=3)
        self.assertEqual(lines, ["line 0 about Widgets", "line 1 about Widgets", "line 2 about Widgets"])

    def test_lease_note_stops_at_next_note(self):
        text = ("Note 6: CASH\nnot this\n"
                "Note 7: DIRECT FINANCING LEASES\n  Example Widgets LLC   $10,000,000\n\n\n"
                "  Sample Polymers Inc.  $2,500,000\n"
                "Note 8: SUBSEQUENT EVENTS\nnot this either\n")
        note = inc.lease_note(text)
        self.assertTrue(note.startswith("Note 7: DIRECT FINANCING LEASES"))
        self.assertIn("Sample Polymers Inc.  $2,500,000", note)
        self.assertNotIn("SUBSEQUENT", note)
        self.assertNotIn("\n\n", note)

    def test_lease_note_absent(self):
        self.assertEqual(inc.lease_note("Note 1: SUMMARY OF ACCOUNTING POLICIES"), "")


class Council(unittest.TestCase):
    def test_quotes_dedupes_and_filters_by_date(self):
        calls = []
        rows = {
            "O'Brien": [matter(1, "2030-0001", "A resolution about O'Brien Example Co."),
                        matter(2, "2029-0100", "An old item about O'Brien Example Co.", intro="2029-06-01")],
            "Example": [matter(1, "2030-0001", "A resolution about O'Brien Example Co."),
                        matter(3, "2030-0002", "An ordinance naming Example Holdings")],
        }

        def legistar(path, **params):
            calls.append(params["$filter"])
            return rows["O'Brien" if "Brien" in params["$filter"] else "Example"]

        with mock.patch.object(mr, "legistar", legistar):
            out = run(inc.cmd_council, term=["O'Brien", "Example"], since="2030-01-01")
        self.assertIn("substringof('O''Brien',MatterTitle)", calls[0])
        self.assertIn('"O\'Brien": 1 titles', out)
        self.assertNotIn("2029-0100", out, "--since drops older matters")
        self.assertEqual(out.count("2030-0001"), 1, "a matter found by two terms prints once")
        self.assertIn("2030-0002", out)
        self.assertIn("gateway.aspx?M=L&ID=3", out)
        self.assertIn("searches titles only", out)

    def test_limit_note_at_100(self):
        many = [matter(i, f"2030-{i:04d}", "Example title") for i in range(100)]
        with mock.patch.object(mr, "legistar", lambda path, **p: many):
            out = run(inc.cmd_council, term=["Example"], since=None)
        self.assertIn("returned its limit of 100", out)


class Idb(unittest.TestCase):
    def test_no_events_is_reported_not_raised(self):
        with mock.patch.object(mr, "legistar", lambda path, **p: []):
            out = run(inc.cmd_idb, term=None, dir=None)
        self.assertIn("no IDB meetings", out)

    def test_meeting_listing_hides_sign_in_sheets(self):
        event = {"EventId": 77, "EventDate": "2030-02-03T00:00:00",
                 "EventInSiteURL": "https://example.invalid/MeetingDetail.aspx?ID=77"}
        items = [
            {"EventItemTitle": "Call to order", "EventItemAgendaSequence": 1},
            {"EventItemTitle": "Resolution approving a lease with Exampel Widgets", "EventItemAgendaSequence": 3},
            {"EventItemTitle": "Report on Example Widgets payments", "EventItemAgendaSequence": 2},
        ]
        page = ('<a href="View.ashx?M=A&amp;ID=77&amp;GUID=x">Agenda</a>'
                '<a href="View.ashx?M=AO&amp;ID=77&amp;GUID=y">Sign-In Sheet</a>'
                '<a href="View.ashx?M=AO&amp;ID=77&amp;GUID=z">Presentation</a>')

        def legistar(path, **p):
            return [event] if path == "/events" else items

        with mock.patch.object(mr, "legistar", legistar), mock.patch.object(mr, "fetch", lambda url: page.encode()):
            out = run(inc.cmd_idb, term=["Example Widgets"], dir=None)
        self.assertIn("## 2030-02-03 (event 77)", out)
        self.assertNotIn("Call to order", out)
        self.assertIn("- [match] Report on Example Widgets payments", out)
        # Misspelled applicants are why every resolution prints, matched or not.
        self.assertIn("- Resolution approving a lease with Exampel Widgets", out)
        self.assertLess(out.index("Report on"), out.index("Resolution approving"), "agenda order")
        self.assertIn("File: Presentation:", out)
        self.assertNotIn("Sign-In", out)
        self.assertIn("Signed minutes: not posted", out)


if __name__ == "__main__":
    unittest.main()
