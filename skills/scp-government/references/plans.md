# Adopted parish plans

Which plans St. Charles Parish has adopted, by what act, and where each is posted. Built 2026-12-10 from Legistar matter titles (API search for "adopt" with "Plan" and for each plan's name) and the parish website. A title shows that an act passed, not what it adopted. Read the plan before citing it.

Ordinances (Ord. yy-m-n) and resolutions (Res. nnnn) are Council acts. Legistar's API doesn't hold Planning & Zoning Commission resolutions, so a plan adopted only by the Commission won't show here. Whether a plan "governs" a decision depends on the code section that refers to it. Only the Comprehensive Plan has one (App. A Sec. XV.D.1 and XV.E.1, through `scp-civics:scp-comprehensive-plan`).

## Land use and development

| Plan | Adopting act (Legistar file, date) | Where it is | In this plugin |
|---|---|---|---|
| St. Charles 2030 Comprehensive Plan | Ord. 11-6-11 (2011-0212, 2011-06-20; status "AMENDED"); vision statement Res. 5692 (2009) | [Comprehensive Plan page](https://www.stcharlesparish.gov/departments/planning-and-zoning/comprehensive-plan) | `scp-comprehensive-plan` corpus |
| Future Land Use Map update | Ord. 16-9-16 (2016-0323, 2016-09-19) | Superseded by the 2022 Update's map | Named in `scp-comprehensive-plan` |
| 2030 Comprehensive Plan 10-year Update | P&Z Res. 2022-1, supported by Council Res. 6688 (2023-0056, 2023-03-13) | Comprehensive Plan page | `scp-comprehensive-plan` corpus |
| Future Land Use Map, GIS layer | The layer was redrawn after seven rezoning ordinances (23-8-1, 23-8-5, 24-3-3, 24-7-10, 24-10-1, 25-3-1, 15-3-5 as of 2026-12-10). None of their titles names the map, and no Commission map resolution for them was found or checked. | Parish GIS layer FLUM_2023 | `scp-comprehensive-plan` `flum.py amendments` |
| Paul Maillard Road (LA 52) Revitalization Plan | Ord. 14-12-7 (2014-0355, 2014-12-01); Paul Maillard Road Overlay Zone Ord. 15-12-18 (App. A Sec. VI.K) | Comprehensive Plan page | Not converted |
| Comprehensive Pedestrian & Bicycle Master Plan, with appendices | Ord. 19-2-9 (2019-0027, 2019-02-18) | Comprehensive Plan page | Not converted |
| Highway 90 Corridor Overlay Zone (a zoning text amendment, not a plan) | Ord. 24-8-2 (2024-0214, 2024-08-05), adding the COZ to App. A Sec. VI with site-plan and sign rules | Code of ordinances | `scp-ordinances` |
| Master Drainage Plan | See that skill | | `scp-master-drainage-plan` |

## Hazards, flooding and emergencies

| Plan | Adopting act | Where it is | In this plugin |
|---|---|---|---|
| Hazard Mitigation Plan (FEMA-approved plans are a condition of hazard mitigation grants) | Res. 5727 (2010-0085, 2010-03-01); Res. 6130 (2014-0438, 2015-01-12); Res. 6493 (2020-0113, 2020-05-04); **Res. 6848 (2025-0242, 2025-08-18)**, the current one | [All-Hazards Mitigation Plan page](https://www.stcharlesparish.gov/departments/emergency-preparedness/all-hazards-mitigation-plan) serves the "2025 St. Charles Parish Hazard Mitigation Plan" (220 PDF pp., prepared by LSU's Stephenson Disaster Management Institute). The Legistar attachment to 2025-0242 ("St. Charles HM Plan Final", 221 PDF pp.) adds the FEMA approval of 2025-09-10, in effect to 2030-09-09 | Converted: `scp-comprehensive-plan` corpus, with `scripts/hmp.py` for its 138 mitigation actions |
| All Hazards Emergency Operations Plan | Not a Council act: the parish president promulgates it. A 2014 revision was presented to the Council (2014-0106, filed) | [All Hazards Plan page](https://www.stcharlesparish.gov/departments/emergency-preparedness/all-hazards-plan) serves a 2026 edition (231 PDF pp.) whose file name says Annex T (terrorism) was removed | Basic Plan and Annexes C, D, E, H, Q, S converted in `scp-civics:scp-comprehensive-plan` (`eop.py`); annex list in `scp-facilities` `references/preparedness.md` |
| Disaster Debris Management Plan | Ord. 16-9-13 (2016-0317, 2016-09-19) | Not located on the website | Not converted |
| SHIELD Plan ("Stabilizing Habitats through Infrastructure, Ecology, and Land Defense") | Res. 6892 (2026-0067, 2026-03-02) | Not located on the website as of 2026-12-10 | Not read |
| Floodplain Management Plan, "led by the Planning and Zoning Department" | Res. 6893 (2026-0068, 2026-03-02); the resolution "recognizes" it | [Floodplain Management page](https://www.stcharlesparish.gov/departments/planning-and-zoning/floodplain-management) covers the program; the plan itself was not located | Not read |

## Parks, grants and administration

| Plan | Adopting act | Notes |
|---|---|---|
| Department of Parks and Recreation Master Plan | Ord. 13-6-2 (2013-0197, 2013-06-03) | A contract to update "the Parish's 2012 Parks and Recreation Master Plan" was approved in 2020 (2020-0124). No adoption of an update was found. |
| 2002 Strategic Plan, SCOPE (St. Charles Overall Planning Effort) | Res. 5010 (2002-0089) | Historical |
| Grant-program plans: CDBG Citizen Participation Plans, Residential Antidisplacement and Relocation Assistance Plans, Section 3 Plan, Language Access Plan for Limited English Proficiency Persons (Res. 6621, 2022, all federal grant programs) | Resolutions renewed with each grant cycle | Search Legistar titles for the plan's name. They show what the parish promised to do when spending federal money, which can matter for notice and language access |

## Finding a plan not listed

1. Search Legistar titles for the plan's name and for "adopt" (`scp-civics:scp-decisions` `search --term`, or the [Legistar site](https://stcharlesgov.legistar.com/Legislation.aspx)). Send a named User-Agent if you script it.
2. Check the department's page on the parish website (a browser is needed: the site refuses scripts).
3. Commission-only adoptions are in Commission minutes (`scp-civics:scp-meeting-record` `documents`).
4. If a plan is adopted but not posted, request it (`scp-civics:scp-prr`).
