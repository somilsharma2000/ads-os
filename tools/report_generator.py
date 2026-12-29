#!/usr/bin/env python3
"""Daily/weekly report from lead register CSV. Stdlib only.
Register columns: date,source,score,booking,amount,response_minutes
Usage: python3 tools/report_generator.py register.csv --spend 9100 --days 7
Money truth: bookings + revenue from register, ad spend supplied by owner.
"""
import argparse, csv, math, statistics, sys

def _num(v, default=0.0):
    try: return float(str(v).replace(",", "").replace("₹", "").strip() or default)
    except ValueError: return default

def summarize(rows, ad_spend, days=1, target_saving=300):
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
    }

def render(s):
    def v(x, suffix=""): return "n/a (data nahi)" if x is None else f"{x}{suffix}"
    lines = [
        f"Report ({s['days']} din)", "=" * 32,
        f"Leads: {s['leads']}  Qualified: {s['qualified_leads']}  Bookings: {s['bookings']}",
        f"Revenue: ₹{s['revenue_inr']:,.0f}  Ad spend: ₹{s['ad_spend_inr']:,.0f}",
        f"Cost/qualified lead: ₹{v(s['cost_per_qualified_lead_inr'])}",
        f"Cost/booking: ₹{v(s['cost_per_booking_inr'])}  Avg ticket: ₹{v(s['avg_ticket_inr'])}",
        f"Booking rate: {v(s['booking_rate_pct'], '%')}  Median response: {v(s['median_response_minutes'], ' min')}",
        f"₹{s['target_saving_per_customer_inr']} saving target (assumption-based): "
        + ("n/a" if s["saving_target_met_assumption_based"] is None
           else "MET" if s["saving_target_met_assumption_based"] else "NOT MET"),
        "Note: directions/page-views lead nahi hain. Booking register hi sach hai.",
    ]
    return "\n".join(lines)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv"); p.add_argument("--spend", type=float, required=True)
    p.add_argument("--days", type=int, default=1)
    p.add_argument("--target-saving", type=float, default=300)
    a = p.parse_args(argv)
    if not math.isfinite(a.spend) or a.spend < 0 or a.days < 1:
        print("Error: --spend >=0 aur --days >=1 hona chahiye"); return 2
    with open(a.csv, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(render(summarize(rows, a.spend, a.days, a.target_saving)))
    return 0

if __name__ == "__main__":
    sys.exit(main())
