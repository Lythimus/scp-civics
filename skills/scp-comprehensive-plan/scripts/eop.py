#!/usr/bin/env python3
"""Look-ups in the converted 2026 St. Charles Parish All Hazards Emergency Operations Plan.

  eop.py section [CODE]        sirens, pick-up points and reception centers (the last labelled
                               "Waterford-3 Evacuation Plan") for a section code such as D3;
                               with no code, a count per code
  eop.py sirens [--town TEXT]  the parish siren list (Annex C, Appendix 1)
  eop.py industry [TEXT]       Annex H's industrial facility list joined to Annex C's
                               industrial siren test schedule, by case-insensitive name match

Reads corpus/scp-all-hazards-eop-2026.md, the plan as converted, so answers carry its PDF page.
The plan never defines the siren table's "PRA" column or the "*" on some codes; this script
treats PRA codes as the same section codes the pick-up points and reception centers use, and
says so in its output. Stdlib only, offline.
"""

import argparse
import pathlib
import re
import sys

CORPUS = pathlib.Path(__file__).resolve().parents[1] / "corpus" / "scp-all-hazards-eop-2026.md"
DAYS = ["Mon.", "Tues.", "Wed.", "Thurs.", "Fri.", "Sat.", "Sun."]


def pages(text):
    """Yield (pdf_page, line) for every line under a '## Page N' heading."""
    page = None
    for line in text.splitlines():
        m = re.match(r"^## Page (\d+)", line)
        if m:
            page = int(m.group(1))
        elif page:
            yield page, line


def table_rows(text, first_header):
    """Rows of every markdown table whose header starts with first_header, as dicts."""
    header, out = None, []
    for page, line in pages(text):
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == first_header:
            header = cells
            continue
        if header is None or set(line) <= set("|-"):
            continue
        row = dict(zip(header, cells))
        row["_page"] = page
        out.append(row)
    return out


def load(path=CORPUS):
    text = pathlib.Path(path).read_text()
    sirens = [r for r in table_rows(text, "Siren #") if r["Siren #"].startswith("#")]
    for r in sirens:
        r["code"] = r["PRA"].rstrip("*")
        r["starred"] = r["PRA"].endswith("*")
    pickups, reception, current = [], [], None
    for page, line in pages(text):
        if line.startswith("### "):
            current = line
        m = re.match(r"^(\d+)\)\s+(.*?)\s+\(([A-D]\d)\)$", line)
        if m:
            pickups.append({"n": int(m.group(1)), "name": m.group(2), "code": m.group(3), "_page": page})
            continue
        m = re.match(r"^(\d+)\)\s+(.*?); (.*?); (.*?); Serves sections? (.*)$", line)
        if m:
            codes = re.findall(r"[A-D]\d", m.group(5))
            reception.append({"n": int(m.group(1)), "name": m.group(2), "street": m.group(3),
                              "city": m.group(4), "codes": codes, "_page": page})
    schedule, section = [], ""
    for r in table_rows(text, "Industry"):
        if "Mon." not in r:
            continue
        if r["Industry"].startswith("**"):
            section = r["Industry"].strip("*")
            continue
        times = [f"{d} {r[d]}" for d in DAYS if r.get(d)]
        schedule.append({"name": r["Industry"], "times": times, "note": section, "_page": r["_page"]})
    facilities = [r for r in table_rows(text, "Industry") if "Address" in r]
    return {"sirens": sirens, "pickups": pickups, "reception": reception,
            "schedule": schedule, "facilities": facilities}


def siren_line(r):
    star = " (code printed with *)" if r["starred"] else ""
    return (f"{r['Siren #']:>4}  {r['PRA']:<4} {r['Town']}: {r['Street Address'] or '(no address printed)'}"
            f"  [{r['Siren Model']}, installed {r['Siren Installed']}]{star}  PDF p{r['_page']}")


def cmd_section(d, code):
    if not code:
        codes = sorted({r["code"] for r in d["sirens"]} | {p["code"] for p in d["pickups"]}
                       | {c for r in d["reception"] for c in r["codes"]})
        print("code  sirens  pick-up points  reception centers")
        for c in codes:
            print(f"{c:<5} {sum(r['code'] == c for r in d['sirens']):>6}  "
                  f"{sum(p['code'] == c for p in d['pickups']):>14}  "
                  f"{', '.join(r['name'] for r in d['reception'] if c in r['codes']) or '-'}")
        return 0
    code = code.upper()
    print(f"Section {code}. The plan does not define the siren table's PRA column; it is read here as "
          "the same section scheme as the pick-up points and the reception centers (the Waterford-3 plan's).")
    print("\nSirens (Annex C, Appendix 1):")
    for r in d["sirens"]:
        if r["code"] == code:
            print("  " + siren_line(r))
    print("\nPick-up points for people without transport (Annex D, Appendix 2):")
    for p in d["pickups"]:
        if p["code"] == code:
            print(f"  {p['n']:>2}) {p['name']}  PDF p{p['_page']}")
    print("\nReception centers (Annex D, Appendix 3):")
    for r in d["reception"]:
        if code in r["codes"]:
            print(f"  {r['name']}, {r['street']}, {r['city']}  PDF p{r['_page']}")
    return 0


def cmd_sirens(d, town):
    for r in d["sirens"]:
        if not town or town.lower() in r["Town"].lower():
            print(siren_line(r))
    return 0


def cmd_industry(d, needle):
    needle = (needle or "").lower()
    fac = [f for f in d["facilities"] if needle in f["Industry"].lower()]
    sch = [x for x in d["schedule"] if needle in x["name"].lower()]
    if not fac and not sch:
        print("no match", file=sys.stderr)
        return 1
    # The two appendices name the same plant differently ("Dow St. Charles" against "Dow St.
    # Charles Operations"), so they are listed side by side rather than joined.
    print("Annex H, Appendix 1, industrial facilities:")
    for f in fac:
        print(f"  {f['Industry']}: {f['Address']}, {f['City, State']}  PDF p{f['_page']}")
    if not fac:
        print("  (none under this name)")
    print("Annex C, Appendix 2, industrial siren test schedule:")
    for x in sch:
        note = f" [{x['note']}]" if x["note"] else ""
        print(f"  {x['name']}: {', '.join(x['times'])}{note}  PDF p{x['_page']}")
    if not sch:
        print("  (none under this name)")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--corpus", default=str(CORPUS), help=argparse.SUPPRESS)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("section")
    s.add_argument("code", nargs="?")
    s = sub.add_parser("sirens")
    s.add_argument("--town")
    s = sub.add_parser("industry")
    s.add_argument("name", nargs="?")
    a = p.parse_args(argv)
    d = load(a.corpus)
    if a.cmd == "section":
        return cmd_section(d, a.code)
    if a.cmd == "sirens":
        return cmd_sirens(d, a.town)
    return cmd_industry(d, a.name)


if __name__ == "__main__":
    sys.exit(main())
