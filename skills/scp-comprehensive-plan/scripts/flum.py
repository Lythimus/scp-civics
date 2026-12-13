#!/usr/bin/env python3
"""Future Land Use designation and zoning at a point, from the parish's own GIS layers.

  flum.py point LAT LON        FLUM category and zoning district at a point
  flum.py address "TEXT"       the same, after the parish geocoder places the address
  flum.py amendments           FLUM polygons the parish has tied to an ordinance since the 2022 Update

The layer (Planning_Map_MIL1/MapServer/2, "FLUM_2023") is the parish's digital copy of the map,
not the adopted figure: report it as "the parish GIS layer as of <date>" and set it beside Update
Figure LU-8. Stdlib only. The address command sends the address to the parish geocoder and nowhere else.
"""

import argparse
import datetime as dt
import json
import sys
import time
import urllib.parse
import urllib.request

GIS = "https://maps.scpgis.com/geoserver/rest/services"
FLUM = f"{GIS}/Planning_Map_MIL1/MapServer/2"
ZONING = f"{GIS}/Planning_Map_MIL1/MapServer/1"
GEOCODER = f"{GIS}/Address_Point_Locator/GeocodeServer/findAddressCandidates"
UA = {"User-Agent": "scp-civics/0.1 (public records research)"}
# The layers also carry file-server paths and legal descriptions that can name applicants and
# landowners, and staff usernames; only these fields are read.
# acres_3j is a stored field that edits don't recompute (an edited polygon stores 40,522.9 ac against
# a geometry of about 730), so no acreage is reported.
FLUM_FIELDS = ["objectid", "dev_type", "notes", "reso_1", "reso_2", "pzr", "ordinance", "last_edited_date"]
ZONING_FIELDS = ["zoning", "pzr", "oridnance"]


def fetch(url, params):
    data = urllib.parse.urlencode(params).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=60) as r:
                body = json.load(r)
            if "error" in body:
                raise RuntimeError(body["error"].get("message", "ArcGIS error"))
            return body
        except Exception as exc:
            if attempt == 2:
                raise RuntimeError(f"{url}: {exc}") from exc
            time.sleep(2 * (attempt + 1))


def at_point(layer, fields, lat, lon):
    body = fetch(f"{layer}/query", {
        "geometry": f"{lon},{lat}", "geometryType": "esriGeometryPoint", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects", "outFields": ",".join(fields),
        "returnGeometry": "false", "f": "json"})
    return [f["attributes"] for f in body.get("features", [])]


def clean(value):
    return "" if value is None else str(value).strip()


def edited(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).date().isoformat() if ms else ""


def flum_line(a):
    parts = [f"FLUM: {clean(a['dev_type']) or '(blank)'}"]
    if clean(a.get("ordinance")) or clean(a.get("pzr")):
        parts.append(f"changed by ordinance {clean(a['ordinance']) or '?'} (P&Z case {clean(a['pzr']) or '?'})")
    if clean(a.get("notes")):
        parts.append(f"note: {clean(a['notes'])}")
    if a.get("last_edited_date"):
        parts.append(f"polygon last edited {edited(a['last_edited_date'])}")
    return "; ".join(parts)


def report(lat, lon):
    flum = at_point(FLUM, FLUM_FIELDS, lat, lon)
    zoning = at_point(ZONING, ZONING_FIELDS, lat, lon)
    print(f"Point {lat:.6f}, {lon:.6f} (parish GIS, read {dt.date.today().isoformat()})")
    if not flum:
        print("FLUM: no polygon at this point. The point may be on a road, the river or a gap between polygons.")
    for a in flum:
        print(flum_line(a))
    for z in zoning:
        extra = f" (P&Z case {clean(z['pzr'])}, ordinance {clean(z['oridnance'])})" if clean(z.get("pzr")) else ""
        print(f"Zoning: {clean(z['zoning']) or '(blank)'}{extra}")
    if not zoning:
        print("Zoning: no polygon at this point.")
    print("A point reading is not a parcel reading: check the parcel's edges against neighbouring polygons, "
          "and quote the adopted map (Update Figure LU-8) beside this layer.")


def cmd_point(args):
    report(args.lat, args.lon)


def cmd_address(args):
    body = fetch(GEOCODER, {"SingleLine": args.text, "outSR": 4326, "maxLocations": 3, "f": "json"})
    cands = body.get("candidates", [])
    if not cands:
        sys.exit("The parish geocoder found no match. Give coordinates with `point`.")
    best = cands[0]
    print(f"Geocoded to {best['address']} (score {best['score']:.0f}); "
          + (f"{len(cands) - 1} other candidate(s)" if len(cands) > 1 else "no other candidates"))
    report(best["location"]["y"], best["location"]["x"])


def amended(a):
    return bool(clean(a.get("ordinance")) or clean(a.get("pzr")) or clean(a.get("notes")))


def cmd_amendments(args):
    body = fetch(f"{FLUM}/query", {"where": "1=1", "outFields": ",".join(FLUM_FIELDS),
                                   "returnGeometry": "false", "f": "json"})
    rows = [f["attributes"] for f in body.get("features", [])]
    hits = sorted((a for a in rows if amended(a)), key=lambda a: clean(a.get("ordinance")))
    stamp = {clean(a.get("reso_1")) + " / Council Res. " + clean(a.get("reso_2")) for a in rows if clean(a.get("reso_1"))}
    print(f"{len(rows)} FLUM polygons; base adoption on the layer: P&Z Res. {', '.join(sorted(stamp)) or 'not recorded'}.")
    print(f"{len(hits)} polygons record a later change (read {dt.date.today().isoformat()}). The layer records what "
          "staff entered; a map change made without a GIS edit won't show here.")
    for a in hits:
        print(f"  ordinance {clean(a['ordinance']) or '?':<12} P&Z {clean(a['pzr']) or '?':<16} "
              f"{clean(a['dev_type']):<26} edited {edited(a.get('last_edited_date')) or '?'}"
              + (f"  note: {clean(a['notes'])}" if clean(a.get("notes")) else ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("point")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    a = sub.add_parser("address")
    a.add_argument("text")
    sub.add_parser("amendments")
    args = parser.parse_args()
    try:
        {"point": cmd_point, "address": cmd_address, "amendments": cmd_amendments}[args.cmd](args)
    except RuntimeError as exc:
        sys.exit(f"source unavailable: {exc}")


if __name__ == "__main__":
    main()
