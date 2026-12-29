#!/usr/bin/env python3
"""Negative keyword 4-gate validation. Stdlib only.
Gates: 1 buyer-intent word block? 2 allow-list collision 3 converting term collision
       4 scope (bahut chhota/generic term poori demand band kar sakta hai)
Usage: python3 tools/negative_gate.py negatives.txt --allow allow.txt --converting converting.txt
Ek line = ek term. Exit 1 agar koi FAIL.
"""
import argparse, sys

BUYER_WORDS = {"price", "cost", "near", "book", "booking", "offer", "best",
               "massage", "spa", "jaipur", "mansarovar", "open", "timing"}

def validate(negatives, allowlist=(), converting=()):
    allow = {a.strip().lower() for a in allowlist if a.strip()}
    conv = [c.strip().lower() for c in converting if c.strip()]
    results = []
    for raw in negatives:
        term = raw.strip().lower()
        if not term: continue
        fails, warns = [], []
        words = set(term.split())
        if words & BUYER_WORDS:
            fails.append(f"Gate1 buyer-intent word block ho raha: {sorted(words & BUYER_WORDS)}")
        if any(term == a or f' {term} ' in f' {a} ' for a in allow):
            fails.append("Gate2 allow-list se takra raha")
        hit = [c for c in conv if f' {term} ' in f' {c} ']
        if hit:
            fails.append(f"Gate3 converting search term band hoga: {hit[:3]}")
        if len(term) <= 2:
            warns.append("Gate4 bahut chhota term — scope check karo")
        status = "FAIL" if fails else "WARN" if warns else "PASS"
        results.append({"term": term, "status": status, "issues": fails + warns})
    return results

def _lines(path):
    if not path: return []
    with open(path, encoding="utf-8") as f: return f.read().splitlines()

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("negatives"); p.add_argument("--allow"); p.add_argument("--converting")
    a = p.parse_args(argv)
    results = validate(_lines(a.negatives), _lines(a.allow), _lines(a.converting))
    for r in results:
        print(f"[{r['status']}] {r['term']}" + (": " + "; ".join(r["issues"]) if r["issues"] else ""))
    failed = sum(1 for r in results if r["status"] == "FAIL")
    print(f"\n{len(results)} terms, {failed} FAIL")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
