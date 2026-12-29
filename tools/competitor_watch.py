#!/usr/bin/env python3
"""Competitor snapshot diff. Manual/CSV data only — scraping nahi. Stdlib only.
Snapshot CSV columns: name,area,rating,reviews,price_inr,offer
Usage: python3 tools/competitor_watch.py old.csv new.csv
"""
import csv, sys

def _load(path):
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r.get("name"): continue
            key = r["name"].strip().lower()
            if key in out: print(f"WARNING duplicate competitor name: {r['name']}")
            out[key] = r
    return out

def _num(v):
    try: return float(str(v).replace(",", "").strip())
    except (ValueError, AttributeError): return None

def diff(old, new):
    changes = []
    for key in sorted(set(old) | set(new)):
        if key not in old:
            changes.append(f"NEW competitor: {new[key]['name']} ({new[key].get('area','?')})"); continue
        if key not in new:
            changes.append(f"GONE/closed?: {old[key]['name']}"); continue
        o, n, name = old[key], new[key], n_name(new[key])
        for field, label in (("rating", "rating"), ("reviews", "reviews"), ("price_inr", "price ₹")):
            ov, nv = _num(o.get(field)), _num(n.get(field))
            if ov is not None and nv is not None and ov != nv:
                changes.append(f"{name}: {label} {ov:g} -> {nv:g}")
        if (o.get("area") or "") != (n.get("area") or ""):
            changes.append(f"{name}: area '{o.get('area','')}' -> '{n.get('area','')}'")
        if (o.get("offer") or "") != (n.get("offer") or ""):
            changes.append(f"{name}: offer '{o.get('offer','')}' -> '{n.get('offer','')}'")
    return changes

def n_name(row): return row["name"]

def main(argv):
    if len(argv) != 3:
        print(__doc__); return 2
    changes = diff(_load(argv[1]), _load(argv[2]))
    if not changes: print("Koi change nahi.")
    for c in changes: print(" -", c)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
