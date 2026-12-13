#!/usr/bin/env python3
"""Mitigation actions in the 2025 St. Charles Parish Hazard Mitigation Plan (Res. 6848).

  hmp.py actions [filters]      one line per action: id, group, status, priority, title, lead, page
  hmp.py show ID [ID ...]       every field of an action, with its 2025 comment
  hmp.py summary                counts by group and category, and by status

Filters (all case-insensitive substrings, combined with AND):
  --group previous|new|completed|deleted    --category ES|NR|P|PI|PP|S
  --hazard TEXT   --status TEXT   --lead TEXT (responsible party)   --funding TEXT   --text TEXT (any field)

The data file was rebuilt from the plan's text layer (word positions), Chapter 4, PDF pp. 113-149.
"Group" is the plan's own sorting: "previous" = carried from the 2020 plan with a 2025 status,
"new" = added in 2025, "completed" and "deleted" = the plan's closing tables. Stdlib only, offline.
"""

import argparse
import json
import pathlib
import sys
from collections import Counter

DATA = pathlib.Path(__file__).resolve().parents[1] / "corpus" / "scp-hazard-mitigation-plan-2025-actions.json"
GROUPS = ["previous", "new", "completed", "deleted"]
CATEGORIES = {"ES": "Emergency Services", "NR": "Natural Resources Protection", "P": "Prevention",
              "PI": "Public Information", "PP": "Property Protection", "S": "Structural Projects"}
FIELDS = ["id", "group", "category", "status", "priority", "target", "goals", "title", "description",
          "funding", "responsible", "hazards", "comments"]


def load(path=DATA):
    with open(path) as f:
        return json.load(f)


def where(a):
    pdf = ", ".join(f"p{p}" for p in a["pages"])
    printed = ", ".join(a.get("printed_pages", []))
    return f"PDF {pdf}" + (f" (printed {printed})" if printed else "")


def matches(a, args):
    def has(field, needle):
        return needle is None or needle.lower() in str(a.get(field, "")).lower()
    if args.group and a["group"] != args.group:
        return False
    if args.category and a["category"] != args.category.upper():
        return False
    if args.text and not any(args.text.lower() in str(a.get(f, "")).lower() for f in FIELDS):
        return False
    return (has("hazards", args.hazard) and has("status", args.status) and has("responsible", args.lead)
            and has("funding", args.funding))


def line(a):
    return " | ".join([a["id"], a["group"], a["status"], a["priority"], a["title"], a["responsible"], where(a)])


def show(a):
    out = [f"## {a['id']}: {a['title']}", ""]
    out.append(f"- Group: {a['group']} ({CATEGORIES.get(a['category'], a['category'])})")
    for label, key in [("Status", "status"), ("Priority", "priority"), ("Target completion", "target"),
                       ("Goals", "goals"), ("Funding source", "funding"), ("Responsible", "responsible"),
                       ("Hazards", "hazards")]:
        out.append(f"- {label}: {a.get(key) or '(blank in the plan)'}")
    out.append(f"- Where: {where(a)}")
    out += ["", a["description"], ""]
    out.append(f"2025 comment: {a['comments']}" if a.get("comments") else "2025 comment: (none printed)")
    return "\n".join(out)


def summary(actions):
    out = ["| Category | " + " | ".join(GROUPS) + " | total |", "|---|" + "---|" * (len(GROUPS) + 1)]
    for cat, name in CATEGORIES.items():
        row = [sum(1 for a in actions if a["category"] == cat and a["group"] == g) for g in GROUPS]
        out.append(f"| {cat} {name} | " + " | ".join(map(str, row)) + f" | {sum(row)} |")
    totals = [sum(1 for a in actions if a["group"] == g) for g in GROUPS]
    out.append("| all | " + " | ".join(map(str, totals)) + f" | {sum(totals)} |")
    out += ["", "| Status as printed | actions |", "|---|---|"]
    out += [f"| {s} | {n} |" for s, n in Counter(a["status"] for a in actions).most_common()]
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("actions")
    q.add_argument("--group", choices=GROUPS)
    q.add_argument("--category", choices=list(CATEGORIES) + [c.lower() for c in CATEGORIES])
    for opt in ("hazard", "status", "lead", "funding", "text"):
        q.add_argument(f"--{opt}")
    s = sub.add_parser("show")
    s.add_argument("ids", nargs="+")
    sub.add_parser("summary")
    args = p.parse_args(argv)

    actions = load()
    if args.cmd == "actions":
        hits = [a for a in actions if matches(a, args)]
        print("id | group | status | priority | title | responsible | where")
        for a in hits:
            print(line(a))
        print(f"\n{len(hits)} of {len(actions)} actions.", file=sys.stderr)
    elif args.cmd == "show":
        by_id = {a["id"].upper(): a for a in actions}
        missing = [i for i in args.ids if i.upper().rstrip(":") not in by_id]
        print("\n\n".join(show(by_id[i.upper().rstrip(":")]) for i in args.ids if i.upper().rstrip(":") in by_id))
        if missing:
            sys.exit(f"Not in the plan's action tables: {', '.join(missing)}")
    else:
        print(summary(actions))


if __name__ == "__main__":
    main()
