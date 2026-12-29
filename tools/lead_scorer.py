#!/usr/bin/env python3
"""Lead scoring 0-100 with reason. 4-sawal: service, price, area, time.
Spam rules subtract and flag. Stdlib only.
CSV columns in: name,phone,service_match,price_accepted,area_match,time_ready,notes
Values: yes/no/unknown. Usage: python3 tools/lead_scorer.py in.csv out.csv
"""
import csv, re, sys

POINTS = {"service_match": 30, "price_accepted": 25, "area_match": 20, "time_ready": 25}
LABELS = {"service_match": "service match", "price_accepted": "price accepted",
          "area_match": "area match", "time_ready": "time ready"}
SPAM_WORDS = ["job", "vacancy", "franchise", "loan", "free money", "investment", "course"]

def _yes(v): return str(v or "").strip().lower() in ("yes", "y", "true", "1", "haan")
def _no(v): return str(v or "").strip().lower() in ("no", "n", "false", "0", "nahi")

def score_lead(lead):
    score, reasons, flags = 0, [], []
    for field, pts in POINTS.items():
        v = lead.get(field, "")
        if _yes(v):
            score += pts; reasons.append(f"+{pts} {LABELS[field]}")
        elif _no(v):
            reasons.append(f"0 {LABELS[field]}: no")
        elif str(v).strip().lower() in ("unknown", ""):
            score += pts // 3; reasons.append(f"+{pts//3} {LABELS[field]}: unknown")
        else:
            flags.append(f"invalid value {field}={v!r}")
            reasons.append(f"0 {LABELS[field]}: invalid value, check karo")
    phone = re.sub(r"\D", "", str(lead.get("phone", "")))
    if phone.startswith("91") and len(phone) == 12: phone = phone[2:]
    if len(phone) != 10 or phone[0] not in "6789":
        score -= 30; flags.append("invalid phone"); reasons.append("-30 invalid phone")
    notes = str(lead.get("notes", "")).lower()
    for w in SPAM_WORDS:
        if w in notes:
            score -= 40; flags.append(f"spam word: {w}"); reasons.append(f"-40 spam word '{w}'")
            break
    score = max(0, min(100, score))
    stage = "hot" if score >= 75 else "warm" if score >= 45 else "cold/spam-review"
    return {"score": score, "stage": stage, "reason": "; ".join(reasons), "flags": flags}

def main(argv):
    if len(argv) != 3:
        print(__doc__); return 2
    with open(argv[1], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        s = score_lead(r)
        out.append({**r, "score": s["score"], "stage": s["stage"],
                    "score_reason": s["reason"], "flags": ",".join(s["flags"])})
    fields = list(out[0].keys()) if out else ["name", "score"]
    with open(argv[2], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(out)
    print(f"Scored {len(out)} leads -> {argv[2]}")
    for r in out: print(f"  {r.get('name','?')}: {r['score']} ({r['stage']})")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
