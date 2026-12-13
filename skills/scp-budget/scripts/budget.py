#!/usr/bin/env python3
"""Find a St. Charles Parish budget year's records on Legistar and search budget documents by page.

  budget.py cycle --year YYYY [--dir DIR] [--match REGEX]
  budget.py millage --tax-year YYYY [--line REGEX] [--dir DIR]
  budget.py search "<regex>" --dir DIR [--context N]
  budget.py contracts [--project P220202] [--vendor REGEX] [--term REGEX] [--kind KIND] [--since YYYY-MM-DD]
                      [--files] [--dir DIR --match REGEX]
  budget.py bids [--since YYYY-MM-DD] [--term REGEX]
  budget.py stats (--pdf PDF | --url URL) [--table NAME] [--dir DIR] [--max-lines N]
  budget.py ltc --pdf PDF [--parish "ST. CHARLES"] [--line REGEX]

Downloads go in the user's project folder, never in the plugin. Standard library plus poppler.
Exit codes: 0 found, 1 the source answered and nothing matched, 2 the source could not be read.
"""
import argparse, datetime, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scp-meeting-record" / "scripts"))
import meeting_record as mr  # noqa: E402

# The API's MatterAttachmentHyperlink points at a /snohomish/ path that returns 404.
ATTACH = "https://stcharlesgov.legistar1.com/stcharlesgov/attachments/"
GATEWAY = "https://stcharlesgov.legistar.com/gateway.aspx?M=L&ID={}"
TITLE_TERMS = ["Consolidated Operating and Capital Budget", "levying and imposing", "Capital Program Budget",
               "Capital Improvements Budget"]
ROLES = ["adoption", "amendment", "millage levy", "capital program"]
SCAN_WORDS_PER_PAGE = 20  # below this a PDF is treated as a scan with no usable text layer


def attachment_url(a):
    return ATTACH + a["MatterAttachmentFileName"] if a.get("MatterAttachmentFileName") else a["MatterAttachmentHyperlink"]


def role(matter, year):
    """How a matter bears on budget year `year`, or None. A levy on one tax roll funds the next budget year."""
    title = mr.squash(matter.get("MatterTitle"))
    intro = (matter.get("MatterIntroDate") or "")[:4]
    if re.search(rf"appropriation of Funds.*Fiscal Year {year}\b", title, re.I):
        return "adoption"
    if re.search(rf"amend the {year} Consolidated Operating and Capital Budget", title, re.I):
        return "amendment"
    if re.search(r"levying and imposing", title, re.I) and "in excess of" not in title and intro == str(year - 1):
        return "millage levy"
    span = re.search(r"Capital (?:Program|Improvements) Budget.*?fiscal year (\d{4}) through (\d{4})", title, re.I)
    if span and int(span.group(1)) <= year <= int(span.group(2)):
        return "capital program"
    return None


def budget_matters():
    clause = " or ".join(f"substringof('{t}',MatterTitle)" for t in TITLE_TERMS)
    return mr.legistar("/matters", **{"$filter": clause, "$orderby": "MatterIntroDate desc"})


def read_source(call):
    """Exit 2 on a network failure, so a failed lookup is never reported as an empty result."""
    try:
        return call()
    except Exception as e:
        sys.exit(print(f"NOT CHECKED: Legistar could not be read ({e}).", file=sys.stderr) or 2)


def cmd_cycle(a):
    if a.dir:
        mr.check_output(a.dir)
    rows = [(role(m, a.year), m) for m in read_source(budget_matters)]
    rows = [(r, m) for r, m in rows if r]
    if not rows:
        print(f"No matter titles found for budget year {a.year}. This searches titles only.")
        return 1
    for name in ROLES:
        group = sorted((m for r, m in rows if r == name), key=lambda m: m.get("MatterIntroDate") or "")
        print(f"## {name}: {len(group)}")
        for m in group:
            print(f"- {m['MatterFile']} {(m.get('MatterIntroDate') or '')[:10]} {m['MatterStatusName']}, "
                  f"no. {m.get('MatterEnactmentNumber') or 'none'}: {mr.squash(m['MatterTitle'])[:170]}\n"
                  f"  {GATEWAY.format(m['MatterId'])}")
            for att in read_source(lambda: mr.legistar(f"/matters/{m['MatterId']}/attachments")):
                show(att, m, a)
        print()
    print("Titles only: a budget action under another title won't appear. Enacted status can be a placeholder, "
          "so check the enactment number.")
    if not a.dir:
        # Without this, a reader fetches the links by hand, and the attachment host refuses bare clients.
        print(f"To save these PDFs with their text for `search`, rerun with --dir <folder> "
              f"--match \"adopted|proposed budget|amendments\".")
    return 0


def show(att, matter, a):
    name, url = mr.squash(att["MatterAttachmentName"]), attachment_url(att)
    if not a.dir or (a.match and not re.search(a.match, name, re.I)):
        print(f"    {name}: {url}")
    elif not url.lower().endswith(".pdf"):
        print(f"    {name}: {url} (not a PDF, not saved)")
    else:
        pdf, words = mr.save_document(f"{matter['MatterFile']}_{name}", url, a.dir)
        print(f"    {name}: {pdf} ({scan_note(pdf, words)})")


def scan_note(pdf, words):
    result = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    pages = re.search(r"Pages:\s+(\d+)", result)
    count = int(pages.group(1)) if pages else 1
    return f"{count} pp., {words} words" + (", scan: run OCR before searching" if words < count * SCAN_WORDS_PER_PAGE else "")


def parse_schedule(text):
    """(years, {line label: {year: rate}}) from the Finance schedule's first table.

    Cells are matched to header columns by their right edge, because a line started in a later
    year leaves its early cells blank and a line's change-from-prior-year column has no year.
    """
    # Only the first page holding the header counts: later pages are revenue tables with other columns.
    page = next((x for x in text.split("\f") if re.search(r"(?:\b20\d\d\b.*){5}", x)), None)
    if page is None:
        return [], {}
    lines = page.splitlines()
    head = next(i for i, x in enumerate(lines) if len(re.findall(r"\b20\d\d\b", x)) >= 5)
    columns = [(int(m.group()), m.end()) for m in re.finditer(r"\b20\d\d\b", lines[head])]
    while len(columns) > 1 and columns[-1][0] <= columns[-2][0]:
        columns.pop()
    last_edge = columns[-1][1]
    rows = {}
    for line in lines[head + 1:]:
        cells = list(re.finditer(r"\(?-?\d+\.\d+\)?", line))
        if not cells:
            continue
        label = mr.squash(line[:cells[0].start()])
        row = {}
        for cell in cells:
            if cell.end() > last_edge + 3:
                continue
            year = min(columns, key=lambda c: abs(c[1] - cell.end()))[0]
            row[year] = cell.group()
        key, n = label, 2
        # The schedule prints two lines both named "Council on Aging".
        while key in rows:
            key, n = f"{label} ({n})", n + 1
        rows[key] = row
    return [c[0] for c in columns], rows


def cmd_millage(a):
    if a.dir:
        mr.check_output(a.dir)
    levies = [m for m in read_source(budget_matters) if role(m, a.tax_year + 1) == "millage levy"]
    if not levies:
        print(f"No levy ordinance title found for tax year {a.tax_year}.")
        return 1
    m = levies[0]
    atts = read_source(lambda: mr.legistar(f"/matters/{m['MatterId']}/attachments"))
    schedule = next((x for x in atts if re.search(r"ADVAL", x["MatterAttachmentName"], re.I)), None)
    print(f"Levy: {m['MatterFile']}, no. {m.get('MatterEnactmentNumber') or 'none'}, {GATEWAY.format(m['MatterId'])}")
    if not schedule:
        print("No attachment named ADVAL. Read the matter's files:")
        for att in atts:
            print(f"  {mr.squash(att['MatterAttachmentName'])}: {attachment_url(att)}")
        return 1
    url = attachment_url(schedule)
    with tempfile.TemporaryDirectory() as tmp:
        try:
            pdf, _ = mr.save_document(f"{m['MatterFile']}_{schedule['MatterAttachmentName']}", url, a.dir or tmp)
        except Exception as e:
            print(f"NOT CHECKED: the schedule could not be read ({e}): {url}", file=sys.stderr)
            return 2
        sidecar = pdf.with_suffix(".txt")
        text = sidecar.read_text(errors="ignore") if sidecar.exists() else ""
    years, rows = parse_schedule(text)
    print(f"Schedule: {mr.squash(schedule['MatterAttachmentName'])}: {url}")
    if a.tax_year not in years:
        print(f"Couldn't read a {a.tax_year} column (columns read: {years}). Read the file by hand.")
        return 1
    show_years = [y for y in years if y >= a.tax_year - 2 and y <= a.tax_year]
    print(f"Tax roll {a.tax_year}, collected in {a.tax_year + 1}. Council-levied lines only; other bodies set their own.\n")
    print(f"{'Line':<40}" + "".join(f"{y:>8}" for y in show_years))
    found = 0
    for label, row in rows.items():
        if a.line and not re.search(a.line, label, re.I):
            continue
        found += 1
        print(f"{label[:39]:<40}" + "".join(f"{row.get(y, ''):>8}" for y in show_years))
    if not found:
        print(f"No line matches {a.line!r}. Lines: {'; '.join(rows)}")
        return 1
    print("\nRead from the PDF's text layer. Check a figure on the page image before quoting it.")
    return 0


def search_pages(text, pattern, context=0):
    """Yield (pdf page, [lines]) for each match. pdftotext separates pages with form feeds."""
    for number, page in enumerate(text.split("\f"), 1):
        lines = page.splitlines()
        last = -1
        for i, line in enumerate(lines):
            if pattern.search(line) and i > last:
                last = i + context
                yield number, [mr.squash(x) for x in lines[max(0, i - context):i + context + 1] if x.strip()]


def cmd_search(a):
    folder = Path(a.dir)
    pdfs = sorted(folder.glob("*.pdf"))
    if not pdfs:
        print(f"NOT CHECKED: no PDFs in {folder}.", file=sys.stderr)
        return 2
    try:
        pattern = re.compile(a.pattern, re.I)
    except re.error:
        pattern = re.compile(re.escape(a.pattern), re.I)
    hits, skipped = 0, []
    for pdf in pdfs:
        txt = pdf.with_suffix(".txt")
        if not txt.exists():
            subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
        text = txt.read_text(errors="ignore") if txt.exists() else ""
        pages = text.count("\f") or 1
        if len(text.split()) < pages * SCAN_WORDS_PER_PAGE:
            skipped.append(pdf.name)
            continue
        for page, lines in search_pages(text, pattern, a.context):
            hits += 1
            print(f"{pdf.name}, PDF p. {page}:")
            for line in lines:
                print(f"    {line[:190]}")
    print(f"\n{hits} match(es) in {len(pdfs) - len(skipped)} PDF(s).")
    if skipped:
        print(f"NOT SEARCHED, little or no text layer: {', '.join(skipped)}. Run OCR, then search again.")
    return 0 if hits else 1


# ---------------------------------------------------------------- contracts and bid openings

BIDS_BODY = 191  # "SCP Bids": bid-opening events, first one 2025-12-09
BIDS_START = "2025-12-09"
CONTRACT_TERMS = ["Contract with", "Professional Services Agreement", "Change Order", "Construction Manager at Risk",
                  "Cooperative Endeavor", "Intergovernmental Agreement", "Lease Agreement", "bidding procedures",
                  "Amendment No."]
# First match wins, so change orders and amendments are classed before the contract they change.
KINDS = [
    ("change order", r"\bChange Order\b"),
    ("professional services", r"Professional Services Agreement|engineering services|consulting (?:work|services)"),
    ("construction contract", r"\bContract with\b|Construction Manager at Risk|\bCMAR\b"),
    ("cooperative endeavor", r"Cooperative Endeavor"),
    ("intergovernmental", r"Intergovernmental Agreement"),
    ("lease", r"\bLease Agreement\b"),
    ("bid-law certificate", r"complied with the bidding procedures"),
]
# Titles that carry a contract word but aren't contracts: budget amendments, ballot items.
NOT_CONTRACT = re.compile(r"Consolidated Operating and Capital Budget|Constitutional Amendment|Proclamation", re.I)
PROJECT = re.compile(r"Project No\.?\s*:?\s*([A-Z]{1,6}[ -]?\d[\w-]*)", re.I)
FILE_KINDS = [
    ("bid tab", r"bid (?:recommendation|tab|summary)|tabulation"),
    ("notice of intent", r"notice of intent"),
    ("10-day documents", r"10 day documents"),
    ("recordation", r"recordation|notice of contract"),
    ("extension", r"extension"),
    ("bid-law certificate", r"compliance with public bid law"),
    ("signed final", r"final (?:ord|reso)"),
    ("change order", r"change order"),
    ("amendment", r"\bamendment\b|GMP"),
    ("rate sheet", r"rate (?:sheet|schedule)|fee schedule"),
    ("addendum", r"addendum"),
    ("corporate resolution", r"corporate resolution|resolution of board"),
    ("insurance", r"certificate of insurance|\bCOI\b"),
    ("contract", r"contract 0500|00500|contract book|\bcontract\b|agreement|professional services"),
    ("proposed or postponed", r"proposed|postponed"),
    ("correspondence", r"correspondence"),
]


def norm_project(text):
    return re.sub(r"[\s-]", "", text.upper()) if text else None


def matter_kind(title):
    if NOT_CONTRACT.search(title):
        return None
    return next((name for name, rx in KINDS if re.search(rx, title, re.I)), None)


def parse_title(title):
    """Kind, project number, vendor and amount from a contract matter's title. Fields can be None."""
    title = mr.squash(title)
    kind = matter_kind(title)
    project = PROJECT.search(title)
    change = re.search(r"(increase|decrease) the contract amount by \$([\d,]+(?:\.\d\d)?)", title, re.I)
    amount, ceiling = None, False
    if change:
        amount = float(change.group(2).replace(",", "")) * (-1 if change.group(1).lower() == "decrease" else 1)
    else:
        money = re.search(r"(not to exceed\s+)?\$([\d,]+(?:\.\d\d)?)", title, re.I)
        if money:
            amount, ceiling = float(money.group(2).replace(",", "")), bool(money.group(1))
    vendor = re.search(r"(?:Contract|Agreement)(?: \(Contract\))?,? with (?:the )?(.+?)(?:,? (?:to|for|in the amount|regarding)\b|\.$)",
                       title, re.I)
    return {"kind": kind, "project": norm_project(project.group(1)) if project else None,
            "project_text": project.group(1) if project else None,
            "vendor": vendor.group(1).strip(" ,") if vendor else None, "amount": amount, "ceiling": ceiling,
            "time_only": bool(kind == "change order" and change is None and re.search(r"contract time", title, re.I)),
            "amendment": bool(re.search(r"\bAmendment No\.", title, re.I))}


def file_kind(name):
    return next((k for k, rx in FILE_KINDS if re.search(rx, name, re.I)), None)


def intent_date(name):
    """A notice of intent's date when the file name carries one, as in '2026.10.23 - Notice of Intent'."""
    m = re.search(r"(20\d\d)[.-](\d\d)[.-](\d\d)", name)
    if m and re.search(r"notice of intent", name, re.I):
        return datetime.date(*map(int, m.groups()))
    return None


def day(text):
    return datetime.date.fromisoformat(text[:10]) if text else None


def paged(path, filt, orderby):
    rows, skip = [], 0
    while True:
        page = mr.legistar(path, **{"$filter": filt, "$orderby": orderby, "$top": "1000", "$skip": str(skip)})
        rows += page
        if len(page) < 1000:
            return rows
        skip += 1000


def contract_matters(since):
    clause = " or ".join(f"substringof('{t}',MatterTitle)" for t in CONTRACT_TERMS)
    rows = paged("/matters", f"({clause}) and MatterIntroDate ge datetime'{since}'", "MatterIntroDate")
    out = []
    for m in rows:
        info = parse_title(m.get("MatterTitle"))
        if info["kind"]:
            out.append((m, info))
    return out


def bid_route(comment):
    """Who collected the bids at an opening: the Council's office or Procurement."""
    # Openings from mid-2026 on often drop the "(Council Collecting...)" note. In every opening
    # that does state it, Council openings carry a project number and Procurement ones a bid
    # number, so the shape is a fair guess, but it is labelled as a guess.
    if re.search(r"\bCouncil\b", comment):
        return "Council"
    if re.search(r"Procurement", comment):
        return "Procurement"
    if re.search(r"Project No", comment, re.I):
        return "Council (inferred)"
    if re.search(r"\b(?:Re-?)?Bid\s*#", comment, re.I):
        return "Procurement (inferred)"
    return "not stated"


def bid_openings(since):
    events = paged("/events", f"EventBodyId eq {BIDS_BODY} and EventDate ge datetime'{since}'", "EventDate")
    out = []
    for e in events:
        comment = mr.squash(e.get("EventComment"))
        project = PROJECT.search(comment)
        route = bid_route(comment)
        out.append({"id": e["EventId"], "date": day(e["EventDate"]), "comment": comment, "route": route,
                    "project": norm_project(project.group(1)) if project else None})
    return out


def money(x):
    return f"{'-' if x < 0 else ''}${abs(x):,.2f}"


def action_date(m):
    """The Council's final action: adoption for an ordinance, the vote for a resolution. None until then."""
    return day(m.get("MatterPassedDate"))


def cmd_contracts(a):
    if a.dir:
        mr.check_output(a.dir)
    rows = read_source(lambda: contract_matters(a.since))
    want = norm_project(a.project)
    keep = []
    for m, info in rows:
        title = mr.squash(m["MatterTitle"])
        if want and info["project"] != want:
            continue
        if a.vendor and not re.search(a.vendor, info["vendor"] or "", re.I):
            continue
        if a.term and not re.search(a.term, title, re.I):
            continue
        if a.kind and info["kind"] != a.kind:
            continue
        keep.append((m, info))
    if not keep:
        print(f"No contract titles matched since {a.since}. This searches Council matter titles only.")
        return 1
    openings = {}
    if any(info["project"] for _, info in keep):
        for b in read_source(lambda: bid_openings(BIDS_START)):
            if b["project"]:
                openings.setdefault(b["project"], []).append(b)
    groups = {}
    for m, info in keep:
        groups.setdefault(info["project"], []).append((m, info))
    show_files = a.files or a.project or a.dir
    for project, items in sorted(groups.items(), key=lambda g: (g[0] is None, g[0] or "")):
        print(f"## {items[0][1]['project_text'] if project else 'No project number in the title'}")
        opened = openings.get(project, []) if project else []
        for b in opened:
            print(f"   bid opening {b['date']} (Legistar event {b['id']}, bids collected by {b['route']}): {b['comment'][:150]}")
        first_contract = None
        changes = []
        for m, info in items:
            acted = action_date(m)
            when = f"Council action {acted}" if acted else f"introduced {(m.get('MatterIntroDate') or '')[:10]}, no final action recorded"
            gap = ""
            if acted and opened and info["kind"] == "construction contract":
                gap = f" ({(acted - opened[-1]['date']).days} days after the opening)"
            amount = ("time only" if info["time_only"] else
                      ("not to exceed " if info["ceiling"] else "") + money(info["amount"]) if info["amount"] is not None
                      else "no amount in title")
            print(f"- {m['MatterFile']} {m['MatterTypeName']}, no. {m.get('MatterEnactmentNumber') or 'none'}, "
                  f"{m['MatterStatusName']}, {when}{gap}: {info['kind']}{' amendment' if info['amendment'] else ''}"
                  f"{', ' + info['vendor'] if info['vendor'] else ''}, {amount}")
            print(f"    {mr.squash(m['MatterTitle'])[:230]}")
            print(f"    {GATEWAY.format(m['MatterId'])}")
            if info["kind"] == "construction contract" and info["amount"] and first_contract is None:
                first_contract = info["amount"]
            if info["kind"] == "change order" and info["amount"] is not None:
                changes.append(info["amount"])
            if show_files:
                for att in read_source(lambda: mr.legistar(f"/matters/{m['MatterId']}/attachments")):
                    name = mr.squash(att["MatterAttachmentName"])
                    label = file_kind(name) or "other"
                    note = ""
                    notice = intent_date(name)
                    if notice and opened:
                        note = f" [{(notice - opened[-1]['date']).days} days after the opening]"
                    if a.dir and (not a.match or re.search(a.match, name, re.I)):
                        show(att, m, a)
                    else:
                        print(f"    [{label}] {name}{note}: {attachment_url(att)}")
        if changes:
            net = sum(changes)
            share = f" = {net / first_contract:.1%} of the first contract amount in these titles" if first_contract else ""
            print(f"   Change orders with amounts: {len(changes)}, net {money(net)}{share}. Titles don't say whether a "
                  "change order is within the contract's scope, which is what R.S. 38:2212(M)(4) turns on.")
        print()
    print(f"Council matter titles since {a.since} only. Bid openings are on Legistar from {BIDS_START}; an earlier "
          "project with no opening listed was not checked there, not shown unbid. Procurement bids carry a bid "
          "number, not a project number, so they don't join. Day counts run to the Council's final action; which "
          "act is the award under R.S. 38:2215 isn't settled by these records.")
    return 0


def cmd_bids(a):
    rows = read_source(lambda: bid_openings(a.since))
    rows = [b for b in rows if not a.term or re.search(a.term, b["comment"], re.I)]
    if not rows:
        print(f"No bid openings on Legistar since {a.since}.")
        return 1
    matters = {}
    if any(b["project"] for b in rows):
        for m, info in read_source(lambda: contract_matters(BIDS_START)):
            if info["project"]:
                matters.setdefault(info["project"], []).append(m)
    for b in rows:
        print(f"- {b['date']} event {b['id']}, collected by {b['route']}: {b['comment'][:200]}")
        for m in matters.get(b["project"], []):
            print(f"    {m['MatterFile']} {m['MatterStatusName']} {(m.get('MatterPassedDate') or '')[:10]}: "
                  f"{mr.squash(m['MatterTitle'])[:150]}")
    print(f"\nLegistar's bids body starts {BIDS_START}. Openings list no bidders or prices; the Council matter's "
          "bid tab attachment has them.")
    return 0


# ---------------------------------------------------------------- audits: statistical tables and abatements

STAT_TABLES = {
    "assessed": r"Assessed Value and Estimated Actual Value|Assessed and Estimated Actual Value|Assessed Valuation",
    "rates": r"Property Tax Rates.{0,40}Direct and Overlapping|Parishwide Property Tax Millage",
    "principal": r"Principal (?:Property )?Taxpayers",
    "levies": r"Property Tax Levies and Collections",
    "sales": r"Sales (?:and Use )?Tax(?:es)? Collect",
    "exempt": r"Value of Exempt Industrial Property",
    "abatements": r"TAX ABATEMENTS",
}
LEADERS = re.compile(r"\.{8,}|…{3,}")
# The parish says "Last Ten Years"; the School Board's ACFR says "Fiscal Years 2016-2025" or
# "June 30, 2025 with comparison to June 30, 2016".
STAT_SPAN = re.compile(r"Last \w+ (?:Fiscal )?Years|Nine (?:Fiscal )?Years Ago|Current (?:Fiscal )?Year"
                       r"|(?:19|20)\d\d\s*-\s*(?:19|20)\d\d|with comparison to", re.I)


COMMON = {"the", "of", "and", "to", "in", "for", "is", "by", "as", "on", "or", "with", "be", "at"}


def garbled(text):
    """True when an audit's text layer is not readable English. Audit prose runs about 0.2 common words
    per word; a scan whose layer was OCR'd upside down (as one 2025 Sheriff audit was) runs under 0.01."""
    words = re.findall(r"[A-Za-z]+", text)
    return len(words) > 200 and sum(w.lower() in COMMON for w in words) / len(words) < 0.05


def find_stat_pages(text, table):
    """PDF page numbers holding `table`. Contents pages, with their dot leaders, are skipped."""
    pages = []
    for number, page in enumerate(text.split("\f"), 1):
        # Headings wrap ("Property Tax Rates" / "Direct and Overlapping Governments"), so match a flattened head.
        head = mr.squash(" ".join(page.splitlines()[:25]))
        if table == "abatements":
            hit = re.search(STAT_TABLES[table], page, re.I) and not LEADERS.search(
                next((l for l in page.splitlines() if re.search(STAT_TABLES[table], l, re.I)), ""))
        else:
            # Statistical tables are marked "(Unaudited)" and span years. Fund statements and notes that
            # mention sales tax (a debt note's "2031-2035" schedule, say) are neither.
            hit = (re.search(STAT_TABLES[table], head, re.I) and STAT_SPAN.search(head)
                   and re.search(r"unaudited", head, re.I) and len(LEADERS.findall(page)) < 3)
        if hit:
            pages.append(number)
    return pages


def continuation(pages, number):
    """The next page when a wide table runs onto it: the School Board's ACFR prints the early years on one
    page and the later years, under only a "Table N" label, on the next."""
    if number >= len(pages) or re.search(r"^\s*Table \d+\s*$", pages[number - 1], re.M):
        return []
    first = next((l.strip() for l in pages[number].splitlines() if l.strip()), "")
    return [number + 1] if re.fullmatch(r"Table \d+", first) else []


def printed_page(page):
    nums = [l.strip() for l in page.splitlines() if re.fullmatch(r"\s*\d{1,3}\s*", l)]
    return nums[-1] if nums else "?"


def fetch_pdf(url, folder):
    """Save a PDF, following one link if the address returns an HTML page that points to it (as LLA's do)."""
    raw = mr.fetch(url)
    if not raw.startswith(b"%PDF"):
        link = re.search(rb"https?://[^\"'\s>]+\.pdf", raw, re.I)
        if not link:
            raise ValueError("the address did not return a PDF or a page linking to one")
        url = link.group().decode()
        raw = mr.fetch(url)
    pdf = Path(folder) / re.sub(r"[^\w.-]+", "_", url.rsplit("/", 1)[-1])
    pdf.write_bytes(raw)
    txt = pdf.with_suffix(".txt")
    subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
    return pdf


def cmd_stats(a):
    if a.dir:
        mr.check_output(a.dir)
    with tempfile.TemporaryDirectory() as tmp:
        if a.url:
            try:
                pdf = fetch_pdf(a.url, a.dir or tmp)
            except Exception as e:
                print(f"NOT CHECKED: the audit could not be read ({e}): {a.url}", file=sys.stderr)
                return 2
        else:
            pdf = Path(a.pdf)
            if not pdf.exists():
                print(f"NOT CHECKED: no file at {pdf}.", file=sys.stderr)
                return 2
        txt = pdf.with_suffix(".txt")
        if not txt.exists():
            subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
        text = txt.read_text(errors="ignore") if txt.exists() else ""
    pages = text.split("\f")
    if len(text.split()) < len(pages) * SCAN_WORDS_PER_PAGE or garbled(text):
        print(f"NOT SEARCHED: {pdf.name} has little or no text layer (or a garbled one). Run OCR, then "
              "`stats --pdf` on the OCR'd copy.", file=sys.stderr)
        return 2
    tables = [a.table] if a.table else list(STAT_TABLES)
    has_stats = bool(re.search(r"STATISTICAL SECTION", text, re.I))
    found = 0
    for table in tables:
        hits = find_stat_pages(text, table)
        print(f"## {table}: {'PDF p. ' + ', '.join(map(str, hits)) if hits else 'not found by heading'}"
              f"{'' if hits or table == 'abatements' or has_stats else ' (this report has no statistical section)'}")
        for number, cont in [(n, n != hit) for hit in hits for n in (hit, *continuation(pages, hit))]:
            page = pages[number - 1]
            lines = [mr.squash(l) for l in page.splitlines() if l.strip()]
            # Chart axes repeat bare figures and years under each table; they add nothing to the text.
            # A table row starts with its year and is kept; other all-figure lines are axis labels.
            lines = [l for l in lines if cont or re.match(r"(?:19|20)\d\d\b", l)
                     or not re.fullmatch(r"[$\d,.\s%()-]+|(?:Series\d\s*)+", l)]
            print(f"--- PDF p. {number}, printed p. {printed_page(page)}{', continues the table above' if cont else ''}"
                  f"{', marked unaudited' if re.search(r'unaudited', page, re.I) else ''}")
            for line in lines[:a.max_lines]:
                print(f"    {line[:200]}")
            if len(lines) > a.max_lines:
                print(f"    ... {len(lines) - a.max_lines} more lines; raise --max-lines or read the page")
            found += 1
        print()
    print("Read from the text layer. Check every figure on the page image before quoting it, and keep each body's "
          "fiscal year and its own labels.")
    return 0 if found else 1


# ---------------------------------------------------------------- Louisiana Tax Commission annual report

def ltc_rows(text, parish):
    """[(pdf page, table header, row)] for every table row that starts with the parish name."""
    out, name = [], re.compile(rf"^\s*{re.escape(parish)}\s{{2,}}", re.I)
    for number, page in enumerate(text.split("\f"), 1):
        if "TABLE NO" not in page:
            continue
        lines = page.splitlines()
        header = " | ".join(mr.squash(l) for l in lines[:12] if re.search(r"TABLE NO|\b[A-Z]{4,}\b.*\s[A-Z&(]*\b[A-Z]{4,}\b", l)
                            and not re.match(r"\s*[A-Z][A-Z. ]+\s{2,}[-\d]", l)
                            and not re.search(r"ANNUAL REPORT", l))[:300]
        for line in lines:
            if name.search(line):
                out.append((number, header, mr.squash(line)))
    return out


def ltc_local_taxes(text, parish):
    """The parish's block of local taxes: (totals, [(category, line, rate, unit, amount)])."""
    start = re.search(rf"PARISH OF {re.escape(parish)}\s*\n", text, re.I)
    if not start:
        return {}, []
    rest = text[start.end():]
    end = re.search(r"\n\s*PARISH OF [A-Z]", rest)
    block = rest[:end.start()] if end else rest
    totals = {}
    for label, rx in [("total assessed value", r"TOTAL ASSESSED VALUE\W*\$?([\d,]+)"),
                      ("assessed value exclusive of homestead exemption",
                       r"TOTAL ASSESSED VALUE \(Exclusive of Homestead Exemption\)\W*\$?([\d,]+)"),
                      ("total parish and local taxes", r"TOTAL PARISH & LOCAL TAXES\W*\$?([\d,]+\.\d\d)")]:
        m = re.search(rx, block, re.I)
        if m:
            totals[label] = m.group(1)
    rows, category, name = [], None, None
    for raw in block.splitlines():
        line = raw.replace("…", ".").strip()
        if not line or "ANNUAL REPORT" in line:
            continue
        if re.fullmatch(r"[A-Z &]+TAXES:", line):
            category, name = line.rstrip(":").title(), None
            continue
        rate = re.match(r"@\s*(\$?\s*[\d.,]+)?\s*(mills|per mile|per acre|fee)?[.\s]*\$?\s*([\d,]+\.\d\d)\s*$", line)
        if rate and name:
            rows.append((category, name, (rate.group(1) or "").replace(" ", ""), rate.group(2) or "", rate.group(3)))
            name = None
        elif re.search(r"\.{4,}", line) and not line.startswith("TOTAL"):
            name = mr.squash(re.sub(r"\.{2,}.*", "", line))
    return totals, rows


def cmd_ltc(a):
    pdf = Path(a.pdf)
    if not pdf.exists():
        print(f"NOT CHECKED: no file at {pdf}.", file=sys.stderr)
        return 2
    txt = pdf.with_suffix(".txt")
    if not txt.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], capture_output=True)
    text = txt.read_text(errors="ignore") if txt.exists() else ""
    year = re.search(r"ANNUAL REPORT\s+(20\d\d)", text)
    print(f"Louisiana Tax Commission annual report {year.group(1) if year else '(year not read)'}, {pdf.name}\n")
    rows = ltc_rows(text, a.parish)
    totals, taxes = ltc_local_taxes(text, a.parish)
    if not rows and not taxes:
        print(f"No row or local-tax block for {a.parish!r}. Check the parish's spelling in the report.")
        return 1
    if not a.line:
        print(f"## Table rows for {a.parish}")
        for number, header, row in rows:
            print(f"- PDF p. {number}: {header}\n    {row}")
        print()
    print(f"## Local taxes, {a.parish}")
    for label, value in totals.items():
        print(f"   {label}: {value}")
    shown, mills = 0, 0.0
    for category, name, rate, unit, amount in taxes:
        if a.line and not re.search(a.line, name, re.I):
            continue
        shown += 1
        if unit == "mills":
            mills += float(rate)
        print(f"   {category or '':<22} {name[:38]:<38} {rate:>8} {unit:<9} {amount:>16}")
    if a.line and not shown:
        print(f"No local tax line matches {a.line!r}.")
        return 1
    print(f"\n   Sum of the mills listed: {mills:.2f}. That's arithmetic on the lines, not a rate any one property pays: "
          "some lines cover only part of the parish, and bond lines can be listed twice.")
    print("Read from the PDF's text layer. Check a figure on the page image before quoting it.")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("cycle"); s.add_argument("--year", type=int, required=True); s.add_argument("--dir"); s.add_argument("--match")
    s.set_defaults(fn=cmd_cycle)
    s = sub.add_parser("millage"); s.add_argument("--tax-year", type=int, required=True); s.add_argument("--line"); s.add_argument("--dir")
    s.set_defaults(fn=cmd_millage)
    s = sub.add_parser("search"); s.add_argument("pattern"); s.add_argument("--dir", required=True); s.add_argument("--context", type=int, default=0)
    s.set_defaults(fn=cmd_search)
    s = sub.add_parser("contracts"); s.add_argument("--project"); s.add_argument("--vendor"); s.add_argument("--term")
    s.add_argument("--kind", choices=[k for k, _ in KINDS]); s.add_argument("--since", default="2020-01-01")
    s.add_argument("--files", action="store_true"); s.add_argument("--dir"); s.add_argument("--match")
    s.set_defaults(fn=cmd_contracts)
    s = sub.add_parser("bids"); s.add_argument("--since", default=BIDS_START); s.add_argument("--term")
    s.set_defaults(fn=cmd_bids)
    s = sub.add_parser("stats"); g = s.add_mutually_exclusive_group(required=True); g.add_argument("--pdf"); g.add_argument("--url")
    s.add_argument("--table", choices=list(STAT_TABLES)); s.add_argument("--dir"); s.add_argument("--max-lines", type=int, default=45)
    s.set_defaults(fn=cmd_stats)
    s = sub.add_parser("ltc"); s.add_argument("--pdf", required=True); s.add_argument("--parish", default="ST. CHARLES")
    s.add_argument("--line"); s.set_defaults(fn=cmd_ltc)
    a = p.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
