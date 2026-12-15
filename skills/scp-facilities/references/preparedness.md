# St. Charles Parish preparedness: plans, warning, evacuation, shelter

What the parish has planned for an emergency, and where each piece is published. Read 2026-12-10 from the parish website (browser; the site refuses scripts), Entergy's Waterford 3 emergency-planning pages and Legistar. Quote dated facts with their date. For what to do *during* an event, start with SKILL.md §1.

## The plans

| Plan | Status | Where |
|---|---|---|
| **All Hazards Emergency Operations Plan** (the parish's EOP) | 2026 edition posted, 231 PDF pp. The file name ("2026 AHP Annex T Remove") says the terrorism annex was removed. The posted promulgation statement (PDF p. 7) is undated and unsigned, and the concurrence page (PDF p. 8) has blank date and signature columns. It says the plan is reviewed annually by the parish Department of Homeland Security and Emergency Preparedness (DHSEP) and every fourth year by GOHSEP. It is not a Council act. The Basic Plan and Annexes C, D, E, H, Q and S are converted in `scp-civics:scp-comprehensive-plan` (`eop.py`; saved 2026-12-11, "Rev 2026.1", 7/28/2026) | [All Hazards Plan page](https://www.stcharlesparish.gov/departments/emergency-preparedness/all-hazards-plan) (serves the PDF directly) |
| **Hazard Mitigation Plan** | "2025 St. Charles Parish Hazard Mitigation Plan", 220 PDF pp., adopted by Council Res. 6848 (2025-0242, 2025-08-18); FEMA-approved 2025-09-10, in effect to 2030-09-09. Converted in `scp-civics:scp-comprehensive-plan` (hazard profiles, critical facilities, mitigation actions through `hmp.py`, and the annual review it promises) | [All-Hazards Mitigation Plan page](https://www.stcharlesparish.gov/departments/emergency-preparedness/all-hazards-mitigation-plan) |
| **Waterford 3 offsite plan** | The state's Louisiana Peacetime Radiological Response Plan has a Waterford 3 attachment, published by LDEQ (revision numbers change; check the [LDEQ radiological emergency pages](https://deq.louisiana.gov) for the current one). The EOP's Annex Q is the parish piece. | LDEQ; EOP Annex Q |
| LEPC hazardous-materials plan | The LEPC page says the LEPC "shall prepare regional hazardous materials emergency plans" reviewed annually. No plan is posted. | Request it: `bayou:la-public-records-request` (Tier II section), or `scp-civics:scp-prr` |
| Other plans (debris, SHIELD, floodplain) | As of 2026-12-13: the Disaster Debris Management Plan (2015, adopted by Ord. 16-9-13) is a Legistar attachment, not converted. The SHIELD coastal restoration plan (2025) is converted in `scp-civics:scp-coastal-zone`. No finished Floodplain Management Plan was found; Res. 6893 (2026-03-02) only recognizes the effort to write one. Details and sources: `scp-civics:scp-government` `references/plans.md` | Legistar 2016-0317 and 2026-0067 |

**EOP annexes** (PDF start pages, read from the 2026 PDF on 2026-12-11). PDF = printed + 6 up to printed 183. Annex T is not in the posted copy, so U to W are PDF = printed - 8. "Converted" means the annex is in `scp-civics:scp-comprehensive-plan` (corpus `scp-all-hazards-eop-2026.md`, `eop.py`):

| Annex | PDF p. | Holds | Converted |
|---|---|---|---|
| Basic Plan | 13 | Industrial obligations in an incident, the four classification levels, protective actions, continuity of government; App. 3 vital/critical facilities | yes |
| C, Warning | 58 | Warning systems and test times; 37 parish sirens with section codes; industrial siren test schedule | yes |
| D, Evacuation | 67 | Who orders it; six industrial planning zones (not mapped in the plan); route map; Waterford 3 pick-up points and reception centers | yes |
| E, Mass Care Shelter | 76 | Shelter roles; points to a shelter list it does not contain | yes |
| F, Nuclear Attack Radiological Protection | 81 | | no |
| G, Law Enforcement | 90 | | no |
| H, Hazardous Materials | 94 | Industry's notification "expectations"; four named planning zones; 31 industrial facilities; highway and railroad map | yes |
| Q, Fixed Nuclear Facility | 155 | Waterford 3, two pages; the state plan carries the detail | yes |
| S, Tropical Storm and Hurricane | 163 | Levee heights, ESF leads, EOC daily schedule, response timeline, surge maps | yes |
| T, Terrorism | (printed 184) | Listed in the table of contents; not in the posted copy | no |

The other annexes are not converted. Their PDF start pages: A Direction and Control 36, B Communications 51, I Fire 101, J Search and Rescue 108, K Damage Assessment 112, L Resource Management 115, M Emergency Public Welfare 123, N Public Information and Education 126, O Health and Medical 131, P Training and Exercises 135, R Public Works and Utilities 157, U Mass Fatalities 190, V Donations 195, W SNS-CRI 200. For these, cite the PDF page and the date read.

## Warning

- **Outdoor sirens:** owned and maintained by Waterford 3, which lets the parish use them for tornado warnings, hurricanes and "any other event that poses an immediate and severe threat". Tested at noon on the first Thursday of each month, for one minute. They may not be heard indoors. Report one that isn't working to the EOC, (985) 783-5050.
- **SCP Alerts:** texts, emails and calls; sign-up linked from the department page.
- **Broadcast:** the parish lists WWL 870 AM, WLMG 101.9 FM, WWL-FM 105.3 FM and 1370 AM; Cox Cable 6 or AT&T U-verse 99, and the New Orleans stations.

## What the parish tells residents to do

The parish's ["What To Do in an Emergency"](https://www.stcharlesparish.gov/departments/emergency-preparedness/what-to-do-in-an-emergency) page is written "specifically" for chemical or radiation incidents. It gives four instructions to expect: **protect your breathing** (cloth over nose and mouth, close windows, car vents to recirculate), **monitor and prepare**, **shelter in place** (fans off, heating and cooling to recirculate or off, stay in until told), and **evacuate**. For evacuation it sends residents to the Waterford 3 brochure for their section, pick-up point and reception center. Quote this page rather than writing new protective-action advice.

## Waterford 3 emergency planning zone

The area within about ten miles of Waterford 3, in Killona (Entergy's 2025 brochure, `WF3-2025.pdf`, file modified 2025-01-29). Entergy no longer mails printed brochures to every home; it posts the brochure online, and says a printed copy is available from the local emergency management office ([brochure page](https://www.entergy.com/nuclear/ep/waterford3/brochure-2), read 2026-12-10).

St. Charles sections on Entergy's [evacuation map page](https://www.entergy.com/nuclear/ep/waterford3/evac-map) (read 2026-12-10). Routes and reception centers change, so give the page and date, not only this table:

| Section | Communities | Reception center |
|---|---|---|
| A1 | Montz | Hammond (Tangipahoa Parish) or Baton Rouge River Center |
| A2 | LaPlace (St. John and St. Charles) | Hammond or Baton Rouge River Center |
| B1 | No population | |
| B2 | Norco, New Sarpy, Good Hope | Pontchartrain Center, Kenner |
| B3 | Destrehan, St. Rose | Pontchartrain Center, Kenner |
| B4 | None listed | Pontchartrain Center, Kenner |
| C1 | Killona | Lafourche Parish AgCenter, Raceland |
| C2 | Lucy (St. John and St. Charles) | Lafourche Parish AgCenter, Raceland |
| D1 | Taft | Alario Center, Westwego |
| D2 | Hahnville | Alario Center, Westwego |
| D3 | Luling, Boutte, Mimosa Park | Alario Center, Westwego |
| D4 | Paradis | Lafourche Parish AgCenter, Raceland |

- **Schools:** Entergy's [schools page](https://www.entergy.com/nuclear/ep/waterford3/schools) assigns each school to a reception center. Students are taken there, and parents meet them there.
- **People who need transport or help:** Entergy's [transport page](https://www.entergy.com/nuclear/ep/waterford3/transport) offers an online form and a mail-in form, and a phone number given by radio during an event. The parish runs its own special-needs registration (next section). Describe the routes; never collect or record anyone's registration details.
- Plant questions: the NRC's lines are in `references/reporting-routes.md`.

## Shelter, evacuation and special needs

- **Hurricanes:** the parish's [Hurricane Preparedness section](https://www.stcharlesparish.gov/government/special-sections/hurricane-preparedness) holds the parish hurricane guide and sandbag locations. Shelter sectors, evacuation routes, levee heights and the parish's hurricane timeline are in EOP Annex S (converted in `scp-civics:scp-comprehensive-plan`). Shelters open by event, so point to SCP Alerts and the EOC rather than quoting a shelter list.
- **Special needs:** the parish's [Emergency Preparedness Special Needs page](https://www.stcharlesparish.gov/departments/emergency-preparedness/emergency-preparedness-special-needs) takes a web form, or a printed card mailed to the department (P.O. Box 302, Hahnville, LA 70057), for anyone who would need help in an evacuation. Questions go to (985) 783-5050.

## Committees and industry

- **LEPC:** described on the [LEPC page](https://www.stcharlesparish.gov/departments/emergency-preparedness/local-emergency-planning-committee). It meets quarterly: 2026 dates were January 15, April 16, July 16 and October 15. The page gives no time or place, and the LEPC is not a Legistar body. Ask the EOC how to attend. Tier II and LEPC-plan requests: SKILL.md §4.
- **Industrial Mutual Aid Group:** the parish keeps an Industrial Mutual Aid equipment list with industry, through the EOC ([page](https://www.stcharlesparish.gov/departments/emergency-preparedness/industrial-mutual-aid)). The list isn't posted.
- **Accreditation:** the department page names EMAP (Emergency Management Accreditation Program) and StormReady as partners, and calls its EOC "the only 24/7 Emergency Operations Center in the state of Louisiana". That is the parish's own claim.

## Not established (2026-12-11)

- Shelter locations and capacity for a chemical or industrial event, as opposed to a hurricane. EOP Annex E refers to a shelter list in an "Annex E Appendix 2" that the posted plan does not contain (PDF p. 79).
- Whether the parish's special-needs list and Entergy's reply-card list are the same list.
- Who in the parish decides on shelter-in-place against evacuation for an industrial release, and on what data. The 2026 EOP says protective actions follow the classification level, at Alert or higher, ordered by the Parish President's office through DHSEP (PDF p. 17). An evacuation with little warning is implemented by the on-scene Incident Commander (p. 67). For a nuclear event, actions follow the facility's recommendation and LDEQ's input (p. 155). The data DHSEP uses and the zone maps are in its Standard Operating Procedures, which are not posted; ask for them through `scp-civics:scp-prr`.
- The EOP's promulgation date. The posted copy is unsigned, so ask DHSEP or request the signed copy.
