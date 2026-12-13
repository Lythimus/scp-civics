"""Offline tests for hg_legals.py: python3 -m unittest discover -s skills/scp-land-use-process/tests

No request reaches the Herald Guide: urlopen is patched. Notice text is invented.
"""
import argparse
import datetime as dt
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import hg_legals as hg  # noqa: E402

D = dt.date.fromisoformat


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Thursdays(unittest.TestCase):
    def test_starts_on_the_first_thursday(self):
        days = list(hg.thursdays(D("2030-02-25"), D("2030-03-21")))
        self.assertEqual(days, [D("2030-02-28"), D("2030-03-07"), D("2030-03-14"), D("2030-03-21")])

    def test_empty_when_no_thursday_in_range(self):
        self.assertEqual(list(hg.thursdays(D("2030-03-01"), D("2030-03-05"))), [])


class Fetch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.args = argparse.Namespace(dir=self.tmp.name, date_from="2030-08-01", date_to="2030-08-01")

    def run_fetch(self, answer):
        seen = []

        def urlopen(req, timeout=None):
            seen.append(req.full_url)
            return answer(req.full_url)

        out = io.StringIO()
        with mock.patch.object(hg.urllib.request, "urlopen", urlopen), mock.patch.object(hg.time, "sleep"), \
                redirect_stdout(out):
            hg.fetch(self.args)
        return seen, out.getvalue()

    def test_falls_back_to_previous_month_folder(self):
        def answer(url):
            if "/2030/08/" in url:
                raise OSError("404")
            return Response(b"%PDF-1.4 invented")

        seen, out = self.run_fetch(answer)
        self.assertEqual(len(seen), 2)
        self.assertIn("/2030/07/HGLegals_20300801.pdf", seen[1])
        saved = Path(self.tmp.name, "HGLegals_20300801.pdf")
        self.assertTrue(saved.read_bytes().startswith(b"%PDF"))
        self.assertIn("/2030/07/", out)

    def test_html_answer_is_not_saved(self):
        seen, out = self.run_fetch(lambda url: Response(b"<html>not found</html>"))
        self.assertEqual(len(seen), 2)
        self.assertFalse(os.listdir(self.tmp.name))
        self.assertIn("not found", out)

    def test_existing_file_is_skipped(self):
        Path(self.tmp.name, "HGLegals_20300801.pdf").write_bytes(b"%PDF already here")
        seen, _ = self.run_fetch(lambda url: Response(b"%PDF new"))
        self.assertEqual(seen, [])


class Grep(unittest.TestCase):
    def test_reports_issue_date_and_page(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "ocr"))
            Path(d, "ocr", "HGLegals_20300801.txt").write_text(
                "=== PAGE 1 [OCR; tesseract 200 dpi] ===\nMasthead\n"
                "=== PAGE 2 [OCR; tesseract 200 dpi] ===\nNOTICE OF PUBLIC HEARING\n"
                "Case 2030-99-R, request to rezone from R-1A to C-2\n"
                "=== PAGE 3 [OCR; tesseract 200 dpi] ===\nBid notice for a culvert\n")
            out = io.StringIO()
            with redirect_stdout(out):
                hg.grep(argparse.Namespace(dir=d, patterns=["rezone", "CULVERT"]))
        lines = out.getvalue().splitlines()
        self.assertEqual(lines[0], "20300801 p2: Case 2030-99-R, request to rezone from R-1A to C-2")
        self.assertEqual(lines[1], "20300801 p3: Bid notice for a culvert")
        self.assertEqual(len(lines), 2, "page markers themselves never match")


if __name__ == "__main__":
    unittest.main()
