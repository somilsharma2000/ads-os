#!/usr/bin/env python3
"""Cross-platform (Google + Meta) budget guard. Stdlib only, no live API.

Sach / rules:
- Ek hi combined daily cap hai (default Rs 5,000). Google alag + Meta alag
  cap NAHI hai; dono ka spend jod kar cap se compare hota hai.
- Platform daily budget hard cap nahi hota: planning assumption hai ki
  Google ek din mein nominal daily budget ka 2x tak aur Meta 1.75x tak
  kharch kar sakta hai (overspend risk). Isliye "operational threshold"
  (safe nominal budget) cap se neeche rakha jata hai:
      operational_threshold = cap / weighted_overspend_multiplier
  Weighted multiplier planned-budget split se banta hai; split na mile to
  aaj ke spend mix se; kuch bhi na mile to conservative 2.0 (Google wala).
  Bacha hua hissa "reserve" hai — woh kharch karne ke liye nahi, overspend
  shock absorb karne ke liye hai.
- State (cap ke against): OK <70%, WATCH >=70%, ALERT >=90%, STOP >=100%.
  operational_state wahi thresholds operational threshold ke against hai,
  taaki warning cap breach se pehle mile.
- Emergency pause sirf PROPOSAL hai. Ye module kabhi khud campaign pause
  nahi karta, koi live API call nahi karta. Proposal owner approval
  (/approvals) ke baad hi aage badhega, aur execute bhi owner-approved
  channel se hoga. auto_execute hamesha False hai.
"""
import math

DEFAULT_CAP = 5000.0
PLATFORMS = ("google", "meta", "other")
OVERSPEND_MULTIPLIER = {"google": 2.0, "meta": 1.75, "other": 1.0}
_ALIASES = {
    "google": "google", "google_ads": "google", "googleads": "google",
    "gads": "google", "adwords": "google", "search": "google",
    "meta": "meta", "meta_ads": "meta", "facebook": "meta", "fb": "meta",
    "instagram": "meta", "ig": "meta",
    "other": "other", "offline": "other", "manual": "other",
}
_SEVERITY = {"OK": 0, "WATCH": 1, "ALERT": 2, "STOP": 3}


def normalize_platform(value, default=None):
    """'google_ads'/'facebook' jaise naam ko google/meta/other mein badlo.
    Unknown naam par default wapas (default None ho to None) — guess nahi."""
    if value is None:
        return default
    key = str(value).strip().lower().replace("-", "_").replace(" ", "_")
    if not key:
        return default
    return _ALIASES.get(key, default)


def _money(value, name):
    if isinstance(value, bool):
        raise ValueError(f"{name} number hona chahiye")
    try:
        v = float(value or 0)
    except (TypeError, ValueError):
        raise ValueError(f"{name} number hona chahiye")
    if not math.isfinite(v) or v < 0:
        raise ValueError(f"{name} >= 0 aur finite hona chahiye")
    return round(v, 2)


def _state_for(amount, limit):
    if limit <= 0:
        return "STOP" if amount > 0 else "OK"
    pct = amount / limit * 100
    return "STOP" if pct >= 100 else "ALERT" if pct >= 90 else \
        "WATCH" if pct >= 70 else "OK"


def weighted_multiplier(google, meta):
    """Split (budget ya spend) ke hisab se weighted overspend multiplier.
    Split khaali ho to conservative sabse bada multiplier (2.0)."""
    total = google + meta
    if total <= 0:
        return max(OVERSPEND_MULTIPLIER["google"], OVERSPEND_MULTIPLIER["meta"])
    return (google * OVERSPEND_MULTIPLIER["google"]
            + meta * OVERSPEND_MULTIPLIER["meta"]) / total


def operational_threshold(cap=DEFAULT_CAP, google=0.0, meta=0.0):
    """Safe nominal combined daily budget: worst-case overspend par bhi
    cap ke andar rahe. google/meta = planned split (ya spend mix)."""
    cap = _money(cap, "cap")
    if cap <= 0:
        raise ValueError("cap > 0 hona chahiye")
    return round(cap / weighted_multiplier(_money(google, "google"),
                                           _money(meta, "meta")), 2)


def emergency_pause_proposal(status):
    """Pause ka proposal object. Execute kabhi nahi — approval gate pehle.
    ALERT/STOP (cap ya operational) par hi proposal banta hai, warna None."""
    if _SEVERITY[status["action_state"]] < _SEVERITY["ALERT"]:
        return None
    platforms = [p for p in ("google", "meta")
                 if status["spend_by_platform"].get(p, 0) > 0
                 or (status.get("planned_budgets") or {}).get(p, 0) > 0]
    return {
        "type": "emergency_pause",
        "status": "proposal_only",
        "requires_approval": True,
        "approval_endpoint": "/approvals",
        "auto_execute": False,
        "executed": False,
        "platforms_to_pause": platforms or ["google", "meta"],
        "reason": (f"Combined spend Rs {status['combined_spend']:,.0f} / cap "
                   f"Rs {status['cap']:,.0f} ({status['pct_of_cap']}%), "
                   f"operational threshold Rs {status['operational_threshold']:,.0f} "
                   f"({status['pct_of_operational']}%). Owner approve kare tabhi "
                   "pause hoga; system khud pause nahi karega."),
        "note": "Proposal only hai. Koi live API call nahi hua, campaign abhi chalu hai.",
    }


def cross_platform_status(google_spend=0.0, meta_spend=0.0, other_spend=0.0,
                          cap=DEFAULT_CAP, google_budget=None, meta_budget=None):
    """Combined spend vs cap + headroom/reserve + states + pause proposal.

    google_budget/meta_budget = nominal daily budgets jo platform par set
    hain (agar pata hon). Unse worst-case exposure aur operational
    threshold ka split banta hai; na hon to aaj ka spend mix use hota hai.
    """
    cap = _money(cap, "cap")
    if cap <= 0:
        raise ValueError("cap > 0 hona chahiye")
    spend = {"google": _money(google_spend, "google_spend"),
             "meta": _money(meta_spend, "meta_spend"),
             "other": _money(other_spend, "other_spend")}
    combined = round(sum(spend.values()), 2)
    planned = None
    if google_budget is not None or meta_budget is not None:
        planned = {"google": _money(google_budget, "google_budget"),
                   "meta": _money(meta_budget, "meta_budget")}
        split, basis = planned, "planned_budgets"
    elif spend["google"] + spend["meta"] > 0:
        split, basis = spend, "spend_mix"
    else:
        split, basis = {"google": 0.0, "meta": 0.0}, "conservative_default"
    mult = weighted_multiplier(split["google"], split["meta"])
    operational = round(cap / mult, 2)
    worst_case = None
    if planned is not None:
        worst_case = round(planned["google"] * OVERSPEND_MULTIPLIER["google"]
                           + planned["meta"] * OVERSPEND_MULTIPLIER["meta"]
                           + spend["other"], 2)
    state = _state_for(combined, cap)
    operational_state = _state_for(combined, operational)
    action_state = max((state, operational_state), key=_SEVERITY.get)
    # Safe nominal budget ka split: operational threshold ko split ke ratio
    # mein baanto (split na ho to poora Google-conservative rakho).
    split_total = split["google"] + split["meta"]
    if split_total > 0:
        safe = {p: round(operational * split[p] / split_total, 2)
                for p in ("google", "meta")}
    else:
        safe = {"google": operational, "meta": 0.0}
    status = {
        "cap": cap,
        "combined_spend": combined,
        "spend_by_platform": spend,
        "pct_of_cap": round(combined / cap * 100, 1),
        "headroom_to_cap": round(cap - combined, 2),
        "operational_threshold": operational,
        "pct_of_operational": round(combined / operational * 100, 1) if operational else 0.0,
        "headroom_to_operational": round(operational - combined, 2),
        "reserve": round(cap - operational, 2),
        "reserve_note": ("Reserve overspend shock ke liye hai (Google 2x / Meta 1.75x "
                         "planning assumption), kharch karne ke liye nahi."),
        "overspend_multiplier": dict(OVERSPEND_MULTIPLIER),
        "weighted_multiplier": round(mult, 4),
        "threshold_basis": basis,
        "safe_nominal_budget_by_platform": safe,
        "planned_budgets": planned,
        "worst_case_exposure": worst_case,
        "worst_case_over_cap": (round(worst_case - cap, 2)
                                if worst_case is not None and worst_case > cap else
                                0.0 if worst_case is not None else None),
        "state": state,
        "operational_state": operational_state,
        "action_state": action_state,
        # Planned nominal budget ka worst-case cap se upar ho to spend 0
        # par bhi explicit warning (state OK dekh kar galti na ho).
        "budget_plan_state": (None if worst_case is None else
                              "UNSAFE" if worst_case > cap else "OK"),
        "warnings": ([f"Planned budget ka worst-case Rs {worst_case:,.0f} "
                      f"cap Rs {cap:,.0f} se Rs {worst_case - cap:,.0f} upar hai "
                      "(Google 2x / Meta 1.75x planning assumption). "
                      "Nominal budget ghatao ya cap par owner faisla lo."]
                     if worst_case is not None and worst_case > cap else []),
        "source_of_truth": {"combined_spend": "Platform-reported",
                            "cap": "Actual",
                            "operational_threshold": "Estimated",
                            "worst_case_exposure": "Estimated"},
    }
    status["emergency_pause_proposal"] = emergency_pause_proposal(status)
    return status


# ---------- spend table: platform column (safe migration) ----------
def ensure_spend_schema(db):
    """Purani DB mein spend.platform column jodo aur channel se backfill karo.
    Idempotent hai; data delete/overwrite nahi hota. Nayi DB mein column
    db.py SCHEMA se pehle se hota hai, tab ye sirf backfill check karta hai."""
    cols = {r[1] for r in db.conn.execute("PRAGMA table_info(spend)")}
    if not cols:
        return False  # spend table hi nahi (db.py SCHEMA banayega)
    if "platform" not in cols:
        db.conn.execute("ALTER TABLE spend ADD COLUMN platform TEXT")
    db.conn.execute(
        "UPDATE spend SET platform = CASE "
        "WHEN lower(COALESCE(channel,'')) IN ('google','google_ads','googleads','gads','adwords','search') THEN 'google' "
        "WHEN lower(COALESCE(channel,'')) IN ('meta','meta_ads','facebook','fb','instagram','ig') THEN 'meta' "
        "ELSE 'other' END "
        "WHERE platform IS NULL OR platform = ''")
    db.conn.commit()
    return True


def spend_by_platform(db, date=None):
    """Ek din (default aaj, localtime) ka spend platform-wise. Legacy rows
    jinka platform khaali hai, channel se bucket hote hain."""
    ensure_spend_schema(db)
    if date:
        rows = db.rows("SELECT platform, channel, COALESCE(SUM(amount),0) s "
                       "FROM spend WHERE date=? GROUP BY platform, channel", (date,))
    else:
        rows = db.rows("SELECT platform, channel, COALESCE(SUM(amount),0) s "
                       "FROM spend WHERE date=date('now','localtime') "
                       "GROUP BY platform, channel")
    out = {"google": 0.0, "meta": 0.0, "other": 0.0}
    for r in rows:
        platform = normalize_platform(r.get("platform")) \
            or normalize_platform(r.get("channel"), default="other")
        out[platform] = round(out[platform] + float(r["s"] or 0), 2)
    return out


def status_from_db(db, cap=DEFAULT_CAP, date=None,
                   google_budget=None, meta_budget=None):
    spend = spend_by_platform(db, date=date)
    status = cross_platform_status(spend["google"], spend["meta"], spend["other"],
                                   cap=cap, google_budget=google_budget,
                                   meta_budget=meta_budget)
    status["date"] = date or "today (localtime)"
    return status


def propose_emergency_pause(db, status):
    """Proposal ko approvals queue mein daalo (pending). Ye execution NAHI
    hai: owner /approvals/<id>/decide se approve karega, phir bhi pause
    owner-approved channel se manually/API se hoga. Ek hi pending proposal
    dobara nahi banta (dedup). Proposal na bane to (None, reason)."""
    proposal = status.get("emergency_pause_proposal") or emergency_pause_proposal(status)
    if proposal is None:
        return None, "state ALERT/STOP nahi hai, proposal ki zaroorat nahi"
    title = "Emergency pause proposal (cross-platform budget)"
    existing = db.rows("SELECT id FROM approvals WHERE title=? AND status='pending'",
                       (title,))
    if existing:
        return existing[0]["id"], "pending proposal pehle se hai (duplicate nahi banaya)"
    cur = db.q("INSERT INTO approvals(title,detail) VALUES(?,?)",
               (title, proposal["reason"] + " Platforms: "
                + ", ".join(proposal["platforms_to_pause"])
                + ". Approval ke bina pause NAHI hoga (auto-execute band hai)."))
    db.log("budget_guard_x", "emergency_pause.proposed", cur.lastrowid)
    return cur.lastrowid, "proposal pending hai, owner approval ka intezaar"
