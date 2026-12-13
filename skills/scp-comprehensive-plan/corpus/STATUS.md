# Comprehensive Plan corpus: status

As of 2026-11-02. Written for: an agent or reviewer deciding how far to trust the corpus and what to check next.

## What is here
- `scp-2030-comprehensive-plan.md`: the 2030 Comprehensive Plan (2011), 220 PDF pages.
- `scp-2030-comprehensive-plan-update.md`: the 2030 Comprehensive Plan Update (adopted November 3, 2022), 185 PDF pages.
- `images/`: 80 figure crops (`...-pNN-figN.jpg`) and 103 table snapshots (`...-pNN-tableN-snapshot.jpg`). All 183 are linked from the Markdown; none is unused; no link is broken. Size of the corpus: about 19 MB.
- Source PDFs are parish records and are not in the plugin. They were read from the local folder `$SCP_CIVICS_DATA`. The Pedestrian & Bicycle Master Plan (January 2019) is out of scope and is not indexed.

## How it was built
- **Converter:** MinerU 3.4.5, `pipeline` backend, `-m txt` (both PDFs have a text layer), `MINERU_PROCESSING_WINDOW_SIZE=4`, formulas off, on 16 GB. PDFs were split into chunks; every table page was re-run alone so that no table is merged across pages. Pages were renumbered to PDF page numbers.
- **Page headings:** one `## Page N` per PDF page: 220 and 185, matching `pdfinfo`. Printed page numbers differ from PDF pages (plan body: PDF page = printed + 10 up to the point where the PDF duplicates pages). Cite PDF pages.
- **Independent witness:** the PDFs' text layer (`pdftotext`). Surya was not run, because OCR adds nothing where a text layer exists. Pages with no text layer: plan p2 and p4, Update p2 and p185. Those pages were read from the images only.
- **Haiku 5.5 helpers** (many small sessions): proofread each of the 103 table snapshots against its Markdown (about 295 issues reported, 23 tables clean, many false alarms); rewrote 50 tables; described 46 supporting maps. Their output was applied by script only where a word-level diff against the original matched (ratio 0.85 or better, row count within 2). Four rewrites below that bar (Update p27 table 4, p156 table 25, p157 table 26; plan p203 table 42) were read by hand and kept because they restore truncated content.
- **Azure Document Intelligence** was suggested for the tables and not used. It is the obvious second opinion for the Update's action tables (see "Next checks").

## Counts
| | 2030 plan | Update |
|---|---|---|
| PDF pages / `## Page N` sections | 220 / 220 | 185 / 185 |
| Figures MinerU detected | 117 | 137 |
| Figures kept (map, diagram, locator, graphic) | 30 | 50 |
| Dropped (photos, logos, charts, ornaments) | 87 | 87 |
| Figures with a description | 30 of 30 | 50 of 50 |
| Tables (Markdown, each with a snapshot) | 43, plus 1 added by hand | 60 |
| Text-layer supplement blocks | 33 pages | 38 pages |

- "Table N:" at the start of a table caption is the build's sequence number, not the document's. The document's own label follows it (for example "Table 1: Table CON-1: ...").
- The plan's List of Tables (p8) has 13 entries. CON-1, ED-1, LU-1, LU-2, LU-3, LU-5, LU-6, PR-1, IMP-1 and IMP-2 are tables and are present. LU-4 (p67) is a bulleted call-out box, added by hand as a block. CON-2 and CON-3 (p39) are age-pyramid charts, not tables; their numbers appear only in the text-layer supplement, unordered. The Update has no List of Tables.
- Plan Table IMP-1 (action plan, PDF pp174-202) was rebuilt from the text layer, not from MinerU. The PDF repeats action-plan pages: pp185-195 duplicate the content of pp174-184. The corpus keeps both, as printed.
- Plan Table LU-6 (p84, land-use categories against zoning districts) was rebuilt from text-layer coordinates and checked against the image. The marks are: Rural Residential O-L; Low-Density R-1A, R-1AM, R-1B; Moderate-Density R-1AM, R-2, R-3, CR-1; Manufactured Home/RV R-1M; General Commercial C-2, C-3; Neighborhood Commercial CR-1, C-1, C-2 (circled); Riverfront Commercial B-1, G; Heavy Industrial M-2, M-3; Light Industrial M-1, AV-1; Riverfront Industrial B-2; Wetlands O-L, W-1; Parks and Open Space most districts. The H and MS columns carry the printed vertical text "Deletion or revision recommended".

## Checks run
- **Numbers and words against the text layer** (`scripts/check2.py` from the drainage skill, then a word comparison): 2 of 1,977 numbers and 9 of 17,419 words in the Markdown tables and text did not appear in the page's text layer. The residue was not chased.
- **Whole-document shingle check** (12-character strings from each page's text layer): flagged about 33 plan pages and 29 Update pages. Most are maps and charts, whose labels are in the images. Real losses were sidebars and call-outs (worst on Update pp93, 142, 145). Every page with 10 or more missing words got a "Text-layer supplement" block (unordered text appended to the page). Search hits in a supplement may lack context.
- **Ligatures:** the Update's text layer drops the second "f" (bufer, ofice, trafic, eforts); the plan's has spaced "fi" and "fl" (signifi cant, fi shing). 696 repairs were made with a dictionary-guarded script (log kept in the scratch area, not published). A few residuals remain, such as "fl oodprotection" and "fi shermen". Search both spellings. `<sub>` tags were stripped and the footer fragment "I M P LE M E N TAT I O N" was removed.
- **Tables:** every table was proofread by Haiku against its snapshot; 50 were rewritten; the rewrites were checked by diff and by the text layer. I compared two rewritten tables with their snapshots myself (Update p23 table 3, p35 table 7). Both matched.
- **Figure descriptions:** 34 of the 80 were written by looking at the image; 46 by Haiku. Four Haiku descriptions were spot-checked against images (plan p119 levee map, plan p145 park needs map, Update p120 West Shore Lake Pontchartrain map, Update p142 flood-depth page). All four were accurate and hedged. Each description is marked "visual reading, not stated in the plan's text".

## Future Land Use Map
- Images are at most 1400 px wide, JPEG quality 72. Plan Figure LU-5 (p72, also p18) and Update Figure LU-8 (p42, also p9) are legible at that size for area and category colors. The 14 zoom insets for communities (Update pp47-50) are readable at block scale. A single small parcel may not be resolvable at 1400 px. Ask Planning & Zoning for the digital layer.
- Both legends were transcribed by eye from the images into the figure descriptions. The Update's legend uses short names ("Residential High") where its tables say "High-Density Residential"; they are not merged.
- The 2016 interim Future Land Use Map named in Update p2 is not in the corpus.

## Not verified
- No visual sample of body pages. Only plan pp67 and 84 were compared with page images; other body pages were checked only against the text layer.
- Not every Haiku-rewritten table was re-viewed after the fix.
- Chart data is not tabulated (age pyramids, Update Figures LU-9 and LU-12).
- Some legends are not fully transcribed: the plan's zoning map (LU-4) and the Update's zoning map (LU-6) have small print cut at the edge; the plan's ED-1 legend heading is cut off; Update p86 fig 77 is cut off, p120 fig 106 is too small, p142 fig 123 has unreadable swatch labels.
- Whether the Future Land Use Map was amended after the Update: not established.
- Sub-plans the Update cites (Pedestrian and Bicycle Master Plan, Paul Maillard corridor study, Master Drainage Plan) were not read here.

## Source quirks, as printed
- Update Table LU-5 describes Low-to-Moderate Residential as "over six dwellings per acre". The plan's densities are Rural under 4, Low 4 to 8, Moderate over 8 dwellings per acre.
- The Update spells "Paul Mallard"; the street is Paul Maillard.
- The plan's map prints no community names. Community names come from the Update (pp47-50).
- The plan was adopted by the Commission on June 2, 2011 and by the Council on June 20, 2011 (plan p31). The Update says it is a "companion document" and "does not replace" the plan (p16).

## Test questions, answered from the corpus and checked against the PDF
Quotes below were found in the PDF text layer (`pdftotext`) for Update pp43, 44, 47 and 60. They are from the PDF, not copied from the corpus.

1. **Future Land Use categories and what each allows.**
   - Update (current map, Figure LU-8, p42): 12 categories. Residential, Table LU-5 p41: four. Employment, Table LU-6 p43: five. Buffers, wetlands and open space, Table LU-7 p44: three. Each row gives a description and recommended zoning districts.
   - Plan (2011, Figure LU-5 p72): 18 categories in five groups on pp73-79. Residential: Rural (under 4 du/ac), Low-Density (4-8), Moderate-Density (over 8), Manufactured Home/RV Park, Residential/Mixed Use. Employment: Heavy Industrial, Light Industrial, Riverfront Industrial, Business Park (p74). Commercial: three (p75). Activity centers: Regional, Mixed Use Corridor, Civic/Town Center (pp76-78). Recreation/Open Space p78; Wetlands p79. Plan Table LU-6 (p84) correlates categories with zoning districts.
2. **Industrial land and residential areas near industry.**
   - Plan p74, Heavy Industrial: potential to impact adjacent uses, so proper buffering is called for.
   - Update p43, Heavy Industrial: "Buffering is recommended".
   - Update p44, Industrial Buffer: separates heavy industry from residential uses.
   - Update p47, Montz: the industrial buffer discourages future residential uses near heavy industry.
   - Update p60, decision Policies 6, 7 and 9: segregate incompatible uses; incompatible detached single-family housing is not placed adjacent to existing industrial uses.
3. **One community: Norco.**
   - Map designation (Update p47, with inset): the Future Land Use paragraph describes neighborhood nodes and industrial buffers beside some industrial areas.
   - Goals and recommendations: plan pp76 and 81, Apple Street Mixed Use Corridor overlay (Action LU 1.1); Update pp52-60 (goals, actions, policies); Update p36 population by community; plan p66 Table LU-3 (Norco 3,597 to 3,074, 2000 to 2010, a 14% decline).
   - Established: the text designation and the policy wording above. Not established: any parcel-level designation. Reading a parcel from the inset is a visual reading.

## Next checks
1. Azure Document Intelligence (`bayou:document-ocr`, needs the user's approval and key) on the Update action tables (pp158-184) and plan Tables LU-6 and IMP-1, to compare against the Markdown.
2. Look at a sample of body pages in each document against the page images.
3. Obtain the digital Future Land Use layer from Planning & Zoning.
4. Check Commission and Council agendas for any map amendment after the Update.
5. Index the Pedestrian and Bicycle Master Plan if a case needs it.

## Redaction

Appendix A (Public Comments) prints residents' comments on the 2011 draft. Here the three commenters' names are replaced with "Commenter 1" to "Commenter 3". Their personal email addresses are replaced with "[email address removed]", and two residents copied on one email are shown as "[two private names removed]". Parish staff, consultants and officials named in the same emails are kept. Nothing else in the text was redacted (as of 2026-11-20).

---

# 2025 Hazard Mitigation Plan (`scp-hazard-mitigation-plan-2025.md`)

Converted 2026-12-10. The rest of this section is about this file and `scp-hazard-mitigation-plan-2025-actions.json`.

## Source
- Legistar matter 2025-0242, attachment "St. Charles HM Plan Final", 221 PDF pages with a usable text layer. Resolution 6848 adopted it on 2025-08-18, 9-0. FEMA's approval letter (Appendix D) is dated 2025-09-10, and the plan expires 2030-09-09.
- The parish website also posts a 220-page copy. Whether the two copies are identical is not established.
- The local PDF is reached through `$SCP_CIVICS_DATA/hmp-2025/` and is not published.

## Page map
Chapters 1–4: PDF page = printed page + 8. Appendices: A 151–160, B 161–164, C 165–168, D 169–172, E 173–186, F 187–221. Each `## Page N (printed X)` heading gives both numbers.

## How it was made
- MinerU 3.4.5 (pipeline backend) on 25-page chunks. The 95 pages that hold tables were then re-run one page at a time, because chunked runs merged tables across pages (for example, p. 177 swallowed E-5 to E-10). The build uses the single-page result wherever one exists.
- **Chapter 4 actions (PDF pp. 113–149) were rebuilt from the text layer's word positions** (`pdftotext -bbox`), not from MinerU. There are 138 actions: 50 carried over from the previous plan, 51 new, 28 completed and 9 deleted. Each action keeps its printed status, lead, funding, hazards and page. The same records are in the `-actions.json` file, which `scripts/hmp.py` reads.
- Words MinerU glued together in table rows were split 604 times. On text-layer pages, a split was made only where the text layer has the two words side by side. On the three image-only pages (103, 105, 106), only dictionary-checked lowercase joins were split. Dictionary words, compounds such as "floodplain", and emails and URLs were never split.
- 41 hand corrections, each checked against the text layer or page image:
  - joins in wrapped table cells;
  - Figure 3-1 (the CRS discount table, an image), transcribed by hand;
  - text MinerU dropped: the tail of a paragraph running from p. 20 onto p. 21, the Risk Factor formula on p. 23, the sea-level-rise equation on p. 38, the Figure 2-39 caption on p. 94, and the tail of a paragraph running from p. 190 onto p. 191;
  - the contents list (pp. 6–8), rebuilt from the text layer.
- A paragraph that runs over a page break sits under the page where it starts.
- Appendix D (FEMA letter, GOHSEP letter, Resolution 6848) is given as a checked transcription. The seal and signature crops are not included.

## Checks
- Numbers and words against the text layer (the drainage corpus's `check2.py`): 2,553 numbers checked, 10 not found; 7,391 words checked, 242 not found. All 10 numbers, and every flagged word except two, are on the image-only pages 103, 105 and 106, where there is no text layer to compare. Those tables (3-1 to 3-4) were compared with the page images by eye instead. The two exceptions are "soybean" on p. 211, which the text layer breaks across a cell line.
- Every text-layer line of five or more words outside Chapter 4 was searched for in the Markdown, and the search was rerun on the final build. All are found except the second SLR line on p. 38, which the text layer writes in Unicode math-italic letters. The Markdown gives it in plain text.
- Chapter 4: the 138 action IDs in the actions file match the set of action IDs in the text layer of pp. 113–149 exactly, with no duplicates. The Priority Risk Index weights in Table 2-6 (25/25/20/15/15) give the printed score for all 13 hazards.
- MinerU OCR'd the image text on pp. 158 (flyer), 160 (questionnaire) and 196 (email), and the result reads acceptably. It was not checked word by word.

## Figures
- 62 images:
  - 1 is cover art, not described;
  - 3 logos and ornaments were dropped;
  - 2 Appendix D crops (seal, signature) were removed;
  - 56 are described: 46 maps by Claude Sonnet and 10 charts and diagrams by Claude Haiku, following the rules used for the comprehensive plan.
- 13 map descriptions were checked against the image and are labelled so: the critical-facility maps on pp. 27, 28, 29, 31 and 32, and the flood, flood-zone and repetitive-loss maps on pp. 51, 53, 202, 203, 204 and 205. Five of the first eight checked needed corrections, all now made:
  - misplaced markers;
  - community names the map does not print;
  - a misspelt school name;
  - incomplete outline locations;
  - two density-map descriptions that contradicted each other.
- The other 43 descriptions are labelled "not checked against the image", and at that error rate they will contain mistakes. Check one against its image before relying on it.
- The Appendix F maps on pp. 202–205 are the same maps as Figures 2-16 to 2-19 on pp. 51 and 53, so each pair shares one checked description.
- Repetitive-loss maps (pp. 53, 204, 205) are described by area of the parish only, never by street or property.
- 150 table snapshots (images of each table, for checking a row against the page) are kept at no more than 1,000 px wide.

## Source quirks, as printed
- NFIP: the text on p. 54 says 11,382 policies, while Table 2-31 counts 11,281 insured structures. The parish is CRS Class 7 (Table 2-33, p. 54).
- Template carry-over: the PDF's metadata title is "ascension Parish Hazard Mitigation Plan", p. 99 (printed 2-83) mentions Ascension Parish, and Appendix B uses "city government" boilerplate.
- Rows are clipped at the edge of the source images in Table 3-1 ("management)") and Table 3-4 ("water use…", "disaster-").
- Action S-6's status is printed "Deleted - Action no longer need" and is kept as printed.
- The paragraph about uncertainty in loss estimates appears twice, on pp. 18 and 20–21.
- The repetitive-loss table in Appendix F is identical to the one in Chapter 2 (819 properties, $85,292,755 paid).

## Not established / open
- Whether the parish website's 220-page copy matches this one.
- 43 figure descriptions are unchecked, including the public-health map (p. 30) and every hazard map in Chapter 2 except the flood and repetitive-loss maps.
- OCR'd pages 158, 160 and 196 were not checked word by word.
- Chart values (pp. 19, 20, 109, 110) are read from bar heights, not from data.
- Whether any annual progress report or plan amendment has been filed since adoption (Appendix B calls for an annual committee meeting with progress reports 30 days before it).

---

# 2026 All Hazards Emergency Operations Plan, selected parts (`scp-all-hazards-eop-2026.md`)

Converted 2026-12-11. The rest of this section is about this file and its images (`images/scp-all-hazards-eop-2026-*`).

## Source
- The PDF posted on the DHSEP All Hazards Plan page as "2026 AHP Annex T Remove" (parish document 13844), saved through a browser on 2026-12-11. It is not on Legistar; the last EOP matter there is the 2014 presentation (2014-0106). It has 231 PDF pages, is Word-born with a full text layer on every page, and every footer reads "Rev 2026.1" and 7/28/2026.
- The posted promulgation statement is undated and unsigned, and the concurrence page has blank date and signature columns. Whether a signed copy exists is not established.
- The local PDF is reached through `$SCP_CIVICS_DATA/eop-2026/` and is not published.

## Scope
The user chose the Basic Plan with its front matter (PDF 1-35) and Annexes C Warning (58-66), D Evacuation (67-75), E Mass Care Shelter (76-80), H Hazardous Materials (94-100), Q Fixed Nuclear Facility (155-156) and S Tropical Storm and Hurricane (163-189): 94 pages. The rest is administrative or forms, and Annex W lists personnel and institutional populations, so those parts were not converted. Names and phone numbers are as printed (the user's decision, 2026-12-11).

## Page map
PDF = printed + 6 from printed 1 (PDF 7) to printed 183 (PDF 189). Annex T's printed pages 184-197 are not in the posted copy, so Annex U starts at PDF 190 = printed 198 and Annexes U to W are PDF = printed - 8. PDF 1-6 carry roman or no page numbers. Each `## Page N (printed X)` heading gives both.

## How it was made
- **Built from the text layer, not MinerU.** MinerU dropped text on the 2025 HMP, and this PDF's text layer is complete, so the build reads word positions (`pdftotext -bbox-layout`). It drops the letterhead (everything down to the `communications@` line) and the "Rev 2026.1" footer by position, joins wrapped lines into paragraphs, and starts a new paragraph at each outline marker (I., A., 1., a., i., 1), •).
- Tables are rebuilt from word positions with a column map per page. Cells in the siren table are vertically centred over two or three lines, so each word joins the row whose siren number is nearest. The industrial test schedule puts each time under its day by x position. Three hand fixes are applied, each asserted to match once: the cover's small capitals, the superscript in "2nd" (siren #71) and "1st" (the test schedule's spanning row).
- A paragraph that runs over a page break is split at the break and sits under both pages.
- The two-column lines-of-succession page (PDF 29) gives each group of titles as one line. The source does not label the groups.
- Build tools are in the private `.context/eop-build/` (`build_eop.py`, `check_eop.py`, `descs.json`).

## Checks
- **Line coverage:** every text-layer row on every converted page, reduced to letters and digits, was found in that page's Markdown. On table pages, every word was found at least as often as the source has it. Result: 0 missing. Annex H App. 2 (PDF 100) is the exception: its labels are text boxes over a map, and they are given in the figure description.
- A separate word count against `pdftotext -layout` for the same pages found only letterhead words and words the build had rejoined across a hyphen ("man-made", "2-mile", "low-lying") short.
- Tables were compared with the page's `-layout` text row by row. The test schedule (PDF 66) and the last siren page (PDF 65) were also compared with page renders.
- `scripts/eop.py` parses the file and finds 37 sirens, 33 pick-up points, 5 reception centers, 16 test-schedule rows and 31 Annex H facilities (`tests/test_eop.py`).

## Figures
- 13 image files for 14 figure slots. The letterhead logo on every page was dropped.
- PDF 73 (Annex D App. 1) and PDF 176 (Annex S App. 2) carry the same evacuation-route map (byte-identical), shipped once.
- The organization chart appears twice (PDF 27 and 175). The two files differ but show the same boxes and names, compared by eye. It is transcribed in full at p. 27.
- PDF 100 is a crop of the rendered page, so it includes the railroad and highway label boxes drawn over the scan.
- Every description was written by Claude (Opus) from the image and checked against it, and each is labelled with how it was made. The org chart, the 2020 succession letter (p. 30) and the 2006 NIMS resolution (p. 35) are transcriptions. The shelter-sector map (p. 177) is 275 by 200 pixels, so which parishes are in each sector cannot be read. The five SLOSH surge maps (pp. 185-189) are described by colour on each map's own scale, which differs from map to map.
- Images are kept at their source size up to 1,400 px, as JPEG quality 72.

## Source quirks, as printed
- Annex S lists Appendices A to G in §VIII, but the pages are numbered 1 to 7. Its §IX lists Attachments A to F (EOC personnel, Parish Council, fire departments, parish administration, civic associations, support parishes), and none is in the posted copy.
- Annex E says shelters are listed in "Annex E Appendix 2" (p. 79) and that shelter management is in "Annex F: Appendix 1" (p. 77). Annex E's own appendix list says "None" (p. 80).
- Annex H says "Twenty-nine major industrial sites (Appendix 2)" and "5 major highways (Appendix 3)" (p. 94). The facility list is Appendix 1, with 31 rows, and the map is Appendix 2. There is no Appendix 3.
- Annex D says six industrial Emergency Planning Zones (p. 67); Annex H names four (p. 96).
- The table of contents calls Annex C Appendix 2 "Industrial Siren Locations"; its page title is "Industrial Siren Test Schedule".
- Mass notification is "Everbridge" in Annex C (p. 59) and "Blackboard Connect" in the Annex S timeline (p. 180).
- Annex S App. 7 prints Category 5 winds as "< 155 MPH" with "Storm Surge (<25 Feet)", then says flooding "could be as high as 28 feet" (p. 189). Its wind bands (Cat 3 111-130, Cat 4 131-155) differ from the Saffir-Simpson text earlier in the annex (111-129, 130-156; p. 163). The SLOSH maps use NGVD and the levee heights use NAVD.
- The Basic Plan says "Gulf of Mexico" (p. 14); Annex S says "Gulf of America" (pp. 163-164).
- Basic Plan V.C.2 breaks mid-word into the next list item: "under the direc" / "3. tion of the DHSEP" (p. 22). Other numbering slips as printed: "4. 4. National Terrorism Advisory System" (p. 17), "X. XI. APPENDICES" (p. 26), and NIMS listed twice among the acronyms (p. 12).
- The Basic Plan cites "The St. Charles Parish Chapter (Section B.4)" (p. 25), and the 2020 letter cites "Article 111, Section B.4" (p. 30); both mean the Home Rule Charter, Article III.
- Annex S says the parish "complies with the Louisiana Building Codes as adopted in 2006" (p. 166).
- The Basic Plan's local authorities (p. 25) include "Ordinance 33-3-302" and "Ordinance 66-3-302", which are not in the parish's year-month-number form.
- The numbered pink circles on the Annex H map (p. 100) are not explained anywhere in the plan.

## Not established / open
- What "PRA" means in the siren table, and what the "*" on some codes (D3*, D4*, B3*) means. `eop.py` reads PRA codes as the Waterford 3 section codes used for the pick-up points and reception centers, and says so in its output.
- The vintage of the SLOSH screenshots (a Windows XP desktop, "SLOSH Package 1.35") and of the hurricane evacuation-route map.
- Whether DHSEP's Standard Operating Procedures for Natural and Technological Hazards, which hold the zone maps, call lists and traffic control points, can be obtained. They are a records-request target.
- Annex Q defers to the Louisiana Peacetime Radiological Response Plan and to parish radiological procedures, neither of which was read.
