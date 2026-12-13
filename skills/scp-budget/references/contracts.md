# Contracts and procurement: who the parish, Sheriff and School Board pay, and under what approval

Read with `scp-budget` SKILL.md §7. This is research, not legal advice. A gap between a record and a statute is a question for the body's attorney or Finance, never a finding. Don't call a particular contract "void", "illegal" or "rigged". R.S. 38:2220 uses the words "null and void". Quote them only as the statute's wording, with the citation, and describe the remedy as a suit for an injunction or for nullity, which only a court decides.

## Law, as read on legis.la.gov on 2026-12-10

Statute text changes. Reread a section before quoting it, with `bayou:la-rs-search` or, without bayou, the title and section at https://legis.la.gov/legis/LawSearch.aspx.

| Rule | Citation | What it says |
|---|---|---|
| Who it binds | R.S. 38:2211(A)(12) | "Public entity" includes any political subdivision, "public school board", and "any public officer". So the parish, the School Board and the Sheriff are each bound, each through its own approval route |
| Public works over the limit | 38:2212(A)(1)(a) | Advertised and let to the "lowest responsible and responsive bidder" |
| Contract limit | 38:2212(C)(1) | $250,000 per project, adjusted for inflation by Facility Planning and Control from 2/1/2025 and published in the January Louisiana Register. **$260,000 from 2/1/2026**, per the Legislative Auditor's Public Bid Law flow chart (rev. 08/2026). The Register notice itself was not read |
| Under the limit | 38:2212(N) | The entity may use its own employees, among other options |
| Change orders | 38:2212(M) | (2) in writing and signed; (3) paid within 60 days of approval of the payment application; (4) a change order **outside the scope** and over the limit must be bid; (5)(a) a negotiated change order must be "fully documented and itemized as to costs", listing materials, equipment, labor, taxes, insurance, benefits, profit and overhead |
| Emergencies | 38:2212(P) | A public emergency certified by the entity, with notice published in its official journal. An extreme public emergency declared by the parish president and published within 10 days or as soon as practicable |
| Materials and supplies | 38:2212.1(A)(1) | Over $60,000: advertised and bid. $30,000 to $60,000: at least three quotes, with written confirmation and reasons for rejecting lower quotes kept in the purchase file. (E) GSA schedules and (F) cooperative purchasing under R.S. 39:1701 et seq. are alternatives |
| Opening and rejection | 38:2214 | Bids opened in public. All bids may be rejected for just cause, of which the section lists five |
| Time to award | 38:2215(A)(1), (B) | Award or reject all bids within 45 calendar days of the opening. The entity and the low bidder may extend this by mutual written consent, 30 days at a time. Execute the contract within 60 days of the award |
| Written contract, bond and recording | 38:2241(A) | A contract over $5,000 must be in writing. Over $25,000, a payment bond of at least 50% of the price, recorded with the contract at the recorder of mortgages within 30 days of the work starting |
| Recorded acceptance | 38:2241.1 | Acceptance recorded within 30 days of completion or substantial completion. (D): failure is subject to mandamus |
| Remedies | 38:2220 | (A) a contract "contrary to the provisions of this Part shall be null and void". (B) the district attorney, the attorney general "or any interested party" may sue: summary proceeding to enjoin an award, ordinary proceeding to nullify a contract. (C) a civil penalty of up to $50,000 per offending member, only in a suit by the DA or AG |
| Expedited trial | 38:2215(A)(2) | An injunction or mandamus suit by an interested party or bidder gets a trial within 30 days |
| Telecom and data processing | 38:2234–2237 | An RFP route (38:2237) for political subdivisions, with lease-purchase specifications and a non-appropriation clause |
| Cooperative purchasing | R.S. 39:1702 | Purchases through another entity's contract |

R.S. 38:2310 is for state agencies only. Don't apply it to the parish.

**Leases.** The Legislative Auditor's Public Lease Law FAQ (rev. 08/2026, p. 4) cites AG Op. 00-0433, which was not opened. A "pure lease" of equipment need not be bid, but a lease with an option to buy "is potentially a purchase" under bid law. The same page covers non-appropriation clauses, the bar on anti-substitution and penalty clauses (AG 02-0165 and 09-0003), Bond Commission approval under R.S. 39:1410.60, and the Local Government Equipment-Lease-Purchase Act, R.S. 38:2319–2319.10.

**Professional services.** Engineering and design contracts don't come through 38:2212 or 2212.1, which cover public works and materials. How the parish selects engineers is not established. Code Sec. 2-13 sets only a professional liability insurance requirement for consulting engineering over $10,000.

## Who approves, by body

| Body | Approval | Where the record is |
|---|---|---|
| Parish government | Council ordinance or resolution. Charter Art. IV §A requires an ordinance to appropriate money, incur debt, convey or lease property, or acquire real property. §H allows a resolution to authorize signing a contract "previously approved". No general contract-approval rule was found in the Charter or Code | Legistar: bid openings and contract matters (below) |
| Sheriff | The Sheriff, as a public officer, approves the office's contracts. No Council vote | Not on Legistar. Use the Sheriff's audit (its procedures and findings) and a request through `scp-civics:scp-prr` |
| School Board | Board vote at its own meetings | Not on parish Legistar. Use the School Board's audit and ACFR and its own meeting records (not checked here), or `scp-civics:scp-prr` |

Charter Art. VII §B(2) requires disclosure of a financial interest in a parish contract and makes such a contract voidable. Read the section before relying on it. Code Sec. 2-24(b)(5) gives Engineering oversight of public bidding.

## Parish record map

| Record | Where | What it shows |
|---|---|---|
| Bid opening | Legistar body 191, "SCP Bids", from 2025-12-09. `bids` lists them | Date, project or bid number, and who collected the bids: "Council" for public works with a project number, "Procurement" for numbered materials bids. Recent openings often omit it, and `bids` then labels its guess "(inferred)". No bidders or prices |
| Contract matter | Legistar Council matters, titles back to 1999. `contracts` groups them by project | Kind (construction, professional services, change order, cooperative endeavor, intergovernmental, lease, bid-law certificate), vendor and amount from the title, and the adoption date (MatterPassedDate) |
| Bid tab and recommendation | Contract matter attachment | Bidders and prices, and the engineer's recommendation |
| Notice of intent to award | Attachment, often dated in its file name | The date the parish said it would award. `contracts` counts days from the opening |
| 10-day documents, corporate resolution, insurance certificate | Attachments | The low bidder's post-bid submittals |
| Contract (Section 00500), signed final ordinance or resolution with contract | Attachments | The executed contract |
| Change orders, amendments, GMP, task orders | Separate matters, each with attachments | `contracts` nets change orders against the first construction amount |
| Extension letters | Attachments | A 38:2215 extension by mutual consent, when present |
| Recordation documents | Attachments, when posted | The contract and bond as recorded |
| Certificate of compliance with bid law | Matters titled "certifying compliance with R.S. 38:2211", often from the Grants Office | A certificate a grantor requires, not a finding by anyone else |
| Bid advertisements | Herald Guide legal notices (`scp-civics:scp-land-use-process` OCR), and the parish's Procurement "Bids and Proposals" page. Search snippets said electronic bidding through Central Bidding became mandatory on 2026-06-01, which was not confirmed on the page | Advertisement dates and specifications |
| Recorded contract, bond and acceptance | St. Charles Parish Clerk of Court, mortgage records | Whether 38:2241 and 2241.1 recordings exist and when. `bayou:eclerks-land-index` finds the acts by contractor name and document type; reading the acts needs a paid subscription. Without bayou, ask the Clerk's office or send `scp-civics:scp-prr` to the Clerk |
| Quotes, purchase files, itemized change-order costs, award correspondence | Finance / Purchasing and Public Works | Not posted. Request through `scp-civics:scp-prr` |
| Audit procedures and findings | Each body's audit, via `bayou:la-legislative-auditor` or LLA's site (SKILL.md §4) | Any bid-law or procurement finding, quoted from the Schedule of Findings |

Code Sec. 2-2 sets copies of bid results at $0.50 a page.

## Running the checks

```bash
BU="${CLAUDE_PLUGIN_ROOT}/skills/scp-budget/scripts/budget.py"
python3 "$BU" bids --since 2026-01-01 --term drainage
python3 "$BU" contracts --project P210704                    # one project: opening, every matter, attachments by kind
python3 "$BU" contracts --vendor "Kass|Otwell" --since 2024-01-01
python3 "$BU" contracts --kind "change order" --since 2025-01-01
python3 "$BU" contracts --project P210704 --dir <folder> --match "bid tab|notice of intent|change order"   # saves those files with text
```

Exit codes as in SKILL.md. Project numbers compare without spaces or hyphens, but a phase suffix such as P210704-A is a separate project. A matter that names no project number only shows under `--vendor` or `--term`.

What each line supports, and what it doesn't:

1. **Days from opening to the notice of intent and to the Council's action.** Which act counts as the "award" in 38:2215(A)(1) is not settled here: the notice of intent, the ordinance or resolution, or the signing. A count over 45 days is a question. Look first for an extension attachment, and remember the 30-day extensions by mutual written consent. Bid openings exist on Legistar only from 2025-12-09, so older contracts have no opening date there. Get it from the bid tab.
2. **Change orders against the contract.** The net and the percentage are arithmetic on titles. Whether a change order is outside the scope, which is what triggers 38:2212(M)(4), can't be read from a title. Request the change order with its cost itemization under (M)(5)(a).
3. **Files present or missing.** A missing attachment means not posted on Legistar, not that the record doesn't exist.
4. **Recording.** Check the Clerk's records for the contract and bond (within 30 days of work starting) and the acceptance (within 30 days of substantial completion). The start and completion dates come from Public Works or the project file, not Legistar.
5. **Procurement bids** (bid numbers without a project number) don't join to Council matters, since purchases under the materials thresholds may never reach the Council. Request the purchase file.

The P210704 and P220202 runs on 2026-12-10 showed the opening joined to the matter, a notice of intent dated two days after the opening, and the day count to adoption. Treat them as examples of output, not of any finding.

## The enforcement route, in general

For a user asking what can be done:

- **Before award:** an "interested party" may seek an injunction by summary proceeding (38:2220(B)), with a trial within 30 days (38:2215(A)(2)). "Interested party" is not defined in the sections read. Who has standing is for counsel.
- **After the contract is signed:** a suit by ordinary proceeding to nullify it (38:2220(B)). The civil penalty in (C) is available only in suits brought by the DA or the AG.
- **Recorded acceptance:** mandamus (38:2241.1(D)).
- **Without suing:** ask the DA (29th Judicial District) or the Attorney General to look at it, raise it in public comment at the Council meeting where the matter is heard (`scp-civics:scp-watch` follows the agenda), or ask the auditor named on the body's audit.

This skill drafts none of these filings. Draft records requests with `scp-civics:scp-prr`. For anything filed in court, the user needs a lawyer.

## Not established, as of 2026-12-10

- How the parish selects engineers and other professional services, and whether it has a written purchasing policy. None was found in the Code.
- The January 2026 Louisiana Register notice of the $260,000 limit.
- Whether every Council construction contract is preceded by an opening in body 191, and where pre-December 2025 openings were recorded.
- The Sheriff's and School Board's contract approval practice. Keep the method general, and get their records by request.
