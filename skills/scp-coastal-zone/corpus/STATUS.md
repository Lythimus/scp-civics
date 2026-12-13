# Status of the converted Local Coastal Program

As of 2026-11-20.

## Source

- **Document:** *St. Charles Parish Local Coastal Program Document* (St. Charles Parish with the South Central Planning and Development Commission, 2016). The state publishes it at data.dnr.la.gov/lcp/StCharlesCZM.pdf.
- **Size:** 285 PDF pages. The PDF itself is not published here.
- **Conversion:** MinerU 3.4.5 (pipeline backend, text-layer mode), run in 25-page chunks and merged.
- **Page headings:** `## Page N` is the PDF page. "(printed X)" follows when the page carries a printed number. PDF page 276 (printed B-28) holds only its header and page number.

## What was checked

- **Numbers and words in tables** were compared against the PDF text layer with the drainage skill's `check2.py`:
  - 377 numbers and 958 words were checked.
  - Every value that check2 reports as missing is on PDF page 91. That table is an image with no text layer, so check2 cannot confirm any of it. It was transcribed by hand from the page image (see below).
- **Prose** was not compared word for word. MinerU took prose from the PDF text layer, so its errors are mostly in reading order and hyphenation, not in wording.

## What was corrected

- **Table 1-2** (PDF p. 37): MinerU read this table from the image and ran wrapped words together ("SalinityRange", "Soiis"). Rebuilt from the text layer.
- **Tables 1-6 to 1-11** (PDF pp. 54-57), the plant lists:
  - MinerU joined each scientific name to its common name.
  - It also merged Table 1-7 into Table 1-6, which left Table 1-7 empty.
  - All six were rebuilt from the text layer's word positions, as *Scientific name* (Common name).
  - Spellings are kept as printed, including source errors such as "Froxinus", "Percea" and "Salidago".
- **Table 3-2** (PDF p. 91): MinerU's version shifted the income values by one row. Transcribed again from the page image. "Labor Forced" is as printed.
- **Table 2-1** (PDF p. 76): the 2009 shrimp trawl licence count was misread as 183. The PDF says 83.
- **Single headers** on PDF pp. 38, 73 and 76: run-together words separated ("% Land Area", "Federal Status", "Commercial Fishermen").

## Figure descriptions

- **The cover (PDF p. 1):** its 10 image fragments are marked as cover art and not described.
- **First pass:** Claude Haiku described the other 106 figures from the images. Each agent got the figure's caption and surrounding text, and was told to describe only what it could see.
- **Second pass:** Claude Sonnet checked every first-pass description against its image, in two rounds.
  - Chapter 6 (PDF pp. 127-201), the EMU maps a site is placed from: 51 checked, 43 corrected.
  - Everything else: 52 checked, 36 corrected. These were the other maps, charts, photographs and signature blocks. Chart fixes were mostly bar lengths read against gridlines; photograph fixes removed things not visible.
  - The fixes were almost all about where things lie, which colour matches which legend entry, or claims about things not visible. A few were misread labels, such as "BMU" for "EMU".
  - Legend entries and printed labels from the first pass were usually right.
- **Checked by hand:** 6 descriptions were compared with their images: p. 43, 49, 77, 127, 168 and 178. The first-pass versions of three of them (pp. 43, 49 and 168) had placement errors, which were corrected.
- **Every description is labelled:**
  - "machine-generated, checked against the image": the 6 checked by hand;
  - "machine-generated, checked by a second model against the image": the other 100.
- **"Not readable or uncertain" lines** under a description give what the model could not read. Many maps have soil or land-use colours too close together to match to the legend.
- **Signature blocks** (Appendix B) say "Handwritten signature; not transcribed", plus the printed text around them.
- **A source labelling error:** Figure 6-1 (PDF p. 127) is titled "West Bank Community" on the map, but it shows all fourteen units.

## Open

- The 100 second-pass descriptions were checked by a model, not a person. Three of them (pp. 27, 48 and 96) were compared with their images afterwards. Placements were right; one partly covered number on p. 48 had been read with false confidence and is now marked uncertain. Before relying on a placement, look at the image.
- Prose outside the tables was not proofread against the PDF.
- Appendix B is the 2015 ordinance as adopted. It is not current law; read Chapter 26 from the code.

## Redaction

Chapter 8 (PDF pp. 231-233) names four people who commented on the 2015 draft. Here their names are replaced with "Commenter 1" to "Commenter 4". The source document prints them, and the stated affiliations (LSU AgCenter, Dow Chemical Company) are kept. Nothing else in the text was redacted.

# Status of the converted SHIELD plan

As of 2026-12-13. The file is `scp-shield-plan-2025.md`, with images `images/scp-shield-plan-2025-*.jpg`.

## Source

- **Document:** *St. Charles Parish SHIELD Plan: Stabilizing Habitats through Infrastructure, Ecology, and Land Defense* (2025), prepared for the parish with Royal Engineers & Consultants, LLC.
- **Copy converted:** the final print PDF attached to Legistar 2026-0067 (matter id 12205), downloaded 2026-12-13. 84 PDF pages, 646 by 826 points, produced by PDFium, with a text layer on every page of text. The PDF itself is not published here. Legistar's API gives attachment links under `/snohomish/`, which return 404; the same path under `/stcharlesgov/` works.
- **Adoption path** (from Legistar 2026-0067 and the plan):
  - 2024-06-21: consultant agreement with Royal Engineers & Consultants, LLC (Ord. 24-6-13).
  - 2025-02-04: public meeting on the preliminary priority projects (plan p. 45).
  - 2025-07-10: the draft presented at the Planning and Zoning Commission, acting as interim Coastal Zone Advisory Committee; the plan calls it the "Planning Commission meeting" (p. 46). Public comment from 2025-07-11 to 2025-07-25 (p. 46).
  - 2025-08-18: final plan, adding the marsh fires concept.
  - 2025-11-21: CZAC Res. 2025-1-RES adopts it as the committee's strategic plan for coastal restoration.
  - 2026-03-02: Council Res. 6892, 9-0, "in support of" the CZAC resolution.
- **Not established:** whether the plan pages of the signed copy on the same matter ("Final Reso 6892 with plan", 78 pages, a scan with no text layer) are identical to the 84-page print file. The two other attachments on the matter, a CZAC proposal and correspondence dated 3.5.2026, were not read.

## Page map

`## Page N` is the PDF page. "(printed X)" follows when the page carries a printed number in its footer. Blank and divider pages sit between chapters, so the offset changes: PDF 3-7 are printed i-v; PDF 8 is printed 1, 27 is 19, 45 is 35, 61 is 50 and 81 is 69. The section table is in the SHIELD section of `../SKILL.md`.

## How it was made

- Built from the PDF text layer with pdfplumber word positions (font, size and place of each word), not OCR. Fonts set the structure: chapter and section headings by size, captions by the oblique face, table text by size, inline bold kept as bold.
- Two-column pages (contents, acronyms, council, fact sheets) were split into regions by position before reading order was set.
- Bullets are vector dots in the PDF, not text; a line beside a dot starts a list item.
- Running footers ("St. Charles Parish SHIELD Plan" and the page number) are dropped; the number goes into the page heading. The running title on the second page of each fact sheet (PDF pp. 69-81, odd) repeats the heading on the facing page and is dropped.
- Superscripts ("19th", "4th") are joined to their word.
- One paragraph break was added by hand where two reference entries ran together (PDF p. 65).

## Checks

- **Line coverage:** every line of `pdftotext -raw` and every segment of `pdftotext -layout` (split at runs of three or more spaces), reduced to letters and digits, was looked for in its own page's section. Footers excluded. 20 segments were not found, and all are explained: 14 are the dropped fact-sheet running titles; 6 are artefacts of the extraction (a footer variant on p. 5, superscripts dropped by `-raw` on pp. 11 and 45, and columns merged into one line by pdftotext on pp. 7, 51 and 78), where the other extraction of the same text matches. No other text was missing.
- **Tables:** all rebuilt from word positions and compared with page renders: Tables 1-6 (PDF pp. 28, 30, 48, 51, 52, 54) and the seven fact-sheet cost tables (pp. 69-81, odd). Table 1 keeps its West Bank and East Bank section rows. In Table 6 each row is one EMU; its projects and its objectives are separate lists in the cell, because the table does not pair any one objective with any one project. Bold total rows in the cost tables are not bold here.
- **Prose** was not proofread word for word, but line coverage confirms every line is present on the right page.

## Figures

- **Shipped (28 JPEGs, at most 1000 px wide):** Figures 1-15 and 17-20, two uncaptioned photographs (PDF p. 19, open-water marsh; p. 58, a marsh fire) and the seven fact-sheet maps (pp. 68-80, even), each cropped from a 200 dpi render with its legend and scale bar. Captions stay in the text as printed.
- **Descriptions:** written by Claude from the images, and each was checked against its image by the same model before the label was written. Each is labelled "visual reading by Claude, checked against the image"; none was reviewed by a person. "Not readable or uncertain" lines give what could not be read. Place labels were transcribed; where something lies is a visual reading.
- **Not shipped:**
  - **Figure 16** (p. 45), two photographs of residents at the 2025-02-04 public meeting. Its caption is kept and a note marks the gap.
  - Other photographs of people: the uncaptioned meeting photograph on p. 46, the audience behind the chapter 5 divider (p. 43), and a kayaker on p. 59.
  - The president's portrait and signature (p. 3) and the council headshots (p. 4); their names and districts are text.
  - Cover and back cover, seal watermarks, chapter dividers, report-cover thumbnails (pp. 31, 33) and agency logos (pp. 36-40). A note marks each.
- **Private names:** every fact-sheet map, inset and legend was read for names of private landowners. None carries one; the insets name public places only.

## Source quirks, as printed

Kept in the text as printed. Quote them with a note.

- **Contents and lists:** the contents gives "Methodology" as page 3 (it is printed 34). The list of figures gives Figure 3 as from the "2020 Comprehensive Plan Update"; the caption says "St. Charles Parish 2020 Comprehensive Plan Update" (the Update is from 2022). The list of figures has "western coastline" (Fig. 12) and "St. Charles 2023" (Fig. 13) where the captions have "western shoreline" and "St. Charles Parish 2023". The list of tables names the "2015 St. Charles Parish Local Coastal Program" for Table 6; the caption drops "Parish".
- **Spelling and naming:** "ADDITONAL FUNDING SOURCES" (p. 41); "CWPRRA, 2023" (p. 36); "Coastal Restoration and Protection Authority" (p. 31); "suit of projects" (p. 45); "Best Managements Practices" (p. 58); "side slop" and "floatation" (p. 75); "Labranche Wetland EMU-7" and "Labranche Wetlands EMU-7"; "Salvador Management Unit EMU-12" (fact sheets), "Salvador EMU-12" (Table 6), the LCP's "Salvador Management Area". The plan uses both "Gulf of America" and "Gulf of Mexico" (in GOMESA).
- **Numbers that disagree:**
  - The LaBranche shoreline project is "PO-0094" in the text on p. 29 and PO-0194 in Table 1 and on p. 52.
  - Labranche Marsh Creation (PO-0017): about 486 acres in the text, 487 in Table 2. Figure 11 labels a "Bayou Labranche Wetland Creation" without a number.
  - Lake Salvador Shoreline Protection: about 7 miles in Table 4, 5.5 miles in the fact sheet (p. 69).
  - Tank Pond fact sheet (p. 75): "The 3H:1V side slope on the shoreside", then a shoreside slope of 1.5H:1V.
  - LDAF is cited as 2021 in the text and listed as 2022 in the references.
- **Cross-references:** p. 54 points to "funding sources described in Chapter 3" (they are in Chapter 4) and to "Tables 3 and 4" for funding (Tables 4 and 5 carry it). "Chapter 6" on p. 33, for EMU objectives, means the LCP's chapter 6. The LaBranche fact sheet (p. 81) refers to "orange polygons in the above figure"; the map is on p. 80.
- **Table 6 against the LCP** (checked against `st-charles-local-coastal-program.md`): EMU-13 (LCP PDF p. 195) has only Objectives 1-2 and EMU-14 (p. 203) only 1-5, but Table 6 gives both an "Objective 9" on coordination with LDWF for the Salvador Wildlife Management Area, which is EMU-12's Objective 9. For EMU-12 (p. 191), Objectives 1 and 9 are paraphrased; Objective 3 is verbatim. EMU-13 Objective 2, EMU-14 Objective 4 and EMU-7 Objective 5 (p. 162) are verbatim.
- **Names that vary:** "Modification of Davis Pond Feasibility Study Diversion Program Project" (p. 33) and "Modification of Davis Pond Diversion Feasibility Study" (Table 3); "LAC DES ALLEMANDS FRESHWATER RIVER REINTRODUCTION" (heading) and "Lac Des Allemands Freshwater Reintroduction" (Table 3); "Upper Barataria Diversion Program" (p. 56) and "Upper Basin Diversion Program-Barataria" (Fig. 13). The marsh fires concept is a section headed "MARSH FIRES" (p. 58); it is not in Table 3 or the contents.
- **Agencies:** a footnote (p. 55) says LDENR "will be renamed" the Department of Conservation and Energy effective October 2025.
- **A reference URL** (the Mississippi River Delta Restoration Program entry, p. 64) carries `utm_source=chatgpt.com`, as printed.
- **Figures:** Figure 11 labels "Labranche Shoreline Protection (PO-0003-B)" twice. Figure 14 prints the Direct Component as "~372 M", with no dollar sign. The Bayou Couba map (p. 72) has a 0-10 mile scale bar on a map of a 2.6-mile shoreline. The Tank Pond map (p. 74) calls its outline "Tank Pond Boundary (Possible Marsh Creation)". The rock jetty fact sheet (p. 76) says the bayou meets "Babs Bay"; its inset map names Catahoula Bay and the main map Temple Bay.

## Open

- Whether the signed 78-page copy matches the print file (above).
- Whether "Babs Bay" in the rock jetty text is the water body the maps call Catahoula Bay or Temple Bay.
- The figure descriptions were checked by the model that wrote them, not by a person or a second model. Before relying on a placement, look at the image.
- The funding and permit status of each priority project after the plan: not researched here.
