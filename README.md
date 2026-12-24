# St. Charles Parish Civics

A Claude Code plugin for residents, journalists and advocates researching local government in St. Charles Parish, Louisiana.

It records how parish processes work and where the records are, including what the parish portals and websites make hard to find.

**This is not legal advice.** Check every citation, deadline and contact against its source before relying on it. Parish staff, fee schedules and code sections change, and each skill says when its information was last checked.

## Skills

| Skill | Use it for |
|---|---|
| `scp-civics:scp-government` | Start here. How parish government is organized and how to take part: who decides what under the Charter, which offices the Council doesn't control, how an ordinance passes, Council and board speaking rules, getting an item on an agenda, appointments and petitions. Which council, school board and legislative districts and polling place an address is in, an Open Meetings Law timing check for one meeting, and an index of adopted parish plans with their adopting acts. Routes other questions to the skill below that answers them |
| `scp-civics:scp-land-use-process` | Rezonings, Future Land Use Map amendments, plats and waivers, variances, permit routes (MyGovernmentOnline needs a sign-in), code-enforcement complaints, notice rules, Herald Guide legal notices, Legistar quirks, the Industrial Development Board, parish contacts |
| `scp-civics:scp-case-check` | Auditing one rezoning, plat or variance from its case number: its path, notice day counts, deadlines, Future Land Use Map resolution, plat against drainage study, waivers, and questions for staff |
| `scp-civics:scp-watch` | A standing search for a project, applicant, place or topic across the Herald Guide legal notices, Parish Council matters on Legistar and the meeting calendar for every parish body, reporting only what is new since the last run: new meetings, cancellation notes, agendas posted and agenda lines that match. The watch lives in your project folder. |
| `scp-civics:scp-decisions` | How the Council has actually decided: every rezoning since 1999 by district, place or period, with staff and Commission recommendations, the result read from the matter's history, and who voted no or was absent. Also topic searches, one member's record, one matter's full history, and the past rezonings closest to a pending one |
| `scp-civics:scp-meeting-record` | What was said and voted at a parish meeting: finds the recording, makes a timestamped transcript (YouTube captions or local Whisper), checks it against the agenda, flags garbled names against a roster of officials and board members, and checks quotes and votes against Legistar |
| `scp-civics:scp-incentives` | Tracing a project's PILOT lease, bonds and tax exemptions through the Industrial Development Board, Parish Council, State Bond Commission and ITEP: signed minutes, audits, Council consent, the resident-hiring policy, and the taxing bodies affected. |
| `scp-civics:scp-economic-development` | What the parish pursues before a case exists: the Department of Economic Development and Tourism, the Economic Development Council's minutes, grant applications, state and company cooperative endeavor agreements, state capital outlay lines with line-item vetoes, federal grants and subawards, and economic development districts. For a site or project, what the parish applied for, received or promised, set in time beside what it said in public |
| `scp-civics:scp-communities` | Who lives next to what: each of the 14 communities' council districts, 2020 census counts, ACS estimates with margins of error, population in industrial Future Land Use categories and within a distance of LDEQ-registered sites, and nearby schools and nursing homes. Compares all 14, gives tract and block group figures for an address, and maps where enacted rezonings to industrial districts have landed |
| `scp-civics:scp-budget` | What the parish budgeted or spent on a project, fund or department: proposed and adopted budgets, amendments, capital projects reports and council districts, Council millages by tax year, sales tax, audits and how a budget gets adopted. Keeps requested, adopted, amended and spent amounts apart. Also who got a contract and under what approval (bid openings, contract and change-order matters, Public Bid Law for the parish, Sheriff and School Board), and the tax base: principal taxpayers, Tax Commission data, exempt industrial value, abatements and every taxing body's millage |
| `scp-civics:scp-facilities` | Which industrial sites are registered at an address or near a point, with LDEQ AI and EPA IDs, and who to call about an odor, flare, spill or release at that hour. Drafts the report for you to make; it doesn't name a source from a smell. Also lists the sites the parish itself holds permits for, and covers preparedness: the emergency operations and hazard mitigation plans, sirens, shelter and evacuation instructions, the Waterford 3 zone and the LEPC |
| `scp-civics:scp-ordinances` | Searching the parish code, Charter, zoning and subdivision appendices from a local copy, reading a section by number, and checking Legistar for later amendments |
| `scp-civics:scp-coastal-zone` | The parish's own coastal permitting: the Coastal Zone Advisory Committee's permit lists (local or state concern, EXEMPT, NDSI or CUP), a site or footprint against the state's coastal zone, five-foot and fastland maps, mapped permits near a place, the comment, hearing and appeal clocks, the converted Local Coastal Program with its 14 Environmental Management Units, and the converted 2025 SHIELD coastal restoration plan |
| `scp-civics:scp-master-drainage-plan` | Checking a proposed project against the parish Master Drainage Plan: which study covers the site, which planned improvements it touches, what they cost, and whether they have been funded or built, including which parish projects name federal money or a Corps permit |
| `scp-civics:scp-comprehensive-plan` | What the 2030 Comprehensive Plan (2011) and its 2022 Update say about a place, parcel, Future Land Use category or topic, with document and page. Keeps the map designation apart from goals and recommendations, and says which map is current. Reads the designation and zoning at an address from the parish's GIS layer, with the rezonings that changed the map since 2022. Also holds the 2025 Hazard Mitigation Plan: hazard ratings, repetitive-loss counts, and its 138 mitigation actions by status, lead agency and funding source. And parts of the 2026 All Hazards Emergency Operations Plan: what industry must report in a release, the classification levels, who orders an evacuation, sirens and test times, pick-up points and reception centers, levee heights and the hurricane timeline |
| `scp-civics:scp-prr` | Getting records from a St. Charles Parish body: finds the custodian, asks what decides scope and speed, drafts the request, and can fill the parish portal form up to Submit. After sending (`--after`): request log, statutory dates, reading replies and denials against the statute, indexing a production against the request's items, follow-up drafts, the R.S. 44:35 route |

The plugin drafts and researches. At your request it can fill the parish records form, but you review it and click Submit. It never sends a request, files a comment or buys a record.

## Install

```
/plugin marketplace add Lythimus/scp-civics
/plugin install scp-civics@scp-civics
```

Some scripts need Python 3. Herald Guide OCR also needs `poppler` and `tesseract`. Code search, `scp-incentives` and `scp-budget` need `poppler`. Meeting transcripts need `yt-dlp` for YouTube captions, or `ffmpeg` and `uv` for local Whisper, whose model is a download of about 3 GB.

## Using it with bayou

This plugin works alone. [Bayou Blockade](https://github.com/Lythimus/bayou-blockade-skills) is an optional companion covering Louisiana and federal environmental-justice research. Install both and the `bayou:` skills named in these instructions become available, including:

| Bayou skill | Used for | Without bayou |
|---|---|---|
| `la-public-records-request`, `la-rs-search` | Drafting a request and quoting current Title 44 | Read R.S. 44:1 et seq. at [legis.la.gov](https://legis.la.gov) |
| `parish-council-agendas` | Searching agendas, minutes and legislation | Use [parish Legistar](https://stcharlesgov.legistar.com) directly |
| `parish-assessor-gis` | Parcel, owner and zoning lookups | Use the parish assessor's site |
| `itep-lookup`, `la-bond-dockets` | Incentive and bond records | Use LED FastLane and State Bond Commission agendas |
| `la-legislative-auditor` | Audit reports for the parish, its Industrial Development Board and other local bodies | Use the By Agency tab at [lla.la.gov](https://lla.la.gov/reports/audit-reports) or the parish's audits page, in a browser |
| `eclerks-land-index` | Acts of conveyance and notices of lease for an incentive trace | Use the Clerk of Court's eClerks; you buy any pass |
| `hearing-prep --debrief` | Comparing a meeting transcript with prepared questions | `scp-meeting-record` writes its own record |
| `ldeq-permit-status`, `ldeq-edms-search`, `epa-echo-search`, `epa-rmp-lookup`, `wind-history` and others | A facility's permits, files, compliance, filings and the wind at the time | `scp-facilities` links each agency's own site, and NWS observations for the wind |
| `incident-log` | Logging an odor, flare or release and drafting the complaint for each agency, from the statewide routing reference | `scp-facilities` gives the parish call table and a short draft |
| `model-resolution` | Drafting a non-binding Council resolution and the letter asking a member to sponsor it, and tracking other parishes' resolutions | Ask the Council Secretary for a past resolution as the form |
| `campaign-watch` | Watching state, federal and financing sources (LDEQ, ITEP, bonds, LED, OCM) alongside `scp-watch` | Those sources aren't watched |
| `la-power-map`, `la-legislature`, `community-health-baseline`, `health-damages` | Officials' money and conflicts, state legislators, tract health | Named in each skill; the check is reported as not run |
| `la-coastal-use-permits`, `fema-flood`, `document-ocr` and others | Coastal permits, flood zones, scanned documents | The skill names the source, and says the check was not run |

## Plan documents

`skills/scp-master-drainage-plan/corpus/` holds Markdown conversions of the parish's Master Drainage Plan executive summaries and public-meeting decks, with figure and table images. `skills/scp-comprehensive-plan/corpus/` does the same for the 2030 Comprehensive Plan (2011), its 2022 Update, the 2025 Hazard Mitigation Plan and the converted parts of the 2026 All Hazards Emergency Operations Plan. Together the images make this plugin about 100 MB to install (as of 2026-12-11). They are there because the plan has no maps in data form, so locating a site means reading the drawings.

The source PDFs are not included; the parish publishes them on its website. The Apache license covers this project's own work, and the plan documents remain parish records. Each corpus's `STATUS.md` records what was verified in the conversion and what was not, and `references/adding-documents.md` describes the method.

To check against your own copies of the PDFs and council attachments, set `SCP_CIVICS_DATA` to their folder.

## Parish code

This repository doesn't include the code's text. To use `scp-ordinances`, save a whole-code PDF from [Municode](https://library.municode.com/la/st._charles_parish/codes/code_of_ordinances) in your browser, set `SCP_CIVICS_DATA`, and build a local index:

```
python3 skills/scp-ordinances/scripts/code_search.py build "<pdf>"
```

## Your details

To keep your requester details out of the repository, copy `skills/scp-prr/profile.example.md` elsewhere and set `SCP_CIVICS_PROFILE` to the copy.

One key is optional: a free [Census API key](https://api.census.gov/data/key_signup.html) makes `scp-communities` use api.census.gov. Set `CENSUS_API_KEY` in the environment, or store it with `printf '%s\n' '<key>' | python3 scripts/bayou_creds.py set CENSUS_API_KEY` (the OS keyring where one is set up, otherwise bayou's credentials file in the Claude config folder). Without it the skill uses a keyless endpoint.

## Contributing

See [CLAUDE.md](CLAUDE.md). This repository is public, so nothing specific to a person's own case belongs in it. Run `scripts/check-public.sh` before committing.

## License

Apache-2.0. See [LICENSE](LICENSE).
