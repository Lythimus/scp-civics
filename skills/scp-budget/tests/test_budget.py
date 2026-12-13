"""Offline tests for budget.py: python3 skills/scp-budget/tests/test_budget.py"""
import importlib.util
import pathlib
import re
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "budget.py"
spec = importlib.util.spec_from_file_location("budget", SCRIPT)
budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(budget)


def matter(title, intro="2026-07-27"):
    return {"MatterTitle": title, "MatterIntroDate": intro + "T00:00:00"}


SCHEDULE = """                                                                                         2026/
AREA/TAXING DISTRICT/Tax Roll          2023    2024    2025    2026 2025
PARISHWIDE:
General Fund                           3.11    2.92    2.85    2.85    -
Council on Aging                       0.89    0.83    0.83    0.83    -
Council on Aging                               0.69    0.65    0.65    -
Wastewater Facility                    2.16    2.03    2.01    1.99   (0.02)
\f
Mills on the next page                 9.99    9.99    9.99    9.99
"""


class Role(unittest.TestCase):
    def test_adoption_names_the_fiscal_year(self):
        title = "An ordinance to approve and adopt the appropriation of Funds for the Budget for Fiscal Year 2027."
        self.assertEqual(budget.role(matter(title), 2027), "adoption")
        self.assertIsNone(budget.role(matter(title), 2026))

    def test_amendment_belongs_to_the_year_amended_not_the_year_filed(self):
        title = "An ordinance to amend the 2023 Consolidated Operating and Capital Budget to adjust"
        self.assertEqual(budget.role(matter(title, "2024-05-06"), 2023), "amendment")
        self.assertIsNone(budget.role(matter(title, "2024-05-06"), 2024))

    def test_levy_on_one_roll_funds_the_next_budget_year(self):
        title = "An ordinance adopting, setting forth, levying and imposing taxes on all property"
        self.assertEqual(budget.role(matter(title, "2026-07-27"), 2027), "millage levy")
        self.assertIsNone(budget.role(matter(title, "2026-07-27"), 2026))

    def test_excess_levy_is_not_the_annual_levy(self):
        title = "An ordinance setting forth, levying and imposing taxes on all property in excess of the rates"
        self.assertIsNone(budget.role(matter(title, "2026-07-27"), 2027))

    def test_capital_program_covers_each_year_in_its_span(self):
        title = "An ordinance adopting the Road and Bridges Capital Program Budget for fiscal year 2026 through 2028"
        for year in (2026, 2027, 2028):
            self.assertEqual(budget.role(matter(title, "2025-11-17"), year), "capital program")
        self.assertIsNone(budget.role(matter(title, "2025-11-17"), 2029))


class CycleHint(unittest.TestCase):
    def run_cycle(self, folder):
        import argparse, io
        from contextlib import redirect_stdout
        from unittest import mock
        title = "An ordinance to approve and adopt the appropriation of Funds for the Budget for Fiscal Year 2030."
        rows = [dict(matter(title, "2029-10-01"), MatterId=1, MatterFile="2029-0001", MatterStatusName="Enacted")]
        out = io.StringIO()
        with mock.patch.object(budget, "budget_matters", lambda: rows), \
                mock.patch.object(budget.mr, "legistar", lambda path, **p: []), redirect_stdout(out):
            budget.cmd_cycle(argparse.Namespace(year=2030, dir=folder, match=None))
        return out.getvalue()

    def test_without_dir_points_to_dir(self):
        self.assertIn("rerun with --dir", self.run_cycle(None))

    def test_with_dir_no_hint(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self.assertNotIn("rerun with --dir", self.run_cycle(d))


class Attachment(unittest.TestCase):
    def test_file_name_avoids_the_dead_hyperlink(self):
        att = {"MatterAttachmentFileName": "a.pdf",
               "MatterAttachmentHyperlink": "https://stcharlesgov.legistar1.com/snohomish/attachments/a.pdf"}
        self.assertEqual(budget.attachment_url(att), "https://stcharlesgov.legistar1.com/stcharlesgov/attachments/a.pdf")


class Schedule(unittest.TestCase):
    def setUp(self):
        self.years, self.rows = budget.parse_schedule(SCHEDULE)

    def test_change_column_header_is_not_a_year(self):
        self.assertEqual(self.years, [2023, 2024, 2025, 2026])

    def test_full_row(self):
        self.assertEqual(self.rows["General Fund"], {2023: "3.11", 2024: "2.92", 2025: "2.85", 2026: "2.85"})

    def test_late_start_row_keeps_cells_in_their_years(self):
        self.assertEqual(self.rows["Council on Aging (2)"], {2024: "0.69", 2025: "0.65", 2026: "0.65"})

    def test_change_cell_is_dropped(self):
        self.assertEqual(self.rows["Wastewater Facility"][2026], "1.99")
        self.assertNotIn("(0.02)", self.rows["Wastewater Facility"].values())

    def test_stops_at_page_break(self):
        self.assertNotIn("Mills on the next page", self.rows)

    def test_no_table(self):
        self.assertEqual(budget.parse_schedule("no table here"), ([], {}))


class Search(unittest.TestCase):
    def test_page_numbers_follow_form_feeds(self):
        text = "first page\n\fsecond\nTurtle Pond Pump Station 4,342\n\fthird\n"
        found = list(budget.search_pages(text, re.compile("turtle pond", re.I)))
        self.assertEqual(found, [(2, ["Turtle Pond Pump Station 4,342"])])

    def test_context_does_not_repeat_a_block(self):
        text = "a\nhit one\nhit two\nb\n"
        found = list(budget.search_pages(text, re.compile("hit"), 1))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0][1], ["a", "hit one", "hit two"])


class ContractTitles(unittest.TestCase):
    def test_construction_contract(self):
        t = ("A resolution approving and authorizing the execution of a Contract with Otwell Services, LLC for the "
             "King & Hahn Street Drainage Improvements (Project No. P220202) in the amount of $1,234,567.89.")
        r = budget.parse_title(t)
        self.assertEqual(r["kind"], "construction contract")
        self.assertEqual(r["project"], "P220202")
        self.assertEqual(r["vendor"], "Otwell Services, LLC")
        self.assertEqual(r["amount"], 1234567.89)
        self.assertFalse(r["ceiling"])

    def test_change_order_decrease_is_negative(self):
        t = ("An ordinance approving Change Order No. 2 to decrease the contract amount by $12,500.00 for "
             "Project No. P210704.")
        r = budget.parse_title(t)
        self.assertEqual(r["kind"], "change order")
        self.assertEqual(r["amount"], -12500.0)
        self.assertFalse(r["time_only"])

    def test_time_only_change_order(self):
        r = budget.parse_title("Change Order No. 1 to extend the contract time by 30 days, Project No. P210704.")
        self.assertTrue(r["time_only"])
        self.assertIsNone(r["amount"])

    def test_ceiling_and_amendment(self):
        r = budget.parse_title("Amendment No. 3 to the Professional Services Agreement with Acme Engineering, Inc. "
                               "to increase the fee not to exceed $90,000.")
        self.assertEqual(r["kind"], "professional services")
        self.assertTrue(r["amendment"])
        self.assertTrue(r["ceiling"])
        self.assertEqual(r["vendor"], "Acme Engineering, Inc.")

    def test_not_a_contract(self):
        self.assertIsNone(budget.matter_kind("Adopting the Consolidated Operating and Capital Budget, Contract with X"))
        self.assertIsNone(budget.matter_kind("A proclamation honoring the team"))

    def test_bid_law_certificate(self):
        self.assertEqual(budget.matter_kind("Resolution certifying that the Parish complied with the bidding "
                                            "procedures of R.S. 38:2211"), "bid-law certificate")

    def test_project_numbers_compare_without_spaces_or_hyphens(self):
        self.assertEqual(budget.norm_project("p 2107-04"), "P210704")
        self.assertNotEqual(budget.norm_project("P210704-A"), budget.norm_project("P210704"))
        self.assertIsNone(budget.norm_project(None))


class BidRoute(unittest.TestCase):
    def test_stated_and_inferred(self):
        self.assertEqual(budget.bid_route("Bid Opening _ Dog Park_ Project No. RECBP219 (Council Collecting Bids)"),
                         "Council")
        self.assertEqual(budget.bid_route("Bid Opening _ Bid #1034 (Procurement Collecting and Stamping Bids)"),
                         "Procurement")
        self.assertEqual(budget.bid_route("Bid Opening _ New Sarpy Playground Renovations Project No. RECNSR25"),
                         "Council (inferred)")
        self.assertEqual(budget.bid_route("Bid Opening _ Bid # 033"), "Procurement (inferred)")
        self.assertEqual(budget.bid_route("Bid Opening _ Rebid # 2026-BID-034"), "Procurement (inferred)")
        self.assertEqual(budget.bid_route("Bid Opening _ Courthouse Electrical Gear Replacement (GB-CH-EU26)"),
                         "not stated")


class ContractFiles(unittest.TestCase):
    def test_signed_final_beats_contract(self):
        self.assertEqual(budget.file_kind("Final Reso 6943 with contract.pdf"), "signed final")

    def test_kinds(self):
        cases = {"Bid Tab - P220202.pdf": "bid tab",
                 "2026.10.23 - Notice of Intent to Award.pdf": "notice of intent",
                 "Recordation Documents.pdf": "recordation",
                 "Rate Schedule 2026.pdf": "rate sheet",
                 "Contract 0500.pdf": "contract",
                 "GMP Amendment.pdf": "amendment",
                 "2021-0225 Kinler Master Engineering -Professional Services.pdf": "contract",
                 "2024-0441 Correspondence 01.29.2025": "correspondence"}
        for name, kind in cases.items():
            self.assertEqual(budget.file_kind(name), kind, name)
        self.assertIsNone(budget.file_kind("Site photo.jpg"))

    def test_intent_date(self):
        self.assertEqual(str(budget.intent_date("2026.10.23 - Notice of Intent to Award.pdf")), "2026-10-23")
        self.assertIsNone(budget.intent_date("2026.10.23 - Bid Tab.pdf"))


STAT_DOC = "\f".join([
    "Table of Contents\nPrincipal Property Taxpayers ............ 164\nSales Tax Collections ........ 166\n",
    "Exhibit B-26\nCombining Statement of Changes in Fiduciary Net Position\nSales Tax Collections 67,557\n146\n",
    "Exhibit D-6\nParish of St. Charles\nProperty Tax Rates\nDirect and Overlapping Governments\n"
    "Last Ten Years\n(Unaudited)\n2025 19.04 0.00 19.04\n163\n",
    "Exhibit D-7\nPrincipal Property Taxpayers\nCurrent Year and Nine Years Ago\n(Unaudited)\n164\n",
    "Exhibit D-9\nSales Tax Collections\nLast Ten Years\n(Unaudited)\n2025 $ 25,412,035\n166\n",
    "Notes\nNote 23 - TAX ABATEMENTS\nThe Parish is affected by ITEP.\n",
])


class StatTables(unittest.TestCase):
    def test_tables_found_and_contents_and_fund_pages_skipped(self):
        self.assertEqual(budget.find_stat_pages(STAT_DOC, "rates"), [3])
        self.assertEqual(budget.find_stat_pages(STAT_DOC, "principal"), [4])
        self.assertEqual(budget.find_stat_pages(STAT_DOC, "sales"), [5])
        self.assertEqual(budget.find_stat_pages(STAT_DOC, "abatements"), [6])

    def test_school_board_headings_and_continuation(self):
        doc = "\f".join(["Contents\nPrincipal Property Taxpayers   Table 8   102\n",
                         "ST. CHARLES PARISH SCHOOL BOARD\nParishwide Property Tax Millage*\nFiscal Years 2016-2025\n(unaudited)\n"
                         "TAX YEAR 2016 2017\n100\n",
                         "Table 7\n2020 2021\n98.89\n101\n",
                         "Table 8\nST. CHARLES PARISH SCHOOL BOARD\nPrincipal Property Taxpayers\nJune 30, 2025\n"
                         "with comparison to June 30, 2016\n(Unaudited)\n102\n"])
        self.assertEqual(budget.find_stat_pages(doc, "rates"), [2])
        self.assertEqual(budget.find_stat_pages(doc, "principal"), [4])
        pages = doc.split("\f")
        self.assertEqual(budget.continuation(pages, 2), [3])
        self.assertEqual(budget.continuation(pages, 4), [])

    def test_debt_note_is_not_a_sales_table(self):
        note = ("NOTES TO THE BASIC FINANCIAL STATEMENTS\nJune 30, 2025\n10. CHANGES IN LONG-TERM LIABILITIES\n"
                "funded by a pledge of one cent on sales tax collections. In addition\n2031-2035 27,080,000\n45\n")
        self.assertEqual(budget.find_stat_pages(note, "sales"), [])

    def test_printed_page(self):
        self.assertEqual(budget.printed_page(STAT_DOC.split("\f")[2]), "163")

    def test_garbled_text_layer(self):
        upside_down = "punj lejeueo sem/me waua suonnqpwoo uo!sued s,JeAoldwe " * 50
        self.assertTrue(budget.garbled(upside_down))
        self.assertFalse(budget.garbled("The Parish is affected by the program in the year of the levy. " * 40))


LTC = """PARISH OF ST. CHARLES



TOTAL ASSESSED VALUE……………………………………………………..
                                   $3,355,128,837.00

TOTAL ASSESSED VALUE (Exclusive of Homestead Exemption)……………………….
                                   $2,539,823,231.00

                              LOCAL TAXES

PARISH TAXES:
 Assessor                            ………………………………………..
                                            @    0.90 mills………………..       2,285,842.90
 Law Enforcement                     ………………………………………..
                                            @   16.25 mills………………..      41,272,126.05
LEVEE TAXES:
 Lafourche Levee                     ………………………………………..
                                            @    3.75 mills………………..       4,213,322.09
 LOUISIANA TAX COMMISSION ANNUAL REPORT 2024
TOTAL PARISH & LOCAL TAXES……………………………………………….
                                   $260,304,794.21

PARISH OF ST. HELENA

 Assessor                            ………………………………………..
                                            @    1.00 mills………………..       9.99
"""


class LtcLocalTaxes(unittest.TestCase):
    def test_block_rows_and_totals(self):
        totals, rows = budget.ltc_local_taxes(LTC, "ST. CHARLES")
        self.assertEqual(totals["total assessed value"], "3,355,128,837")
        self.assertEqual(totals["assessed value exclusive of homestead exemption"], "2,539,823,231")
        self.assertEqual(totals["total parish and local taxes"], "260,304,794.21")
        self.assertEqual(rows, [("Parish Taxes", "Assessor", "0.90", "mills", "2,285,842.90"),
                                ("Parish Taxes", "Law Enforcement", "16.25", "mills", "41,272,126.05"),
                                ("Levee Taxes", "Lafourche Levee", "3.75", "mills", "4,213,322.09")])

    def test_missing_parish(self):
        self.assertEqual(budget.ltc_local_taxes(LTC, "ORLEANS"), ({}, []))


if __name__ == "__main__":
    unittest.main()
