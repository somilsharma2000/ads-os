#!/usr/bin/env python3
"""Competitor census CSV -> backend competitors table seed.
Usage: python3 tools/seed_competitors.py <census.csv> [db-path]
Rating/reviews/price text se pehla number nikala jata hai; jo na mile wo NULL
(NOT VERIFIED). Tracking params (gclid etc.) store nahi hote.
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.db import DB

def first_num(text, cast=float):
    m = re.search(r"[\d,]+(?:\.\d+)?", str(text or ""))
    if not m:
        return None
    try:
        return cast(m.group(0).replace(",", ""))
    except ValueError:
        return None

def seed(csv_path, db):
    made = skipped = 0
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            name = (row.get("name") or "").strip()
            if not name:
                skipped += 1
                continue
            if db.rows("SELECT id FROM competitors WHERE name=?", (name,)):
                skipped += 1
                continue
            db.q("INSERT INTO competitors(name,price,rating,reviews,offer) VALUES(?,?,?,?,?)",
                 (name, first_num(row.get("price")), first_num(row.get("rating")),
                  first_num(row.get("reviews"), int),
                  f"area={row.get('area','')[:80]}; census-seed"))
            made += 1
    return made, skipped

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    db = DB(sys.argv[2] if len(sys.argv) > 2 else None)
    made, skipped = seed(sys.argv[1], db)
    print(f"seeded={made} skipped={skipped}")
