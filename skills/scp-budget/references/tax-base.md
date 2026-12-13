# Tax base: what industry pays, what is exempt, and every body's millage

Read with `scp-budget` SKILL.md §8. All figures here were read from text layers on 2026-12-10. Check each on the page image before it goes in anything published, and cite the body, the document, its fiscal year and the page.

A figure that doesn't reconcile is a question for the body that published it. Don't call it an error.

## Sources

| Source | Where | What it has |
|---|---|---|
| Parish audit, statistical section (unaudited) | LLA, agency "St. Charles Parish Council". FY2025 is report 72250923 | D-5 assessed value, D-6 direct and overlapping rates, D-7 principal taxpayers, D-8 Council levy and collections, D-9 sales tax by component, each over ten years |
| School Board ACFR, statistical section (unaudited) | LLA, "St. Charles Parish School Board". FY ending 2025-06-30 is 72251821 | Table 6 assessed valuation, Table 7 parishwide millage by line, Table 8 principal taxpayers (the source D-7 cites), Table 9 school levy and collections, Table 16 value of exempt industrial property under 10-year contracts |
| Tax abatement notes (GASB 77) | Parish audit Note 23, Assessor audit Note 15 (FY2025 is 72250151), School Board audit Note 17 | Taxes forgone under ITEP, Council PILOTs and IDB bonds. See "Abatements by body" below |
| Sheriff (ex officio tax collector) audit | LLA, "St. Charles Parish Sheriff". FY2025 is 72251898 | Note 4: collections and distributions by taxing body, protested taxes, uncollected taxes by millage line, LTC reductions. The FY2025 copy is a scan with clean, upright page images but an unreadable text layer, so `stats` exits 2 on it. OCR it (`bayou:document-ocr`, `ocrmypdf --force-ocr`, or `tesseract --psm 6` on 200 dpi page renders) and check every figure against the page image. Its FY2025 Note 4 is read below |
| Louisiana Tax Commission annual report | LTC site, Documents page. On 2026-12-10 the 2024 report was `https://stax.latax.la.gov/UploadDocuments/1005` and 2023 was `.../781`. The numbers aren't predictable, so find newer ones on the Documents page | Statewide tables by parish (land, improvements, M&E, inventories, public service, totals, homestead, parishwide millage, ITEP count), and a per-parish block listing every local tax line with its rate and dollars |
| LTC Parish Tax Rolls and Appeal Reports | LTC site, in a browser | Assessment by owner and assessment appeals. The rolls name private owners: report companies or totals, never a private owner's name. The site's data service was not scripted. Send the user to the pages, or drive the user's own browser while it's in focus if they ask |
| Assessor's "Exemption-Millage Worksheet" | Louisiana House Ways and Means, house.louisiana.gov, one per parish per year. 2022 was seen | Millage lines and totals as the assessor reported them to the Legislature |

```bash
BU="${CLAUDE_PLUGIN_ROOT}/skills/scp-budget/scripts/budget.py"
python3 "$BU" stats --pdf <audit.pdf>                       # every statistical table and the abatement note, with PDF and printed pages
python3 "$BU" stats --url <LLA report link> --dir <folder> --table principal
python3 "$BU" ltc --pdf <ltc-annual-report.pdf>             # St. Charles rows of each table, then its local tax lines
python3 "$BU" ltc --pdf <ltc-annual-report.pdf> --line "school|levee"
```

`stats` finds tables by their headings (the parish's "Exhibit D-n" wording and the School Board's "Table n" wording) and prints a School Board table's second page when it runs onto one. It exits 2 on a scan or an unreadable text layer, and says when a report has no statistical section. `ltc` needs the PDF saved first, since the LTC site may need a browser.

## Year labels: check them before comparing

Each body labels the same tax roll by a different year. Verified on 2026-12-10:

- Parish D-5's "2025" row is the **2024 tax roll**. Its total taxable value, $3,250,354,381, equals the LTC 2024 total assessed value ($3,355,128,837) less D-5's 2025 homestead exemption ($104,774,456). The 2024 row matches LTC 2023 the same way: $2,345,479,534 less $102,566,068 is $2,242,913,466. D-5's own source line reads "2024 Tax Roll".
- The School Board's fiscal years end June 30, and its tables label the 2024 tax roll as FY2025.
- School Table 7's "2023" total of 113.06 mills equals the House worksheet titled 2022. The worksheet's total value of $1,700,971,420 equals D-5's "2021" row.

So name the tax roll year, and give each source's own label next to it.

## Figures that reconcile

All of this is arithmetic on figures read 2026-12-10. Label it as your arithmetic when you use it.

| Figure | Source | Matches |
|---|---|---|
| 106.17 mills | D-6 "Total Direct & Overlapping", 2025 | The sum of every LTC 2024 local tax line, 106.16 (rounding) |
| 46.96 mills | D-6 School column, 2025; School Table 9, 2025 | The six LTC 2024 school lines: 1.61 + 2.20 + 1.20 + 3.87 + 4.16 + 33.92 |
| 7.28 mills | D-6 "Special Districts", 2025 | LTC Lafourche Levee 3.75 plus Pontchartrain Levee 3.53. Each covers only part of the parish |
| 51.93 mills | D-6 "St. Charles Parish" 19.04 plus "Parish" 32.89 | The LTC 2024 parish, road, Levees & Flood Protection, wastewater and ARC lines, 51.92 (rounding) |
| 98.89 mills | School Table 7 "Parishwide" total, 2025 | 106.17 less the two partial-parish levee lines (7.28) |
| 14.1% | School Table 8, Entergy's share | $357,839,340 divided by the School Board's 2025 taxable value, $2,540,565,168 |
| $2,539,823,231 | Sheriff FY2025 Note 4, the assessed value the law enforcement tax was levied on | LTC 2024 Table 48 exactly |

## The $710.5M gap: one ITEP contract year

For the 2024 roll the parish audit's D-5 reports $3,250,354,381 of taxable value, and the LTC (Table 48), School Board (Table 6) and Sheriff (Note 4) report about $2.54B. Of the difference, $710,531,150 is exactly the "2023-33" contract year in School Table 16 (industrial property under 10-year ITEP contracts). Each of the following ties to the dollar. It's arithmetic on text layers read 2026-12-10:

| Identity | Sources |
|---|---|
| D-5 less LTC taxable: $3,250,354,381 − $2,539,823,231 = $710,531,150 | D-5 2025; LTC 2024 Table 48 |
| D-5's excess over School Table 6 in commercial ($391,299,030) plus public utilities ($319,232,120) = $710,531,150. LTC's public service total, $452,892,310, equals the School Board's utility column | D-5 2025; School Table 6 2025; LTC 2024 public service table |
| LTC's "maximum homestead exemption", $815,305,606 = D-5's homestead $104,774,456 + $710,531,150 | LTC 2024 Tables 43 and 48; D-5 2025 |
| LTC's homestead increase, $712,739,538 = the ordinary homestead growth ($2,208,388) + $710,531,150, while homestead applications fell by 20 (14,082 to 14,062) | LTC 2024 Table 43 |

So:

- **Parish audit D-5:** it carries the 2023-33 contract year inside its commercial and utility columns and its "Total Taxable Assessed Value". D-5's own note says it "Includes tax-exempt property". D-5 holds only that contract year, not the other nine in Table 16.
- **LTC 2024:** it adds the block to total assessments and then subtracts it through its homestead column. Its Table 49 ITEP row for St. Charles shows "-".
- **School Board and Sheriff:** both leave the block out, and the Sheriff collected on the $2.54B base (see "Levied against collected").

Not established:

- why only the newest contract year is on the roll;
- why the LTC put ITEP property in its homestead column. Ascension, also "-" in Table 49, shows $1,345,294,424 there, so the pattern may not be St. Charles's alone;
- which value the figure is. Table 16 labels $710,531,150 "original cost", while D-5 and LTC treat it as assessed value. At the 15% commercial rate those differ by a factor of about 6.7.

Ask the Assessor's office, which supplied both D-5's and Table 16's figures, and the LTC. Using D-5's 2025 total for ratios, such as a taxpayer's share or value per capita, includes the exempt block. Use the $2.54B base for anything about taxes collected.

## Figures that don't reconcile

| Figure | Source | Note |
|---|---|---|
| 16.0% for Entergy, 75.6% for the top ten | Parish D-7 | Same taxpayer values as School Table 8 (14.1%, 66.7%), but the percentages divide by about $2.24B, D-5's 2024 total. D-5's own 2025 total would give about 11.0% and 52.1%, but it includes the exempt 2023-33 block. The $2.54B base gives the School Board's 14.1% and 66.7% |
| 102.5 mills | LTC 2024 Table 47, "parishwide millage" | Matches neither 106.17 nor 98.89. Not explained |
| 26.36 mills | Finance schedule, Council lines, 2026 roll | A different scope and year. See SKILL.md §3 |
| 118.41 to 100.9 | 2027 budget message | Not explained |

## Who pays: principal taxpayers

Use School Table 8 for the ten largest taxpayers, current and nine years earlier, with industry type and rank. Parish D-7 copies its values. These are assessed values (15% of market for commercial and industrial property, 25% for public utilities, per Table 6's notes), not taxes paid. Taxes paid would need a dated rate for each taxing district a plant sits in, and a label saying it's your arithmetic.

For one company's assessments across years, use the LTC Parish Tax Rolls in a browser. Name only companies.

## What was collected: the Sheriff's Note 4

The Sheriff collects every body's property tax and pays it out net of the assessor's compensation and pension contributions, so Note 4 of the Sheriff's audit is the one schedule of actual collections across all bodies. Taxes are billed in October and due December 31, so a fiscal year ending June 30 collects mostly the previous calendar year's roll.

FY2025 (year ended 2025-06-30, LLA 72251898, PDF pp. 39–41, printed pp. 33–35). Read by OCR on 2026-12-10. Every schedule sums to its printed total, and the two figures the OCR misread were checked on the page image:

| Line | FY2025 |
|---|---|
| Ad valorem property taxes collected | $259,321,352 |
| Total collections, including state revenue sharing, occupational licenses and interest | $263,141,099 |
| Distributed to the School Board | $113,607,690 |
| Distributed to the Council | $66,744,965 |
| Distributed to the Sheriff | $50,000,092 |
| Distributed to the Hospital Service District | $10,284,454 |
| Distributed to the Pontchartrain and Lafourche levee districts | $4,763,801 and $4,016,604 |
| Assessor; Clerk of Court; pension funds; refunds and redemptions | $2,270,494; $19,865; $7,235,782; $1,000,133 |
| Unsettled at year end | $3,377,332, of which $2,259,782 was protested taxes |
| Uncollected current-year taxes | $1,954,151: $1,233,737 in LTC reductions, $(238,493) in refunds and $958,907 in refunds to process. Note 4 lists them by millage line |
| Law enforcement levy | 19.85 mills on $2,539,823,231 |

### Levied against collected

The LTC's dollar column is a computed levy, not a collection. For parishwide lines it is the rate times $2,539,823,231 (Law Enforcement: 16.25 mills gives $41,272,126). The two partial-parish levee lines work out to bases of about $1.12B (Lafourche) and $1.40B (Pontchartrain).

Arithmetic on figures read 2026-12-10, setting the LTC 2024 per-parish block (the 2024 roll) against the Sheriff's FY2025 Note 4. Label it as arithmetic if you use it.

- **In total:** the LTC lines sum to $260,304,794. The Sheriff collected $259,321,352 in ad valorem taxes, 99.6% of that. The same rates on D-5's $3,250,354,381 would come to about $345M. So collections fit the $2.54B base the LTC, School Board and Sheriff use. D-5's larger figure includes ITEP-exempt property (see "The $710.5M gap").
- **By body:** each body's lines were grouped by name, and that grouping is our own. Council got every line not named for another body, and the Hospital Service District got the five hospital lines.

| Body | LTC computed levy | Sheriff distribution | Ratio |
|---|---|---|---|
| School Board (6 lines) | $119,270,107 | $113,607,690 | 95.3% |
| Council (14 lines) | $68,290,560 | $66,744,965 | 97.7% |
| Sheriff (Law Enforcement, Law Enforcement 2) | $50,415,489 | $50,000,092 | 99.2% |
| Hospital Service District (5 lines) | $10,895,839 | $10,284,454 | 94.4% |
| Pontchartrain Levee | $4,933,635 | $4,763,801 | 96.6% |
| Lafourche Levee | $4,213,322 | $4,016,604 | 95.3% |
| Assessor | $2,285,843 | $2,270,494 | 99.3% |

The ratios aren't collection rates. A ratio is pushed down by:

- the pension fund contributions withheld from distributions ($7,235,782 in total, paid out as its own line);
- the $2,259,782 of protested taxes held at year end;
- the $1,954,151 still uncollected.

A ratio is pushed up by:

- prior-year taxes collected late;
- the bodies' shares of state revenue sharing ($1,012,786);
- occupational licenses ($1,742,978), which aren't allocated in Note 4.

Note 4 doesn't break the pension withholding down by body. Its uncollected list uses different line names from the LTC's (for example "Parish Courthouse Bonds" and "Public Sewerage Bonds"), so the lines don't map one to one. Why the School Board's and the hospital district's ratios are lower than the Sheriff's and the Assessor's is **not established**. Ask the Sheriff's tax office or each body's finance office.

## What is exempt

- **ITEP exempt value:** School Table 16 lists the original cost of industrial property under 10-year contracts by contract year. FY2025 shows a total of $5,700,457,028 for contract years 2014–24 through 2023–33, from the Assessor's office. LTC Table 49 showed "-" for St. Charles in 2024. Report both, and don't read the dash as zero.
- **Taxes forgone, by body (GASB 77 notes, FY2025):**

| Body | ITEP | Council PILOT | IDB |
|---|---|---|---|
| Assessor (Note 15, 2025 calendar year) | By company, 19 rows, total $64,172,595 | "None" | Listed |
| School Board (Note 17, FY ending 2025-06-30) | $33,366,543 | $56,698 | $2,232,657 |
| Parish (Note 23) | Parcel rows headed "Taxes Exempted/Parish Portion", for agreements the note says it has with twenty-five entities | PILOTs negotiated through the Council and the IDB, described company by company in prose | Included with the PILOTs |

The parish's "Parish Portion" amounts equal the Assessor's "Total 2025 Tax Abatement" row for row, so either the parish label or the Assessor's scope is not what it says. The Assessor reports no Council abatements while the School Board reports $56,698 forgone under them. The parish note's row counts don't match its stated counts, and some rows pair a small assessed value with a large exemption. Quote the notes and don't derive rates from them. Ask each body's finance office.

For a company's ITEP contracts, rule set and renewals, use `bayou:itep-lookup`. For PILOTs and IDB bonds, use `scp-civics:scp-incentives`.

## Millage by body

The LTC per-parish block is the one place every taxing body's lines appear together, with categories (Parish, Road, School, Levee, Miscellaneous), rates and computed dollars. `ltc --line` filters it. School Table 7 gives ten years of the same lines in the School Board's labels, which closes the gap left by the assessor's sheets stopping at 2020. Several lines appear twice, for example two Hospital District Bond lines. Some cover only part of the parish, so no sum is the rate on any one property. For one property, use its tax bill or the assessor.

## School Board and Sheriff ITEP votes

Under ITEP's 2018 rules the local taxing bodies, including the School Board and the Sheriff, took part in approving a contract. The rules have changed since, so read the rule set for the project's year (`bayou:itep-lookup` gives it per project). How the School Board and the Sheriff voted on particular St. Charles projects is **not established** in parish records as of 2026-12-10.

- With bayou: `bayou:itep-lookup noncompliance` lists each local body's recommendation in the 2018-rules tables, and its Local ITEP Committee and BCI material covers decisions and discussion.
- Without bayou: LED's FastLane public report and the Board of Commerce and Industry's agendas and transcripts on LED's site, the School Board's own meeting minutes (not checked here), and a records request through `scp-civics:scp-prr` to the Sheriff, which doesn't hold public board meetings.
