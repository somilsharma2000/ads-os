"""Ads OS operations layer: notifications, scheduler, backup/restore, roles,
review requests, follow-up sequences, offline conversion export, data quality.
Stdlib only. Nothing here sends a real message: notifications/follow-ups/reviews
are queued drafts until an official channel (WhatsApp Cloud etc.) is connected
with owner approval. No fake 'sent' status, ever.
"""
import csv, hashlib, hmac, io, json, math, os, secrets, sqlite3
from datetime import datetime, timedelta, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS notifications(
 id INTEGER PRIMARY KEY, client_id TEXT DEFAULT 'default', kind TEXT, title TEXT,
 detail TEXT, severity TEXT DEFAULT 'info', dedup_key TEXT UNIQUE,
 status TEXT DEFAULT 'queued', created_at TEXT DEFAULT CURRENT_TIMESTAMP, acked_at TEXT);
CREATE TABLE IF NOT EXISTS jobs(
 id INTEGER PRIMARY KEY, name TEXT UNIQUE, schedule TEXT, enabled INTEGER DEFAULT 1,
 last_run_at TEXT, last_result TEXT, next_run_at TEXT);
CREATE TABLE IF NOT EXISTS users(
 id INTEGER PRIMARY KEY, name TEXT, role TEXT, token_hash TEXT UNIQUE,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS review_requests(
 id INTEGER PRIMARY KEY, lead_id INTEGER, channel TEXT DEFAULT 'whatsapp_draft',
 message TEXT, status TEXT DEFAULT 'draft', reply_draft TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP, sent_at TEXT, replied_at TEXT);
CREATE TABLE IF NOT EXISTS followups(
 id INTEGER PRIMARY KEY, lead_id INTEGER, step TEXT, due_at TEXT, message TEXT,
 requires_opt_in INTEGER DEFAULT 1, opt_in INTEGER DEFAULT 0,
 status TEXT DEFAULT 'draft', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""
LEAD_COLUMNS = {"assigned_to": "TEXT", "gclid": "TEXT", "consent": "INTEGER DEFAULT 0",
                "source": "TEXT", "responded_at": "TEXT", "opt_in": "INTEGER DEFAULT 0",
                "client_uid": "TEXT", "updated_at": "TEXT"}
NOTIF_COLUMNS = {"attempts": "INTEGER DEFAULT 0", "next_retry_at": "INTEGER DEFAULT 0",
                 "last_error": "TEXT", "sent_at": "TEXT"}
ROLES = ("owner", "staff", "client")
# role -> allowed (method-prefix groups). Owner: everything.
ROLE_PERMS = {
    "staff": {"leads_read", "leads_write", "report", "notifications", "reviews", "followups"},
    "client": {"report"},
}

def ensure_tables(db):
    db.conn.executescript(SCHEMA)
    cols = {r[1] for r in db.conn.execute("PRAGMA table_info(leads)")}
    for name, typ in LEAD_COLUMNS.items():
        if name not in cols:
            db.conn.execute(f"ALTER TABLE leads ADD COLUMN {name} {typ}")
    db.conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_leads_client_uid "
                    "ON leads(client_uid) WHERE client_uid IS NOT NULL")
    db.conn.commit()
    ensure_notifications_queue(db)

def ensure_notifications_queue(db):
    """Notification retry columns (worker ke liye). Purani DB par bhi chalega."""
    db.conn.executescript(SCHEMA)
    cols = {r[1] for r in db.conn.execute("PRAGMA table_info(notifications)")}
    for name, typ in NOTIF_COLUMNS.items():
        if name not in cols:
            db.conn.execute(f"ALTER TABLE notifications ADD COLUMN {name} {typ}")
    db.conn.commit()

# ---------- notifications (queued, never fake-sent) ----------
def notify(db, kind, title, detail="", severity="info", dedup_key=None):
    ensure_tables(db)
    if dedup_key and db.rows("SELECT id FROM notifications WHERE dedup_key=?", (dedup_key,)):
        return None  # same alert dobara nahi
    cur = db.q("INSERT INTO notifications(kind,title,detail,severity,dedup_key) VALUES(?,?,?,?,?)",
               (kind, title, detail, severity, dedup_key))
    return cur.lastrowid

def budget_alert(db, spent, cap, day=None):
    """Budget state par notification, ek din mein ek state ek hi baar."""
    pct = spent / cap * 100 if cap else 0
    state = "STOP" if pct >= 100 else "ALERT" if pct >= 90 else "WATCH" if pct >= 70 else "OK"
    if state == "OK":
        return state, None
    day = day or datetime.now().date().isoformat()
    nid = notify(db, "budget", f"Budget {state}: ₹{spent:.0f}/₹{cap:.0f} ({pct:.0f}%)",
                 "Cap rule: WATCH 70 / ALERT 90 / STOP 100. Spend owner check kare.",
                 "critical" if state == "STOP" else "warn", f"budget-{day}-{state}")
    return state, nid

# ---------- roles ----------
def create_user(db, name, role):
    if role not in ROLES:
        raise ValueError(f"role must be one of {ROLES}")
    ensure_tables(db)
    token = secrets.token_urlsafe(24)
    db.q("INSERT INTO users(name,role,token_hash) VALUES(?,?,?)",
         (name, role, hashlib.sha256(token.encode()).hexdigest()))
    db.log("owner", "user.create", f"{name} {role}")
    return token  # sirf ek baar dikhega, DB mein hash hai

def user_for_token(db, token, owner_token=None):
    """Token se {name, role}. Staff ka name hi assigned_to se milta hai —
    staff sirf apni assigned lead dekhega/badlega."""
    if owner_token and token and hmac.compare_digest(str(token), str(owner_token)):
        return {"name": "owner", "role": "owner"}
    if not token:
        return None
    ensure_tables(db)
    rows = db.rows("SELECT name, role FROM users WHERE token_hash=?",
                   (hashlib.sha256(token.encode()).hexdigest(),))
    return rows[0] if rows else None

def role_for_token(db, token, owner_token=None):
    u = user_for_token(db, token, owner_token)
    return u["role"] if u else None

def allowed(role, perm):
    return role == "owner" or perm in ROLE_PERMS.get(role, set())

# ---------- review requests (neutral ask, draft only) ----------
REVIEW_MSG = ("Namaste {name} ji, aapke visit ke liye dhanyavaad. "
              "Agar samay mile to Google par apna anubhav likh dijiye — "
              "achha ya bura, jo sach hai wahi. Review link: {link}")
def create_review_request(db, lead_id, review_link):
    ensure_tables(db)
    lead = db.rows("SELECT * FROM leads WHERE id=?", (lead_id,))
    if not lead:
        raise ValueError("lead not found")
    lead = lead[0]
    if not lead["booked"]:
        raise ValueError("review sirf booked/visited customer se maango")
    msg = REVIEW_MSG.format(name=lead["name"], link=review_link)
    cur = db.q("INSERT INTO review_requests(lead_id,message) VALUES(?,?)", (lead_id, msg))
    return {"id": cur.lastrowid, "status": "draft", "message": msg,
            "note": "Draft hai. Bhejna owner-approved channel se hi hoga; fake/gated review kabhi nahi."}

# ---------- follow-up sequences (opt-in gate) ----------
SEQUENCE = [("booking_reminder", 0, "Namaste {name} ji, aapki booking confirm hai. Location pin aur samay yahi rahega. Kuch badalna ho to reply kar dijiye."),
            ("next_day_check", 1, "Namaste {name} ji, kal ka anubhav kaisa raha? Koi dikkat ho to bataiye, hum sudharenge."),
            ("reactivation_35d", 35, "Namaste {name} ji, kuch samay ho gaya. Jab bhi zaroorat ho, hum yahin hain — price list bhej dun?")]
def schedule_followups(db, lead_id, start=None):
    ensure_tables(db)
    lead = db.rows("SELECT * FROM leads WHERE id=?", (lead_id,))
    if not lead:
        raise ValueError("lead not found")
    lead = lead[0]
    start = start or datetime.now(timezone.utc)
    made = []
    for step, days, tpl in SEQUENCE:
        due = (start + timedelta(days=days)).isoformat()
        cur = db.q("INSERT INTO followups(lead_id,step,due_at,message,opt_in) VALUES(?,?,?,?,?)",
                   (lead_id, step, due, tpl.format(name=lead["name"]), int(bool(lead.get("opt_in")))))
        made.append({"id": cur.lastrowid, "step": step, "due_at": due})
    return made

def due_followups(db, now=None):
    """Due drafts — opt-in bina reactivation kabhi due nahi mana jayega."""
    ensure_tables(db)
    now = (now or datetime.now(timezone.utc)).isoformat()
    rows = db.rows("SELECT * FROM followups WHERE status='draft' AND due_at<=? ORDER BY due_at", (now,))
    return [r for r in rows if r["step"] == "booking_reminder" or r["opt_in"]]

# ---------- offline conversion export (Google format, consent gate) ----------
def offline_conversion_csv(db, conversion_name="Booking"):
    ensure_tables(db)
    leads = db.rows("SELECT * FROM leads WHERE booked=1")
    out, skipped = io.StringIO(), 0
    w = csv.writer(out)
    w.writerow(["Google Click ID", "Conversion Name", "Conversion Time",
                "Conversion Value", "Conversion Currency"])
    for l in leads:
        if not l.get("gclid") or not l.get("consent"):
            skipped += 1
            continue  # bina click-id/consent upload nahi
        w.writerow([l["gclid"], conversion_name, l["created_at"],
                    l["amount"] or 0, "INR"])
    return out.getvalue(), skipped

# ---------- backup / restore ----------
def backup(db, dest):
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    target = sqlite3.connect(dest)
    with target:
        db.conn.backup(target)
    target.close()
    digest = hashlib.sha256(open(dest, "rb").read()).hexdigest()
    manifest = {"file": os.path.basename(dest), "sha256": digest,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "tables": [r[0] for r in db.conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]}
    with open(dest + ".manifest.json", "w") as f:
        json.dump(manifest, f, indent=1)
    return manifest

def verify_backup(path):
    manifest = json.load(open(path + ".manifest.json"))
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != manifest["sha256"]:
        return {"ok": False, "error": "checksum mismatch — backup kharab hai"}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in manifest["tables"] if not t.startswith("sqlite_")}
    conn.close()
    return {"ok": True, "counts": counts, "created_at": manifest["created_at"]}

# ---------- data quality ----------
def data_quality(db):
    ensure_tables(db)
    leads = db.rows("SELECT * FROM leads")
    phones = {}
    for l in leads:
        p = "".join(c for c in str(l["phone"] or "") if c.isdigit())[-10:]
        phones.setdefault(p, []).append(l["id"])
    return {
        "total_leads": len(leads),
        "duplicate_phones": {p: ids for p, ids in phones.items() if p and len(ids) > 1},
        "no_status": sum(1 for l in leads if not l["status"] or l["status"] == "new"),
        "booked_without_amount": sum(1 for l in leads if l["booked"] and not l["amount"]),
        "missing_source": sum(1 for l in leads if not l.get("source")),
        "data_adhoora": bool(leads) and any(not l.get("source") for l in leads),
    }

def response_time_median(db):
    ensure_tables(db)
    rows = db.rows("SELECT created_at, responded_at FROM leads WHERE responded_at IS NOT NULL")
    mins = []
    for r in rows:
        try:
            a = datetime.fromisoformat(str(r["created_at"]).replace(" ", "T"))
            b = datetime.fromisoformat(str(r["responded_at"]).replace(" ", "T"))
            mins.append((b - a).total_seconds() / 60)
        except ValueError:
            continue
    if not mins:
        return {"median_minutes": None, "sample": 0, "benchmark": "MISSING — 30 din data se banege"}
    mins.sort()
    return {"median_minutes": round(mins[len(mins)//2], 1), "sample": len(mins),
            "target_minutes": 5, "red_flag_minutes": 60}
