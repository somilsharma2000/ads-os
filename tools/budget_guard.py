#!/usr/bin/env python3
"""Budget cap + pacing + kill-rule guard. Stdlib only. Alerts only, no account change.
Usage: python3 tools/budget_guard.py --spend-today 4200 --cap 5000 --hour 18
       python3 tools/budget_guard.py --keyword-spend 900 --qualified 0 --target-cpl 300 --clicks 40
"""
import argparse, math, sys

def check_budget(spend_today, cap=5000, hour=None):
    alerts = []
    pct = 100 * spend_today / cap if cap else (100.0 if spend_today else 0)
    if spend_today > cap:
        alerts.append(f"STOP: spend ₹{spend_today:,.0f} cap ₹{cap:,.0f} se upar hai")
    elif pct >= 90:
        alerts.append(f"ALERT: cap ka {pct:.0f}% kharch ho gaya")
    elif pct >= 70:
        alerts.append(f"WATCH: cap ka {pct:.0f}% kharch")
    if hour is not None and 0 < hour < 24:
        expected = cap * hour / 24
        if spend_today > expected * 1.5 and spend_today <= cap:
            alerts.append(f"PACING: din ke {hour}:00 tak expected ₹{expected:,.0f}, asal ₹{spend_today:,.0f} — tez kharch")
    return {"spend_today": spend_today, "cap": cap, "pct_of_cap": round(pct, 1),
            "alerts": alerts or ["OK: cap ke andar"]}

def kill_check(keyword_spend, qualified_leads, target_cpl=300, clicks=0,
               min_clicks=30, multiple=3):
    """Kill only when spend >= multiple x target CPL, zero qualified, sample poora."""
    threshold = multiple * target_cpl
    if qualified_leads > 0:
        cpl = keyword_spend / qualified_leads
        if cpl > multiple * target_cpl:
            return {"verdict": "PAUSE-REVIEW", "reason": f"CPL ₹{cpl:,.0f} target ₹{target_cpl:,.0f} ke {multiple}x se upar"}
        return {"verdict": "KEEP", "reason": f"{qualified_leads} qualified lead, CPL ₹{cpl:,.0f}"}
    if keyword_spend < threshold:
        return {"verdict": "WAIT", "reason": f"spend ₹{keyword_spend:,.0f} < kill threshold ₹{threshold:,.0f}"}
    if clicks < min_clicks:
        return {"verdict": "WAIT-SAMPLE", "reason": f"clicks {clicks} < minimum sample {min_clicks}, jaldi kill mat karo"}
    return {"verdict": "PAUSE-REVIEW", "reason": f"₹{keyword_spend:,.0f} kharch, 0 qualified, sample poora — pause karke owner review"}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spend-today", type=float); p.add_argument("--cap", type=float, default=5000)
    p.add_argument("--hour", type=int)
    p.add_argument("--keyword-spend", type=float); p.add_argument("--qualified", type=int, default=0)
    p.add_argument("--target-cpl", type=float, default=300); p.add_argument("--clicks", type=int, default=0)
    a = p.parse_args(argv)
    for name, val in (("spend-today", a.spend_today), ("cap", a.cap),
                      ("keyword-spend", a.keyword_spend), ("target-cpl", a.target_cpl)):
        if val is not None and (not math.isfinite(val) or val < 0):
            print(f"Error: --{name} sahi number hona chahiye (>=0)"); return 2
    exit_code = 0
    if a.spend_today is not None:
        r = check_budget(a.spend_today, a.cap, a.hour)
        print(f"Spend ₹{r['spend_today']:,.0f} / cap ₹{r['cap']:,.0f} ({r['pct_of_cap']}%)")
        for x in r["alerts"]: print(" -", x)
        if any(x.startswith(("STOP", "ALERT")) for x in r["alerts"]): exit_code = 1
    if a.keyword_spend is not None:
        r = kill_check(a.keyword_spend, a.qualified, a.target_cpl, a.clicks)
        print(f"Kill check: {r['verdict']} — {r['reason']}")
        if r["verdict"] == "PAUSE-REVIEW": exit_code = 1
    if a.spend_today is None and a.keyword_spend is None:
        p.print_help(); return 2
    return exit_code

if __name__ == "__main__":
    sys.exit(main())
