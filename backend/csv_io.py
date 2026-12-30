"""Ads OS CSV import/export. Stdlib only.
Import: lead register CSV (name,phone,service_match,price_accepted,area_match,
time_ready,notes,booked,amount,source,assigned_to,opt_in,consent,gclid).
Har row validate hoti hai; galat row skip + wajah, chup-chaap import nahi.
Duplicate phone (last 10 digit) skip hota hai taaki ek lead do baar na ghuse.
Export: leads / competitors CSV download ke liye.
"""
import csv, io, math, re
from backend import ops
from tools.lead_scorer import score_lead

LEAD_FIELDS = ["id", "name", "phone", "service_match", "price_accepted", "area_match",
               "time_ready", "notes", "score", "stage", "status", "booked", "amount",
               "source", "assigned_to", "opt_in", "consent", "created_at"]
COMP_FIELDS = ["id", "name", "price", "rating", "reviews", "offer", "seen_at"]
ALIASES = {"service": "service_match", "price": "price_accepted", "area": "area_match",
           "time": "time_ready", "money": "amount", "mobile": "phone",
           "customer": "name", "assigned": "assigned_to"}
YES = {"yes", "y", "true", "1", "haan", "ha"}

def _norm_header(h):
    h = re.sub(r"[^a-z0-9]+", "_", str(h or "").strip().lower()).strip("_")
    return ALIASES.get(h, h)

def _phone10(v):
    d = re.sub(r"\D", "", str(v or ""))
    if d.startswith("91") and len(d) == 12:
        d = d[2:]
    return d

def _yes(v):
    return str(v or "").strip().lower() in YES

def _choice(v):
    v = str(v or "unknown").strip().lower()
    if v in YES:
        return "yes"
    if v in ("no", "n", "false", "0", "nahi"):
        return "no"
    return "unknown"

def import_leads_csv(db, text, default_assigned=None, force_assigned=None, trusted=False):
    """Returns {imported, skipped, errors:[{row,error}]}. Row numbers 2-based
    (header row 1) taaki user sheet mein wahi line dekh sake."""
    ops.ensure_tables(db)
    reader = csv.DictReader(io.StringIO(text or ""))
    if not reader.fieldnames:
        return {"imported": 0, "skipped": 0, "errors": [{"row": 1, "error": "CSV khaali hai / header nahi mila"}]}
    headers = {_norm_header(h): h for h in reader.fieldnames if h}
    if "name" not in headers and "phone" not in headers:
        return {"imported": 0, "skipped": 0,
                "errors": [{"row": 1, "error": "header mein name ya phone column chahiye"}]}
    existing = {_phone10(r["phone"]) for r in db.rows("SELECT phone FROM leads")}
    imported = skipped = 0
    errors = []
    for i, raw in enumerate(reader, start=2):
        row = {_norm_header(k): (v.strip() if isinstance(v, str) else v)
               for k, v in raw.items() if k}
        name = str(row.get("name") or "").strip()
        phone = _phone10(row.get("phone"))
        if not name and not phone:
            continue  # khaali line
        if len(phone) != 10 or phone[0] not in "6789":
            skipped += 1
            errors.append({"row": i, "error": "sahi 10-digit mobile number chahiye"})
            continue
        if phone in existing:
            skipped += 1
            errors.append({"row": i, "error": "duplicate phone — lead pehle se hai"})
            continue
        try:
            amount = float(row.get("amount") or 0)
            if not math.isfinite(amount) or amount < 0:
                raise ValueError("amount")
        except ValueError:
            skipped += 1
            errors.append({"row": i, "error": "amount number hona chahiye"})
            continue
        d = {"name": name or "(name nahi)", "phone": phone,
             "service_match": _choice(row.get("service_match")),
             "price_accepted": _choice(row.get("price_accepted")),
             "area_match": _choice(row.get("area_match")),
             "time_ready": _choice(row.get("time_ready")),
             "notes": str(row.get("notes") or "")}
        s = score_lead(d)
        booked = 1 if _yes(row.get("booked")) else 0
        db.q("INSERT INTO leads(name,phone,service_match,price_accepted,area_match,time_ready,"
             "notes,score,stage,reason,booked,amount,source,assigned_to,opt_in,consent,gclid) "
             "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
             (d["name"], phone, d["service_match"], d["price_accepted"], d["area_match"],
              d["time_ready"], d["notes"], s["score"], s["stage"], s["reason"], booked,
              amount if booked else 0, row.get("source") or "csv-import",
              force_assigned or row.get("assigned_to") or default_assigned,
              1 if trusted and _yes(row.get("opt_in")) else 0,
              1 if trusted and _yes(row.get("consent")) else 0,
              (row.get("gclid") or None) if trusted else None))
        existing.add(phone)
        imported += 1
    db.log("api", "leads.import_csv", f"imported={imported} skipped={skipped}")
    return {"imported": imported, "skipped": skipped, "errors": errors[:50]}

def _safe_cell(v):
    # Spreadsheet formula injection rok: = + - @ se shuru cell ko text banao.
    if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + v
    return v

def export_csv(db, kind):
    ops.ensure_tables(db)
    if kind == "leads":
        fields, rows = LEAD_FIELDS, db.rows("SELECT * FROM leads ORDER BY id")
    elif kind == "competitors":
        fields, rows = COMP_FIELDS, db.rows("SELECT * FROM competitors ORDER BY id")
    else:
        raise ValueError("kind leads ya competitors ho")
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow({f: _safe_cell(r.get(f)) for f in fields})
    return out.getvalue()
