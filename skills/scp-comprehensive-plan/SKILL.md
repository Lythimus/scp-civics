---
name: scp-comprehensive-plan
description: Look up what the St. Charles Parish, Louisiana 2030 Comprehensive Plan (2011) and its 2022 Update say about a place, parcel, Future Land Use category or topic, with PDF page. Reads the designation and zoning at an address from the parish GIS layer, with rezonings since 2022, and keeps the map apart from the plan's goals. Use when a rezoning or map change is tested against the plan (App. A Sec. XV.D.1 and XV.E.1) or someone cites it. Also holds the 2025 Hazard Mitigation Plan (Res. 6848, FEMA-approved to 2030-09-09) with hazard ratings, repetitive-loss counts, 138 mitigation actions and the annual review it promises, and parts of the 2026 All Hazards Emergency Operations Plan (Basic Plan, warning, evacuation, shelter, hazardous materials, nuclear and hurricane annexes) with industry's notification obligations, emergency classification levels, who orders an evacuation, sirens and test times, pick-up points, reception centers, industrial planning zones, levee heights and the hurricane timeline.
argument-hint: <place, parcel (address or lat,lon), land-use category, topic, or hazard>
allowed-tools: Bash, Read, Grep, Glob, Skill, AskUserQuestion, WebSearch, WebFetch
---

# St. Charles Parish Comprehensive Plan: what it says

The corpus is converted and checked. Work from it; do not re-download or re-convert the PDFs. This is research, not legal advice. Whether a rezoning is "consistent" with the plan is a judgment for the Commission, the Council and counsel, so report what the plan says, not a verdict.

```bash
CP="${CLAUDE_PLUGIN_ROOT}/skills/scp-comprehensive-plan/corpus"
# $CP/scp-2030-comprehensive-plan.md          2011 plan, 220 PDF pages
# $CP/scp-2030-comprehensive-plan-update.md   2022 Update, 185 PDF pages
# $CP/images/   figure crops and table snapshots    $CP/STATUS.md  what was verified and what was not
```

The parish also serves the map as a GIS layer, which this script reads:

```bash
FLUM="${CLAUDE_PLUGIN_ROOT}/skills/scp-comprehensive-plan/scripts/flum.py"
python3 "$FLUM" address "<street address>"   # FLUM category and zoning district there (parish geocoder)
python3 "$FLUM" point <lat> <lon>            # the same, sending nothing but the point
python3 "$FLUM" amendments                   # polygons tied to an ordinance since the 2022 Update
```

Read `$CP/STATUS.md` before relying on a table, a map legend or a figure description. The source PDFs are not in the plugin. If `SCP_CIVICS_DATA` points to a folder holding them, check quotes against them. If it is unset, cite the corpus and say that no check against the PDF was run.

## Which document governs (as of 2026-11-02)

- The **Update** (cover: adopted November 3, 2022) says it "does not replace" the 2030 plan but "serves as a companion document" (Update p16). It revises the Future Land Use Map, with "streamlined" categories (Update p41), and carries an updated action matrix.
- **Current map:** Update Figure LU-8, "Source: St. Charles Parish/CPEX May 2022" (Update p42), with zoom insets on pp47-50. The 2011 map (plan Figure LU-5, p72; repeated at p18) is the earlier map.
- The Update's resolution text (Update p2) records an intermediate "St. Charles Parish Future Land Use Map 2016", approved by the Commission on 2016-09-01 and supported by Ordinance 16-9-16. That digital map is not in the corpus.
- The 2030 plan was adopted by the Commission on June 2, 2011 and by the Council on June 20, 2011 (plan p31). The Update was adopted by Commission Resolution 2022-1, supported by Council Resolution 6688 (Legistar 2023-0056, approved 2023-03-13); see `scp-civics:scp-land-use-process`, `references/code-sections.md`.
- **Amended since the Update (parish GIS layer, read 2026-12-10):** the layer `FLUM_2023` stamps 298 of its 299 polygons with P&Z Res. 2022-1-RES and Council Res. 6688, and 8 polygons were edited to follow rezonings: ordinances 23-8-1, 23-8-5, 24-3-3, 24-7-10, 24-10-1 and 25-3-1 (one also cites 15-3-5), last edited 2025-04-04. Run `flum.py amendments` for the current list. **None of those seven ordinance titles names the Future Land Use map**: each is a plain zoning reclassification (Legistar, checked 2026-12-10), including 24-7-10, W-1 to M-2, now Heavy Industrial on the layer. So the layer differs from Figure LU-8 where staff redrew it after a rezoning. Whether a Commission resolution amending the map came with any of these is **not established**. Map amendments follow their own path (`scp-civics:scp-land-use-process`, `references/code-sections.md`), so a layer edit is not by itself an adopted amendment. Report the layer and the figure side by side, and say which one a statement rests on. The layer shows only what staff entered. A Legistar title search on 2026-11-02 found no Council matter naming "Future Land Use" after 2021, Commission resolutions aren't in the API, and a change made without a GIS edit wouldn't show. Before calling a designation current for a case, check the layer, the rezoning ordinances near the site, and the Commission and Council agendas (`scp-civics:scp-land-use-process`).
- The category names differ between documents. The plan has 18 map categories in five groups (plan pp73-78). The Update has 12 (Update pp41-44). The Update's map legend uses short names ("Residential High") where its tables say "High-Density Residential". Quote the document you cite; do not merge them.

## Steps

1. **Classify the input.**
   - *Community or place name:* go to step 2a.
   - *Parcel* (address, parcel number or coordinates): step 2b.
   - *Category* (for example "Heavy Industrial"): step 2c.
   - *Topic* (for example residential near industry): step 2d.
2. **Find the map designation.** Keep it apart from everything in step 3.
   - **a. Community.** Update pp47-50 give a "Future Land Use" paragraph per community (Montz, Norco, New Sarpy, Destrehan, St. Rose and the others), each with a zoom inset. The plan's map prints no community names, so use the Update for names. Plan Table LU-3 (p66) and Update p36 give population by community.
   - **b. Parcel.** The plan gives no parcel-level designations in text. Run `flum.py address` or `flum.py point` and report the category as **the parish GIS layer's reading at that point, as of the date read**. Give any ordinance or P&Z case the polygon records. A point is not a parcel. When a parcel may straddle two categories, place its edges with `bayou:parish-assessor-gis` (polygon at an address or point, owner of record, every zoning district it touches) and query points near each edge. **Without bayou:** use points from the parish assessor's or GIS viewer, or the street address and cross roads, and say where the points came from. Then set the reading beside Figure LU-8 and its insets, labelled **a visual reading**, and report any difference: the layer carries later changes (see "Which document governs"), and the figure is what the Update adopted. If the source is down, fall back to the figure alone, label it a visual reading, and ask Planning & Zoning (contacts in `scp-civics:scp-land-use-process`) for a written designation. Committed images are downsampled (see STATUS), so a small parcel may not be resolvable from the figure. Say so rather than guess.
   - **c. Category.** Update Tables LU-5, LU-6 and LU-7 (pp41, 43, 44) give each category's description and recommended zoning districts. Plan pp73-78 give the 2011 descriptions. Plan Table LU-6 (p84) correlates 2011 categories with zoning districts.
   - **d. Topic.** `rg -n -i "<term>" "$CP"/*.md`. Search both spellings where the Update drops a doubled letter (`buf+er`, `of+ice`, `traf+ic`); STATUS explains the repair. Table rows and text-layer supplements are searchable the same way.
3. **Find the goals and recommendations.** These are separate from the map. Plan goals and policies: p81 on (Land Use, Housing and Community Character), then each element's goals and the Action Plan tables (Table IMP-1, from plan p173; the PDF repeats some of those pages). Update: goals p52, updated land use actions pp53-56, the rezoning and development decision policies (Policies 1-9, the guidance for Action LU 1.4) pp57-60, the goals and priority actions summary pp154-157, and the action tables pp158-184. Give each item's number, wording and page, and its timing or lead where a table gives them.
4. **Write the answer** in this order: designation (map, document, page, whether text or visual reading); category description and recommended zoning (quote); goals and recommendations (quote, with numbers); context such as population (dated); **Established** (each fact with document and page); **Not established** (each gap, and what was searched, with the date). Cite PDF pages as "Update p47". Printed page numbers differ from PDF pages.

## The 2025 Hazard Mitigation Plan

The corpus also holds the parish's Hazard Mitigation Plan, a separate plan from the Comprehensive Plan:

```bash
# $CP/scp-hazard-mitigation-plan-2025.md           2025 HMP Update, 221 PDF pages
# $CP/scp-hazard-mitigation-plan-2025-actions.json its 138 mitigation actions, rebuilt from the text layer
HMP="${CLAUDE_PLUGIN_ROOT}/skills/scp-comprehensive-plan/scripts/hmp.py"
python3 "$HMP" summary                                   # counts by group, category and status
python3 "$HMP" actions --hazard flood --group new        # filters: --group --category --hazard --status --lead --funding --text
python3 "$HMP" show S-40 PP-12                           # every field, with the 2025 comment
```

**What it is (as of 2026-12-10).** It is a single-jurisdiction plan, prepared by LSU's Stephenson Disaster Management Institute for the parish Department of Homeland Security and Emergency Preparedness (DHSEP). The Council adopted it by Res. 6848 (Legistar 2025-0242, 2025-08-18, 9-0). FEMA approved it on 2025-09-10 and GOHSEP's letter of the same day says it is in effect until **2030-09-09** (App. D, PDF pp. 169-171). The FEMA letter says the approval "does not demonstrate approval of projects contained in the plan". The plan itself (p. 149, printed 4-41) says listing an action "does not commit the parish to implementation". A FEMA-approved plan is what keeps the parish eligible for HMGP and Flood Mitigation Assistance grants. The corpus copy is the Legistar attachment "St. Charles HM Plan Final" (221 PDF pages). The parish website posts a 220-page file; whether the two are identical is not established.

**Where things are** (PDF pages; for chapters 1-4, printed page + 8 = PDF page):

| Part | PDF pp. |
|---|---|
| Steering committee | 5 (titles at 157, App. A) |
| Population, economy | 10-12 |
| Risk method, Priority Risk Index (Table 2-6), National Risk Index, social vulnerability | 21-26 |
| Critical facility maps (fire, government, police, medical, schools, other) | 27-32 |
| Development trends, land use | 33-34 |
| Hazard profiles: coastal 35, drought 41, excessive heat 45, flooding 49 (repetitive loss 52-53, NFIP and CRS 54), levee failure 59, saltwater intrusion 62, thunderstorms 65, tornadoes 77, tropical cyclones 83, wildfires 94, winter weather 99 | 35-102 |
| Capability assessment: plans, codes, staff, Community Rating System | 103-108 |
| Goals | 111 |
| Mitigation actions: previous-plan updates, new, completed, deleted | 113-149 |
| App. A planning process (meetings, survey, public review) | 151-160 |
| App. B plan maintenance | 161-164 |
| App. C critical facilities by hazard | 165-168 |
| App. D FEMA and GOHSEP approval letters, Res. 6848 | 169-172 |
| App. E state worksheets (building inventory of public facilities 177-182; NFIP 184) | 173-186 |
| App. F Community Rating System Activity 510 | 187-221 |

**Using it.**
- *What has the parish said it will do about a hazard, a place or a facility?* Run `hmp.py actions` with `--text`, `--hazard` or `--lead`, then `show`. Report the action's status as printed ("Ongoing", "Not Started - Carried Over", "NEW", "Completed", "Deleted - ...") with its 2025 comment and page, and say that an action is a stated intention, not funding. Actions S-39 to S-58 are one per watershed of the 2021 East and West Bank Master Drainage Plans, and each comment lists that watershed's projects. Take a project's funded or built status from `scp-civics:scp-master-drainage-plan` (`--history`), not from this plan.
- *How risky is a hazard here?* Use the plan's Priority Risk Index (Table 2-6, p. 25) and its hazard profile, and quote them as the plan's ratings. For the National Risk Index at a point or tract, use `bayou:fema-flood`. Without bayou, use FEMA's National Risk Index map (hazards.fema.gov/nri) and say the point check was not run.
- *Flood insurance and repetitive loss.* The plan gives parish counts only: 819 repetitive-loss structures (796 residential, 23 commercial), 2,284 claims and $85,292,755 paid (Table 2-30, p. 52), plus parish-scale maps. Report counts and areas, never individual properties. On p. 54 the text says 11,382 NFIP policies and Table 2-31 says 11,281 insured structures; give both. The parish is in the Community Rating System at Class 7 (Table 2-33, p. 54).
- *A rezoning or development near a hazard.* The plan says development since 2020 "has not in any knowing way altered the parish's vulnerability" (p. 33, printed 2-17). It also says new and updated local plans should be consistent with its goals "and will not contribute to increased hazards" (p. 164, printed B-4). Those are the plan's words, not a code test. Only the Comprehensive Plan is tied to rezoning by code (App. A Sec. XV.D.1 and XV.E.1).
- *Holding the parish to it* (App. B, pp. 161-164; Ch. 3, p. 107):
  - A planning committee, run by the DHSEP Director, is to meet each year. Each action's lead agency is to send the Director a progress report at least 30 days before that meeting.
  - The annual reports are kept by the Director. The meetings are to be publicized, with a public forum "as needed".
  - Significant amendments need a public hearing. The plan lists "designating willing and voluntary citizens" as committee members among its outreach options.
  - As a Community Rating System participant, the parish must send FEMA an evaluation report on implementing the plan by October 1 each year, and "that report must be made available to the media and the public" (p. 107, printed 3-5).
  - The next update is to begin at least a year before the plan expires.
  - Whether these meetings and reports have happened is **not established**. They are what to ask for: `scp-civics:scp-prr` drafts the request (custodian: the parish, DHSEP).

The plan carries text from the consultant's template for other parishes: the PDF's title field says "ascension Parish Hazard Mitigation Plan", p. 99 (printed 2-83) mentions Ascension Parish, and App. B speaks of "city government" and "each municipality". St. Charles has no incorporated municipalities. Quote such passages as printed, with a note. Read `$CP/STATUS.md` for how the action tables and figures were checked.

## The 2026 All Hazards Emergency Operations Plan (selected parts)

The corpus also holds parts of the parish's Emergency Operations Plan (EOP), which says who does what once an emergency starts. The Hazard Mitigation Plan says what the parish will do before one.

```bash
# $CP/scp-all-hazards-eop-2026.md   front matter, Basic Plan and Annexes C, D, E, H, Q, S (94 of 231 PDF pages)
EOP="${CLAUDE_PLUGIN_ROOT}/skills/scp-comprehensive-plan/scripts/eop.py"
python3 "$EOP" section D3          # sirens, pick-up points and reception center for a section code
python3 "$EOP" section             # count per code
python3 "$EOP" sirens --town Norco # the parish siren list
python3 "$EOP" industry shell      # Annex H facility address beside Annex C's siren test time
```

**What it is (as of 2026-12-11).** "St. Charles Parish All Hazards Emergency Operations Plan 2026", footer "Rev 2026.1", dated 7/28/2026. It is posted on the DHSEP [All Hazards Plan page](https://www.stcharlesparish.gov/departments/emergency-preparedness/all-hazards-plan) as "2026 AHP Annex T Remove", and the corpus copy was saved on 2026-12-11. The Parish President promulgates it; it is not a Council act. The promulgation statement says DHSEP reviews it annually and GOHSEP every fourth year (PDF p. 7). The posted copy's promulgation is undated and unsigned, and its concurrence page lists six officials with blank date and signature columns (p. 8). Annex T (terrorism) is not in the posted copy, so the printed page numbers jump from 183 to 198. PDF = printed + 6 up to printed 183; Annexes U to W are PDF = printed - 8. Annexes A, B, F, G, I to P, R, U, V and W are not converted. The corpus header gives their PDF pages; read the PDF for them.

**Where things are** (PDF pages):

| Part | PDF pp. |
|---|---|
| Promulgation, concurrence, acronyms | 7-12 |
| Basic Plan: hazards list (THIRA), industrial obligations, the parish's four emergency classification levels, protective actions | 13-17 |
| Basic Plan: who does what in the EOC, direction and control, continuity of government (alternate EOC and seat of government) | 17-26 |
| App. 1 organization chart (image, transcribed), App. 2 lines of succession, App. 3 vital facilities, App. 5 NIMS resolution (2006) | 27-35 |
| Annex C Warning; App. 1 siren list, App. 2 industrial siren test schedule | 58-66 |
| Annex D Evacuation; App. 1 route map, App. 2 pick-up points, App. 3 reception centers | 67-75 |
| Annex E Mass Care Shelter | 76-80 |
| Annex H Hazardous Materials; App. 1 industrial facilities, App. 2 highway and railroad map | 94-100 |
| Annex Q Fixed Nuclear Facility (two pages) | 155-156 |
| Annex S Tropical Storm and Hurricane: levees, ESF leads, EOC daily schedule, response timeline, surge maps | 163-189 |

**Using it.**
- *What a plant must do in a release.* The Basic Plan says industrial facilities "are asked to fulfill" five obligations during a hazardous-material incident (PDF p. 15). They are: notification by public telephone, industrial hotline or the Waterford 3 hotline; the parish's emergency classification level; wind direction and speed; recommended protective actions; and a technical advisor. Annex H's list of "expectations" adds "Initial and follow-up notification (usually within 5 minutes)" and on-site media information (p. 95). Neither list cites an ordinance. The plan's local authorities (p. 25) are Ord. 80-6-3, 81-11-7, 84-2-14 and 92-423, which were not read here, plus two numbers that are not ordinance numbers ("33-3-302", "66-3-302"). The parish code itself has a reporting rule. Sec. 25-71 (Ord. 14-1-12, in the storm-water chapter) says a hazardous or toxic spill or release "shall be immediately reported" to the parish Fire Department and LDEQ, and makes the operator responsible for notifying every appropriate agency. Sec. 2-18 gives DHSEP the job of keeping the emergency plans. The code index text is OCR, so read both sections through `scp-civics:scp-ordinances` (`code_search.py get`) before quoting. To set the plan beside what a plant actually reported, use `scp-civics:scp-facilities` §4: it holds the routes to LDEQ's files and the National Response Center reports, with and without bayou.
- *Classification levels.* Unusual Event, Alert, Site Area Emergency and General Emergency, defined for the parish at p. 15 and for the nuclear plant at p. 16. At Alert or higher, the Parish President's office, through DHSEP, may order access control, respiratory protection, shelter in place or evacuation (p. 17). Annex S applies the same four levels to hurricanes by forecast track and timing (p. 167).
- *Who orders an evacuation.* The Parish President has "the ultimate authority to order an evacuation" (p. 68). For emergencies with little or no warning, the Incident Commander on scene implements it (p. 67). For hurricanes the parish issues only one kind of order, Mandatory (p. 167). People without their own transport are told to call the EOC (p. 69). Annex D's reception centers are labelled "(Waterford-3 Evacuation Plan)" (p. 75). Its pick-up points (p. 74) use the same section codes but carry no such label. Use `eop.py section`.
- *Industrial planning zones.* Annex D says DHSEP has identified six 2-mile and 5-mile Emergency Planning Zones around industrial facilities (p. 67). Annex H names four: Taft Industrial Area, Bayer Luling Site, Shell/Valero - Norco and Cornerstone - Ama/Luling (p. 96). The zone maps, traffic control points, call lists and warning coverage maps are in DHSEP's "Standard Operating Procedures for Natural and Technological Hazards" (pp. 62, 68), which are not posted. Annex H also says industries must give local officials hazardous-material lists and site plans (p. 95). Both are records-request targets: `scp-civics:scp-prr` (custodian: the parish, DHSEP).
- *Warning.* Tests on the first Thursday of each month: flashing signs at 11:30 AM, the cable alert at 11:54 AM and the fixed sirens at 12:00 noon. The industrial hotline is tested every Monday at 9:00 AM (p. 60). Entergy (Waterford 3) maintains the fixed sirens and the helicopter alerting devices (p. 62). The siren list (37 sirens) and each plant's own siren test time come from `eop.py`.
- *A rezoning or development in a hazard area.* Annex D: "DHSEP discourages development in hazard zones, especially residential development" (p. 68). Annex H: "Extensive hazard analysis has been done on all industry in the parish" (p. 95). Quote them as the plan's words. Whether DHSEP has ever commented on a rezoning is not established.
- *Hurricanes.* Annex S gives the plan's levee heights, flood elevations in feet NAVD, as of the 2026 plan (p. 164). The East Bank hurricane protection levee's lowest point is 14.51 ft, and it is "not recognized as providing 100-Year protection" by the Corps. The Ormond and Willowdale/Willowridge ring levees are 4 ft and the Sunset Drainage District levee is 5 ft. The annex also says more than 52,000 people are vulnerable and an evacuation could take 48 hours (p. 164). The response timeline runs from hour -120 to re-entry (pp. 180-183). For a Category 1 storm or tropical storm only, Harry Hurst Middle School and Hahnville High School are prepared as shelters (p. 181), and out-of-parish sheltering is arranged with Tangipahoa Parish (p. 182). Surge heights by category are in App. 7 (pp. 184-189). Quote its text for heights; the SLOSH screenshots are old model output, each on its own colour scale.
- *Shelters.* Annex E says shelters are listed in "Annex E Appendix 2" (p. 79), but Annex E has no appendices, so the posted plan carries no shelter list. Annex S lists attachments A to F, including EOC personnel and civic associations (p. 173). They are not in the posted copy. Point to SCP Alerts and the EOC for open shelters (`scp-civics:scp-facilities` §5).

The text is as printed, including its inconsistencies, so quote them with a note: Everbridge in Annex C against Blackboard Connect in the Annex S timeline; "twenty-nine major industrial sites (Appendix 2)" against 31 rows in Appendix 1; Category 5 winds printed as "< 155 MPH". `$CP/STATUS.md` lists the rest and how the tables and figures were checked.

## Rules

- Quote or paraphrase closely; give document and PDF page for every claim. If the corpus and the PDF disagree, the PDF wins and the difference goes in the answer.
- A figure description is a visual reading written during conversion. It is not the plan's text. Cite the figure and page, and say it is a reading.
- Perishable facts get dates: map currency, population figures (2010 and 2020 census years in the Update), adoption dates.
- Say what the plan does not cover. It sets no parcel boundaries, and it is guidance: App. A Sec. XV.D.1 tests the Future Land Use Map, and XV.E.1 tests the "goals and recommendations", so give both and let the user argue consistency. Procedure, notice rules and the R.S. 33:108 amendment path are in `scp-civics:scp-land-use-process` and `scp-civics:scp-case-check`.
- Sub-plans the Update cites are not in the corpus: the Comprehensive Pedestrian & Bicycle Master Plan (Ord. 19-2-9, 2019), the Paul Maillard Road Revitalization Plan (Ord. 14-12-7, 2014; overlay zone Ord. 15-12-18) and the Master Drainage Plan (`scp-civics:scp-master-drainage-plan`). The parish posts the first two on its [Comprehensive Plan page](https://www.stcharlesparish.gov/departments/planning-and-zoning/comprehensive-plan). Every other adopted plan, with its adopting act, is in `scp-civics:scp-government` (`references/plans.md`). Say which plan a question needs and that it was not read here.
- Skills draft and research. Never send a request, file a comment or contact staff on the user's behalf.
