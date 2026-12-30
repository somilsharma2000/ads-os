#!/usr/bin/env python3
"""Daily/weekly report from lead register CSV. Stdlib only.
Register columns: date,source,score,booking,amount,response_minutes
Usage: python3 tools/report_generator.py register.csv --spend 9100 --days 7
       python3 tools/report_generator.py register.csv --spend 9100 --reconciled
Money truth: bookings + revenue from register, ad spend supplied by owner.
Har metric par source-of-truth label hai:
Actual = register ki asal entry | Estimated = assumption/rule ka number |
Platform-reported = Google/Meta ka bataya number | Attributed = kharch
lead/booking par baanta gaya | Reconciled = payment/invoice se mila liya
(--reconciled sirf tab, jab owner ne asal mein milan kiya ho).
"""
import argparse, csv, math, statistics, sys

SOURCE_OF_TRUTH_LABELS = {
    "Actual": "Register mein darj asal ghatna/entry.",
    "Estimated": "Assumption ya rule se nikla number; asal maap nahi.",
    "Platform-reported": "Google/Meta ka bataya number; asal booking/revenue nahi.",
    "Attributed": "Kharch lead/booking par baanta gaya hisaab.",
    "Reconciled": "Payment/invoice/bank record se mila liya gaya number.",
}

def metric_labels(reconciled=False):
    return {
        "leads": {"label": "Actual", "source": "lead register CSV"},
        "qualified_leads": {"label": "Estimated",
                            "source": "score rule (>=45), register jawabon se"},
        "bookings": {"label": "Actual", "source": "lead register booking column"},
        "revenue_inr": {"label": "Reconciled" if reconciled else "Actual",
                        "source": "register amount" + (" + payment milan" if reconciled
                                                       else "; payment milan baki")},
        "ad_spend_inr": {"label": "Reconciled" if reconciled else "Platform-reported",
                         "source": "owner-supplied spend" + (" + invoice milan" if reconciled
                                                             else " (platform se copy), invoice milan baki")},
        "cost_per_qualified_lead_inr": {"label": "Attributed",
                                        "source": "ad spend / qualified leads"},
        "cost_per_booking_inr": {"label": "Attributed",
                                 "source": "ad spend / bookings"},
        "avg_ticket_inr": {"label": "Attributed", "source": "revenue / bookings"},
        "booking_rate_pct": {"label": "Attributed", "source": "bookings / qualified leads"},
        "median_response_minutes": {"label": "Actual",
                                    "source": "register response_minutes entries"},
        "target_saving_per_customer_inr": {"label": "Estimated",
                                           "source": "owner ka assumption/target, maapa profit nahi"},
        "saving_target_met_assumption_based": {"label": "Estimated",
                                               "source": "avg ticket - cost/booking vs target (assumption-based)"},
    }

def _num(v, default=0.0):
    try: return float(str(v).replace(",", "").replace("₹", "").strip() or default)
    except ValueError: return default

def summarize(rows, ad_spend, days=1, target_saving=300, reconciled=False):
    leads = len(rows)
    qualified = sum(1 for r in rows if _num(r.get("score")) >= 45)
    bookings = sum(1 for r in rows if str(r.get("booking", "")).strip().lower() in ("yes", "y", "true", "1"))
    revenue = sum(_num(r.get("amount")) for r in rows
                  if str(r.get("booking", "")).strip().lower() in ("yes", "y", "true", "1"))
    resp = [_num(r.get("response_minutes")) for r in rows if str(r.get("response_minutes", "")).strip()]
    cpl = ad_spend / qualified if qualified else None  # spend 0 = CPL 0, missing nahi
    cpb = ad_spend / bookings if bookings else None
    # Saving check is an assumption-based guardrail, not profit proof:
    # allowable ad cost per booking must leave target_saving from avg ticket.
    avg_ticket = revenue / bookings if bookings else None
    saving_ok = None
    if avg_ticket is not None and cpb is not None:
        saving_ok = (avg_ticket - cpb) >= target_saving
    return {
        "days": days, "leads": leads, "qualified_leads": qualified,
        "bookings": bookings, "revenue_inr": revenue, "ad_spend_inr": ad_spend,
        "cost_per_qualified_lead_inr": round(cpl, 2) if cpl is not None else None,
        "cost_per_booking_inr": round(cpb, 2) if cpb is not None else None,
        "avg_ticket_inr": round(avg_ticket, 2) if avg_ticket is not None else None,
        "booking_rate_pct": round(100 * bookings / qualified, 1) if qualified else None,
        "median_response_minutes": statistics.median(resp) if resp else None,
        "target_saving_per_customer_inr": target_saving,
        "saving_target_met_assumption_based": saving_ok,
        "reconciled": bool(reconciled),
        "source_of_truth": metric_labels(reconciled=reconciled),
        "labels": {k: v["label"] for k, v in metric_labels(reconciled).items()},
    }

def render(s):
    def v(x, suffix=""): return "n/a (data nahi)" if x is None else f"{x}{suffix}"
    labels = s.get("labels") or {k: x["label"] for k, x in metric_labels().items()}
    def lab(metric): return f"[{labels.get(metric, 'Estimated')}]"
    lines = [
        f"Report ({s['days']} din)", "=" * 32,
        f"Leads: {s['leads']} {lab('leads')}  Qualified: {s['qualified_leads']} "
        f"{lab('qualified_leads')}  Bookings: {s['bookings']} {lab('bookings')}",
        f"Revenue: ₹{s['revenue_inr']:,.0f} {lab('revenue_inr')}  "
        f"Ad spend: ₹{s['ad_spend_inr']:,.0f} {lab('ad_spend_inr')}",
        f"Cost/qualified lead: ₹{v(s['cost_per_qualified_lead_inr'])} "
        f"{lab('cost_per_qualified_lead_inr')}",
        f"Cost/booking: ₹{v(s['cost_per_booking_inr'])} {lab('cost_per_booking_inr')}  "
        f"Avg ticket: ₹{v(s['avg_ticket_inr'])} {lab('avg_ticket_inr')}",
        f"Booking rate: {v(s['booking_rate_pct'], '%')} {lab('booking_rate_pct')}  "
        f"Median response: {v(s['median_response_minutes'], ' min')} "
        f"{lab('median_response_minutes')}",
        f"₹{s['target_saving_per_customer_inr']} saving target (assumption-based) "
        f"{lab('saving_target_met_assumption_based')}: "
        + ("n/a" if s["saving_target_met_assumption_based"] is None
           else "MET" if s["saving_target_met_assumption_based"] else "NOT MET"),
        "Note: directions/page-views lead nahi hain. Booking register hi sach hai.",
        "Labels: " + " | ".join(f"{k} = {v}" for k, v in SOURCE_OF_TRUTH_LABELS.items()),
    ]
    if not s.get("reconciled"):
        lines.append("Reconciled nahi hai: revenue/spend ka payment/invoice milan baki hai.")
    return "\n".join(lines)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv"); p.add_argument("--spend", type=float, required=True)
    p.add_argument("--days", type=int, default=1)
    p.add_argument("--target-saving", type=float, default=300)
    p.add_argument("--reconciled", action="store_true",
                   help="sirf tab jab revenue/spend payment/invoice se mila liya ho")
    a = p.parse_args(argv)
    if not math.isfinite(a.spend) or a.spend < 0 or a.days < 1:
        print("Error: --spend >=0 aur --days >=1 hona chahiye"); return 2
    with open(a.csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(render(summarize(rows, a.spend, a.days, a.target_saving,
                           reconciled=a.reconciled)))
    return 0

if __name__ == "__main__":
    sys.exit(main())
