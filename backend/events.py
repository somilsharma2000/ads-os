#!/usr/bin/env python3
"""Unified event dictionary + source-of-truth labels. Stdlib only.

Ek hi event naam har jagah (Google, Meta, WhatsApp, CRM, register) taaki
report mein "lead" ka matlab har platform par alag na ho. Platform jo
bhi kahe, sach Ads OS ke register/CRM se tay hota hai — isliye har event
ke saath source_of_truth aur label diya hai.

Labels (report ke har metric par):
- Actual: register/DB mein darj asal ghatna (booking, revenue entry).
- Estimated: assumption/rule se nikla number (saving check, threshold).
- Platform-reported: Google/Meta/GBP ne jo bataya; asal booking nahi.
- Attributed: kharch/credit kisi lead/booking par baanta gaya (CPL/CPB).
- Reconciled: payment/invoice/bank se mila liya gaya; bina milan ke
  ye label kabhi mat lagao.
"""
import math
from datetime import datetime

SOURCE_OF_TRUTH_LABELS = {
    "Actual": "Register/DB mein darj asal ghatna ya entry.",
    "Estimated": "Assumption ya rule se nikla number; asal maap nahi.",
    "Platform-reported": "Google/Meta/GBP ka bataya number; asal booking/revenue nahi.",
    "Attributed": "Kharch ya credit kisi lead/booking par baanta gaya hisaab.",
    "Reconciled": "Payment/invoice/bank record se mila liya gaya number.",
}

# order = funnel order. required_fields validate_event check karta hai.
EVENT_DICTIONARY = {
    "lead_created": {
        "meaning": "Naya enquiry aaya (call, WhatsApp, form) aur register mein darj hua.",
        "source_of_truth": "Ads OS lead register (leads table)",
        "label": "Actual",
        "required_fields": ["name", "phone", "source"],
        "optional_fields": ["service", "area", "gclid", "consent", "opt_in", "occurred_at"],
        "counts_as": "lead",
        "not_to_confuse_with": "Platform-reported clicks/directions/page-views lead NAHI hain.",
    },
    "lead_qualified": {
        "meaning": "Lead ne 4 sawal (service, price, area, time) mein score >= 45 liya; "
                   "asal booking abhi nahi hai.",
        "source_of_truth": "Ads OS lead score (register ke jawabon se)",
        "label": "Estimated",
        "required_fields": ["lead_id", "score"],
        "optional_fields": ["stage", "occurred_at"],
        "counts_as": "qualified_lead",
        "not_to_confuse_with": "Platform ka 'conversion' qualified lead nahi hota jab tak register confirm na kare.",
    },
    "call_connected": {
        "meaning": "Customer se asal baat hui (ring/missed call nahi).",
        "source_of_truth": "Staff/owner ka register note ya call log entry",
        "label": "Actual",
        "required_fields": ["lead_id"],
        "optional_fields": ["duration_seconds", "occurred_at", "notes"],
        "counts_as": "connected_call",
        "not_to_confuse_with": "GBP/Google ka 'call click' connected call NAHI hai (Platform-reported hai).",
    },
    "booking_confirmed": {
        "meaning": "Customer ne service/room aur samay pakka kiya; register mein booked darj hua.",
        "source_of_truth": "Ads OS lead register (booked flag + amount)",
        "label": "Actual",
        "required_fields": ["lead_id", "amount"],
        "optional_fields": ["service", "slot_at", "occurred_at"],
        "counts_as": "booking",
        "not_to_confuse_with": "WhatsApp par 'haan' bina register entry ke booking nahi maani jayegi.",
    },
    "customer_arrived": {
        "meaning": "Booked customer asal mein aaya (no-show nahi hua).",
        "source_of_truth": "Front-desk/staff ki register entry",
        "label": "Actual",
        "required_fields": ["lead_id"],
        "optional_fields": ["occurred_at", "notes"],
        "counts_as": "visit",
        "not_to_confuse_with": "Booking confirm hona arrival nahi hai; no-show alag gino.",
    },
    "revenue_recorded": {
        "meaning": "Customer se paisa mila aur amount register mein darj hua. "
                   "Bank/payment se milan ho tabhi Reconciled label milega.",
        "source_of_truth": "Ads OS register amount; Reconciled ke liye payment/invoice record",
        "label": "Actual",
        "required_fields": ["lead_id", "amount"],
        "optional_fields": ["currency", "payment_method", "reconciled", "occurred_at"],
        "counts_as": "revenue",
        "not_to_confuse_with": "Platform-reported conversion value revenue NAHI hai.",
    },
    "repeat_booking": {
        "meaning": "Purana customer dobara book kare; nayi lead nahi, repeat hai.",
        "source_of_truth": "Ads OS register (wahi phone/customer, dusri booking)",
        "label": "Actual",
        "required_fields": ["lead_id", "amount"],
        "optional_fields": ["previous_lead_id", "service", "occurred_at"],
        "counts_as": "booking",
        "not_to_confuse_with": "Repeat ko nayi ad lead ginne se CPL jhootha sasta dikhega.",
    },
}
EVENT_NAMES = tuple(EVENT_DICTIONARY)


def dictionary():
    """Poora dictionary API/report ke liye (copy, original mutate nahi hoga)."""
    return {
        "events": [{"name": name, **{k: (list(v) if isinstance(v, list) else v)
                                     for k, v in spec.items()}}
                   for name, spec in EVENT_DICTIONARY.items()],
        "source_of_truth_labels": dict(SOURCE_OF_TRUTH_LABELS),
    }


def get_event(name):
    spec = EVENT_DICTIONARY.get(str(name or "").strip())
    return {"name": str(name).strip(), **spec} if spec else None


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)


def validate_event(event_name, payload):
    """Event payload check karo. Returns {ok, errors, warnings, event}.
    Kuch save nahi karta; sirf batata hai ki event dictionary ke hisab
    se sahi hai ya nahi."""
    name = str(event_name or "").strip()
    errors, warnings = [], []
    spec = EVENT_DICTIONARY.get(name)
    if spec is None:
        return {"ok": False, "event": name or None,
                "errors": [f"unknown event: {name!r}; valid: {', '.join(EVENT_NAMES)}"],
                "warnings": []}
    if not isinstance(payload, dict):
        return {"ok": False, "event": name,
                "errors": ["payload object (dict) hona chahiye"], "warnings": []}
    for field in spec["required_fields"]:
        v = payload.get(field)
        if v is None or (isinstance(v, str) and not v.strip()):
            errors.append(f"{field} required hai ({name})")
    if "amount" in spec["required_fields"] and payload.get("amount") is not None:
        if not _is_number(payload["amount"]) or payload["amount"] <= 0:
            errors.append("amount > 0 number hona chahiye (Rs)")
    if name == "lead_qualified" and payload.get("score") is not None:
        if not _is_number(payload["score"]) or not 0 <= payload["score"] <= 100:
            errors.append("score 0-100 ke beech number hona chahiye")
        elif payload["score"] < 45:
            errors.append("score < 45 hai: ye lead_qualified nahi hai")
    if name == "lead_created" and payload.get("phone"):
        digits = "".join(c for c in str(payload["phone"]) if c.isdigit())
        if digits.startswith("91") and len(digits) == 12:
            digits = digits[2:]
        if len(digits) != 10 or digits[0] not in "6789":
            errors.append("phone valid 10-digit Indian mobile hona chahiye")
    if payload.get("duration_seconds") is not None:
        if not _is_number(payload["duration_seconds"]) \
                or payload["duration_seconds"] < 0:
            errors.append("duration_seconds >= 0 number hona chahiye")
    if payload.get("occurred_at"):
        try:
            datetime.fromisoformat(str(payload["occurred_at"]).replace("Z", "+00:00"))
        except ValueError:
            errors.append("occurred_at ISO date-time hona chahiye")
    if payload.get("currency") and str(payload["currency"]).upper() != "INR":
        warnings.append("currency INR nahi hai; report Rs mein hai, convert karke darj karo")
    if name == "revenue_recorded" and payload.get("reconciled") \
            and not payload.get("payment_method"):
        warnings.append("reconciled kaha gaya par payment_method nahi hai; "
                        "milan ka saboot rakho, warna label Actual hi rahega")
    unknown = sorted(set(payload) - set(spec["required_fields"])
                     - set(spec["optional_fields"]))
    if unknown:
        warnings.append(f"dictionary mein nahi hain ye fields: {', '.join(unknown)}")
    return {"ok": not errors, "event": name, "label": spec["label"],
            "source_of_truth": spec["source_of_truth"],
            "counts_as": spec["counts_as"],
            "errors": errors, "warnings": warnings}


def metric_labels(reconciled=False):
    """Report metrics ke source-of-truth labels (backend /report ke liye).
    reconciled=True sirf tab jab owner ne payment/invoice se milan kiya ho."""
    money = "Reconciled" if reconciled else "Actual"
    spend = "Reconciled" if reconciled else "Platform-reported"
    return {
        "leads": {"label": "Actual", "source": "lead register (leads table)"},
        "qualified": {"label": "Estimated",
                      "source": "lead score rule (>=45), register jawabon se"},
        "bookings": {"label": "Actual", "source": "lead register booked flag"},
        "revenue": {"label": money,
                    "source": "register amount" + (" + payment/invoice milan" if reconciled
                                                   else "; bank/payment se milan baki")},
        "spend": {"label": spend,
                  "source": "owner-entered spend rows" + (" + invoice milan" if reconciled
                                                          else " (platform se copy), invoice milan baki")},
        "cost_per_lead": {"label": "Attributed", "source": "spend / qualified leads"},
        "cost_per_booking": {"label": "Attributed", "source": "spend / bookings"},
        "saving_target_per_customer": {"label": "Estimated",
                                       "source": "owner ka assumption/target, maapa hua profit nahi"},
    }
