#!/usr/bin/env python3
"""Ads OS Integrations — connectors registry + webhook receiver/queue.
Stdlib only. Koi real credential yahan NAHI hai: sirf env var ke NAAM hain.
Sach: abhi koi live API juda nahi hai. Registry + webhook plumbing ready hai,
live connect tab hoga jab owner approval/token dega aur verify test pass hoga.
Status kabhi khud 'connected' nahi banta — env bharne se sirf 'pending' hota hai,
'connected' sirf live verify ke baad owner/code set karega.
"""
import hashlib, hmac, json, os, time

STATUSES = ("not_connected", "pending", "connected", "error")
MAX_WEBHOOK_BYTES = 262144          # 256 KB, isse bada payload reject
MAX_ATTEMPTS = 5                    # queue job itni baar try, phir dead
NOT_VERIFIED = "NOT VERIFIED - provider ke official docs se check karo"

# Har connector: auth type, chahiye approvals/tokens (env naam only),
# capabilities read/write, rate limit (hamara internal cap + provider note).
CONNECTORS = [
    {
        "id": "google_ads", "name": "Google Ads", "phase": 2,
        "auth_type": "oauth2 + developer_token",
        "required_env": ["GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_CLIENT_ID",
                         "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN",
                         "GOOGLE_ADS_CUSTOMER_ID"],
        "approvals": ["Google Ads API developer token (Basic Access) approval",
                      "OAuth consent screen + owner Google account consent",
                      "Customer ID ka access (MCC se link ho to MCC approval)"],
        "capabilities": {"read": ["campaigns", "spend", "clicks", "conversions", "keywords"],
                         "write": ["budget_change (approval gate ke baad)", "pause/enable campaign (approval gate ke baad)"]},
        "rate_limits": {"internal_per_minute": 30, "provider": NOT_VERIFIED,
                        "note": "Quota developer token access level par depend karta hai"},
        "webhook_events": ["lead_form_submission"],
    },
    {
        "id": "meta_ads", "name": "Meta Ads (Facebook/Instagram)", "phase": 2,
        "auth_type": "oauth2 (Meta app) + long-lived access token",
        "required_env": ["META_APP_ID", "META_APP_SECRET", "META_ACCESS_TOKEN", "META_AD_ACCOUNT_ID"],
        "approvals": ["Meta app banana + Business Manager access",
                      "App Review: ads_management / ads_read permission",
                      "Business verification (bade spend par)"],
        "capabilities": {"read": ["campaigns", "spend", "results", "audiences"],
                         "write": ["campaign create PAUSED (approval gate ke baad)", "budget change (approval gate ke baad)"]},
        "rate_limits": {"internal_per_minute": 30, "provider": NOT_VERIFIED,
                        "note": "Meta rate limit app + ad account dono par lagta hai"},
        "webhook_events": ["leadgen", "ad_account_update"],
    },
    {
        "id": "gbp", "name": "Google Business Profile (GBP)", "phase": 3,
        "auth_type": "oauth2",
        "required_env": ["GBP_CLIENT_ID", "GBP_CLIENT_SECRET", "GBP_REFRESH_TOKEN", "GBP_LOCATION_ID"],
        "approvals": ["Profile verified hona chahiye (video verification owner karega)",
                      "GBP API Basic Access approval (verified profile 60+ din purana + website listed)",
                      "Owner Google account consent"],
        "capabilities": {"read": ["profile", "reviews", "insights (calls/directions)"],
                         "write": ["review reply DRAFT (human approval ke baad post)", "post create (approval gate ke baad)"]},
        "rate_limits": {"internal_per_minute": 10, "provider": NOT_VERIFIED,
                        "note": "Q&A API band ho chuki hai, uspar plan mat banao"},
        "webhook_events": [],  # GBP ka apna webhook nahi; polling hoga
    },
    {
        "id": "ga4", "name": "Google Analytics 4 (GA4)", "phase": 2,
        "auth_type": "oauth2 ya service_account",
        "required_env": ["GA4_PROPERTY_ID", "GA4_CREDENTIALS_PATH"],
        "approvals": ["GA4 property par Viewer access usi Google account/service account ko",
                      "Google Cloud project mein Analytics Data API enable"],
        "capabilities": {"read": ["sessions", "conversions", "landing page report"],
                         "write": []},
        "rate_limits": {"internal_per_minute": 20, "provider": NOT_VERIFIED,
                        "note": "Sirf read hai, write capability jaan-boojh kar khaali"},
        "webhook_events": [],
    },
    {
        "id": "whatsapp_cloud", "name": "WhatsApp Cloud API (official)", "phase": 2,
        "auth_type": "Meta app + permanent access token + webhook verify token",
        "required_env": ["WHATSAPP_PHONE_NUMBER_ID", "WHATSAPP_ACCESS_TOKEN",
                         "WHATSAPP_WABA_ID", "ADSOS_WEBHOOK_VERIFY_TOKEN"],
        "approvals": ["Meta app + WhatsApp Business Account (WABA)",
                      "Business phone number register + display name approval",
                      "Message template approval (24h window ke bahar ke liye)",
                      "Customer opt-in (bina opt-in broadcast NAHI)"],
        "capabilities": {"read": ["incoming messages (webhook)", "delivery status (webhook)"],
                         "write": ["reply 24h window mein", "approved template message (opt-in par)"]},
        "rate_limits": {"internal_per_minute": 30, "provider": NOT_VERIFIED,
                        "note": "Messaging tier quality rating par depend karta hai; unofficial API kabhi nahi"},
        "webhook_events": ["messages", "message_status"],
    },
    {
        "id": "crm", "name": "CRM (Espo/Frappe/generic)", "phase": 3,
        "auth_type": "api_key ya oauth2 (CRM par depend)",
        "required_env": ["CRM_BASE_URL", "CRM_API_KEY"],
        "approvals": ["CRM admin se API user/key", "Kaunsi fields sync hongi, owner se likhit mein tay"],
        "capabilities": {"read": ["lead status", "booking status"],
                         "write": ["lead push", "status update"]},
        "rate_limits": {"internal_per_minute": 30, "provider": NOT_VERIFIED,
                        "note": "Self-hosted CRM ho to limit hamare server ki hai"},
        "webhook_events": ["lead_created", "lead_updated", "booking_confirmed"],
    },
    {
        "id": "google_sheets", "name": "Google Sheets", "phase": 2,
        "auth_type": "oauth2 ya service_account",
        "required_env": ["GOOGLE_SHEETS_SPREADSHEET_ID", "GOOGLE_SHEETS_CREDENTIALS_PATH"],
        "approvals": ["Sheet usi account/service account ke saath share karna",
                      "Google Cloud project mein Sheets API enable"],
        "capabilities": {"read": ["lead sheet rows", "spend sheet rows"],
                         "write": ["report rows append", "lead status column update"]},
        "rate_limits": {"internal_per_minute": 20, "provider": NOT_VERIFIED,
                        "note": "Sheet backup/report ke liye hai, main database SQLite hi rahega"},
        "webhook_events": [],
    },
    {
        "id": "webhooks_in", "name": "Webhooks In (generic receiver)", "phase": 1,
        "auth_type": "HMAC-SHA256 shared secret (env mein)",
        "required_env": ["ADSOS_WEBHOOK_SECRET_WEBHOOKS_IN"],
        "approvals": ["Bhejne wale system mein hamara URL + secret set karna (owner karega)"],
        "capabilities": {"read": ["event log"], "write": ["queue mein job daalna"]},
        "rate_limits": {"internal_per_minute": 120, "provider": "hamara apna server limit",
                        "note": "Galat signature = 401, bina secret set kiye = 503, kuch accept nahi hota"},
        "webhook_events": ["lead_created", "booking_confirmed", "payment_received", "custom"],
    },
    {
        "id": "webhooks_out", "name": "Webhooks Out (generic sender)", "phase": 2,
        "auth_type": "HMAC-SHA256 signing secret (env mein)",
        "required_env": ["ADSOS_WEBHOOK_OUT_URL", "ADSOS_WEBHOOK_OUT_SECRET"],
        "approvals": ["Receiving system ka URL + secret owner dega"],
        "capabilities": {"read": ["delivery log"], "write": ["signed event bhejna (queue se)"]},
        "rate_limits": {"internal_per_minute": 30, "provider": "receiving system par depend",
                        "note": "Har event signed jayega; fail ho to retry queue mein"},
        "webhook_events": ["lead_created", "lead_qualified", "booking_confirmed",
                           "budget_watch", "budget_alert", "budget_stop", "approval_pending"],
    },
]
BY_ID = {c["id"]: c for c in CONNECTORS}

# ---------- capability registry ----------
# Har operation ka support level. Ye PLAN hai, live sach nahi: connector
# 'connected' + verify test pass hue bina koi external operation asal mein
# nahi chalega (status registry() mein alag se dikhta hai).
#   api         = direct API/webhook operation (connect hone par)
#   read-only   = sirf padhna; Ads OS ismein likhta nahi
#   write       = API se likhna (routine, connect hone par)
#   approval    = owner approval record ke baad hi hoga, auto kabhi nahi
#   manual      = insaan provider UI/offline karega, Ads OS result darj karega
#   unsupported = jaan-boojh kar nahi karte (policy/API band/unsafe)
SUPPORT_LEVELS = {
    "api": "Direct API/webhook operation, connector connected hone par.",
    "read-only": "Sirf padhna hai; Ads OS is connector mein likhta nahi.",
    "write": "API se likhna, connector connected hone par.",
    "approval": "Owner approval record ke baad hi; auto-execute kabhi nahi.",
    "manual": "Insaan provider UI/offline karega; Ads OS sirf result darj karega.",
    "unsupported": "Jaan-boojh kar support nahi (policy, band API, ya unsafe).",
}

def _op(operation, support, direction, note):
    return {"operation": operation, "support": support, "direction": direction,
            "approval_required": support == "approval", "note": note}

CAPABILITY_REGISTRY = {
    "google_ads": [
        _op("read_campaigns", "read-only", "read", "Campaign list/status padhna."),
        _op("read_spend", "read-only", "read", "Spend Platform-reported hai, invoice se milan alag."),
        _op("read_conversions", "read-only", "read", "Platform conversion asal booking nahi; register sach hai."),
        _op("budget_change", "approval", "write", "Budget badalna owner approval ke baad hi."),
        _op("pause_campaign", "approval", "write", "Emergency pause bhi proposal + approval; auto-pause nahi."),
        _op("auto_pause_without_approval", "unsupported", "write", "Bina approval khud pause karna band hai."),
        _op("offline_conversion_upload", "manual", "write", "CSV export Ads OS dega; upload owner karega (consent gate ke saath)."),
        _op("create_campaign", "manual", "write", "Naya campaign owner Google Ads UI mein banayega; Ads OS plan dega."),
    ],
    "meta_ads": [
        _op("read_campaigns", "read-only", "read", "Campaign/ad set status padhna."),
        _op("read_spend", "read-only", "read", "Spend Platform-reported hai; 1.75x overspend risk budget guard dekhega."),
        _op("read_results", "read-only", "read", "Meta results asal booking nahi; register sach hai."),
        _op("create_campaign_paused", "approval", "write", "Campaign PAUSED banege; chalu owner approval se."),
        _op("budget_change", "approval", "write", "Budget badalna owner approval ke baad hi."),
        _op("pause_campaign", "approval", "write", "Emergency pause proposal + approval; auto-pause nahi."),
        _op("auto_pause_without_approval", "unsupported", "write", "Bina approval khud pause karna band hai."),
        _op("leadgen_webhook", "api", "read", "Lead form webhook se aayega (signature verify ke baad)."),
    ],
    "gbp": [
        _op("read_profile", "read-only", "read", "Profile details padhna."),
        _op("read_reviews", "read-only", "read", "Reviews padhna."),
        _op("read_insights", "read-only", "read", "Calls/directions Platform-reported hain, lead nahi."),
        _op("review_reply", "approval", "write", "Reply draft banege; post human approval ke baad."),
        _op("create_post", "approval", "write", "Post approval gate ke baad."),
        _op("profile_verification", "manual", "action", "Video verification owner khud client par karega."),
        _op("photo_upload", "manual", "write", "Asal photos owner khud dalega; AI photo asal kaam nahi dikhayenge."),
        _op("qa_api", "unsupported", "read", "GBP Q&A API band ho chuki hai; uspar plan nahi."),
        _op("auto_review_reply", "unsupported", "write", "Bina human approval review reply post nahi hoga."),
    ],
    "ga4": [
        _op("read_sessions", "read-only", "read", "Sessions/traffic padhna."),
        _op("read_conversions", "read-only", "read", "GA4 conversion register booking se alag rakho."),
        _op("read_landing_pages", "read-only", "read", "Landing page report padhna."),
        _op("write_events", "unsupported", "write", "Ads OS GA4 mein kuch likhta nahi."),
        _op("configure_property", "manual", "action", "Property/tag setup owner GA4 UI mein karega."),
    ],
    "whatsapp_cloud": [
        _op("receive_messages", "api", "read", "Incoming message webhook se (signature verify ke baad)."),
        _op("delivery_status", "api", "read", "Delivery/read status webhook se."),
        _op("reply_in_24h_window", "write", "write", "24h window mein jawab, official Cloud API se."),
        _op("template_message", "approval", "write", "Approved template + customer opt-in, dono chahiye."),
        _op("broadcast_without_opt_in", "unsupported", "write", "Bina opt-in broadcast kabhi nahi."),
        _op("unofficial_api", "unsupported", "write", "Unofficial WhatsApp API kabhi nahi (ban risk)."),
    ],
    "crm": [
        _op("read_lead_status", "read-only", "read", "CRM se lead status padhna."),
        _op("read_booking_status", "read-only", "read", "Booking status padhna."),
        _op("push_lead", "write", "write", "Nayi lead CRM mein bhejna."),
        _op("update_status", "write", "write", "Stage/status sync karna."),
        _op("delete_lead", "approval", "write", "Delete owner approval ke baad hi."),
    ],
    "google_sheets": [
        _op("read_lead_rows", "read-only", "read", "Lead sheet padhna (backup/import ke liye)."),
        _op("read_spend_rows", "read-only", "read", "Spend sheet padhna."),
        _op("append_report_rows", "write", "write", "Report rows sheet mein jodna."),
        _op("update_lead_status_column", "write", "write", "Status column update karna."),
        _op("primary_database", "unsupported", "write", "Sheet main database nahi hai; SQLite hi source of truth hai."),
    ],
    "webhooks_in": [
        _op("receive_event", "api", "read", "HMAC signature sahi ho tabhi event accept hoga."),
        _op("queue_job", "api", "write", "Event retry queue mein jayega."),
        _op("accept_unsigned_event", "unsupported", "read", "Bina/galat signature event kabhi accept nahi."),
    ],
    "webhooks_out": [
        _op("send_signed_event", "api", "write", "Har outgoing event HMAC signed jayega."),
        _op("retry_delivery", "api", "write", "Fail par backoff ke saath retry, phir dead."),
        _op("send_unsigned_event", "unsupported", "write", "Unsigned event bhejna band hai."),
    ],
}

def capability_registry():
    """{connector_id: [operations]} ki copy (original mutate nahi hoga)."""
    return {cid: [dict(op) for op in ops]
            for cid, ops in CAPABILITY_REGISTRY.items()}

def operations_for(connector_id):
    if connector_id not in BY_ID:
        raise ValueError(f"unknown connector: {connector_id}")
    return [dict(op) for op in CAPABILITY_REGISTRY.get(connector_id, [])]

def validate_capability_registry():
    """Registry apne hi rules par khara hai ya nahi. Errors ki list;
    khaali list = sahi. Har connector cover ho, support level valid ho,
    approval wale operation par approval_required True ho."""
    errors = []
    for cid in BY_ID:
        ops = CAPABILITY_REGISTRY.get(cid)
        if not ops:
            errors.append(f"{cid}: operations missing")
            continue
        seen = set()
        for op in ops:
            if op["operation"] in seen:
                errors.append(f"{cid}: duplicate operation {op['operation']}")
            seen.add(op["operation"])
            if op["support"] not in SUPPORT_LEVELS:
                errors.append(f"{cid}.{op['operation']}: bad support {op['support']!r}")
            if op["direction"] not in ("read", "write", "action"):
                errors.append(f"{cid}.{op['operation']}: bad direction {op['direction']!r}")
            if op["approval_required"] != (op["support"] == "approval"):
                errors.append(f"{cid}.{op['operation']}: approval_required mismatch")
    for cid in CAPABILITY_REGISTRY:
        if cid not in BY_ID:
            errors.append(f"{cid}: registry mein hai par connector nahi")
    return errors
# Sirf ye provider webhook POST bhej sakte hain (baaki ka webhook hai hi nahi)
WEBHOOK_PROVIDERS = {c["id"] for c in CONNECTORS if c["webhook_events"] and c["id"] != "webhooks_out"}

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS integrations(
        connector_id TEXT PRIMARY KEY, status TEXT DEFAULT 'not_connected',
        last_checked_at TEXT, last_error TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE TABLE IF NOT EXISTS webhook_events(
        id INTEGER PRIMARY KEY, provider TEXT, event_type TEXT, external_id TEXT,
        payload_json TEXT, payload_hash TEXT, signature_ok INTEGER DEFAULT 0,
        status TEXT DEFAULT 'received', created_at TEXT DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE UNIQUE INDEX IF NOT EXISTS idx_webhook_dedupe
        ON webhook_events(provider, external_id) WHERE external_id IS NOT NULL""",
    """CREATE TABLE IF NOT EXISTS webhook_queue(
        id INTEGER PRIMARY KEY, event_id INTEGER, direction TEXT DEFAULT 'in',
        target_url TEXT, payload_json TEXT, status TEXT DEFAULT 'pending',
        attempts INTEGER DEFAULT 0, max_attempts INTEGER DEFAULT 5,
        next_retry_at INTEGER DEFAULT 0, last_error TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP, processed_at TEXT)""",
]

def ensure_tables(db):
    for sql in SCHEMA:
        db.q(sql)

# ---------- registry / status ----------
def derived_status(connector, env=None):
    """Env dekh kar status: kuch nahi = not_connected, kuch hai = pending,
    sab hai = pending (verify baki). 'connected' yahan kabhi nahi banta."""
    env = os.environ if env is None else env
    present = [k for k in connector["required_env"] if str(env.get(k, "")).strip()]
    if not present:
        return "not_connected"
    return "pending"

def set_status(db, connector_id, status, error=""):
    if connector_id not in BY_ID:
        raise ValueError(f"unknown connector: {connector_id}")
    if status not in STATUSES:
        raise ValueError(f"status inmein se ho: {STATUSES}")
    ensure_tables(db)
    db.q("INSERT INTO integrations(connector_id,status,last_error,last_checked_at) VALUES(?,?,?,CURRENT_TIMESTAMP) "
         "ON CONFLICT(connector_id) DO UPDATE SET status=excluded.status, last_error=excluded.last_error, "
         "last_checked_at=CURRENT_TIMESTAMP, updated_at=CURRENT_TIMESTAMP",
         (connector_id, status, str(error)[:500]))
    return status

def registry(db=None, env=None):
    """Poora connections hub data. Secret VALUES kabhi bahar nahi — sirf env naam
    aur present/missing boolean."""
    env = os.environ if env is None else env
    stored = {}
    if db is not None:
        ensure_tables(db)
        stored = {r["connector_id"]: r for r in db.rows("SELECT * FROM integrations")}
    out = []
    for c in CONNECTORS:
        row = stored.get(c["id"], {})
        ops = operations_for(c["id"])
        summary = {level: sum(1 for op in ops if op["support"] == level)
                   for level in SUPPORT_LEVELS}
        out.append({
            **c,
            "status": row.get("status") or derived_status(c, env),
            "last_error": row.get("last_error") or "",
            "last_checked_at": row.get("last_checked_at"),
            "env_present": {k: bool(str(env.get(k, "")).strip()) for k in c["required_env"]},
            # Capability registry: plan hai, live nahi. status 'connected'
            # + verify hue bina external operation asal mein nahi chalega.
            "operations": ops,
            "support_summary": summary,
            "capability_note": "Plan hai, live nahi: status connected + verify "
                               "hue bina external operation nahi chalega.",
        })
    return out

# ---------- HMAC signature ----------
def sign_payload(secret, raw_body):
    if isinstance(raw_body, str):
        raw_body = raw_body.encode()
    return "sha256=" + hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()

def verify_hmac(secret, raw_body, signature):
    """Constant-time check. 'sha256=<hex>' aur bare hex dono chalte hain."""
    if not secret or not signature:
        return False
    if isinstance(raw_body, str):
        raw_body = raw_body.encode()
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    given = signature.strip()
    if given.lower().startswith("sha256="):
        given = given[7:]
    return hmac.compare_digest(expected, given.lower())

def webhook_secret(provider, env=None):
    env = os.environ if env is None else env
    return (env.get(f"ADSOS_WEBHOOK_SECRET_{provider.upper()}")
            or env.get("ADSOS_WEBHOOK_SECRET") or "")

def _signature_from(headers):
    h = {str(k).lower(): v for k, v in (headers or {}).items()}
    return (h.get("x-hub-signature-256") or h.get("x-adsos-signature")
            or h.get("x-signature") or "")

def _event_type(provider, payload):
    if not isinstance(payload, dict):
        return "unknown"
    for key in ("event_type", "type", "event", "object"):
        if payload.get(key):
            return str(payload[key])[:100]
    # Meta/WhatsApp shape: entry[].changes[].field
    try:
        return str(payload["entry"][0]["changes"][0]["field"])[:100]
    except (KeyError, IndexError, TypeError):
        return "unknown"

def _external_id(payload, headers):
    h = {str(k).lower(): v for k, v in (headers or {}).items()}
    if h.get("x-event-id"):
        return str(h["x-event-id"])[:200]
    if isinstance(payload, dict):
        for key in ("event_id", "id"):
            if payload.get(key):
                return str(payload[key])[:200]
    return None

# ---------- webhook receiver ----------
def handle_webhook(db, provider, raw_body, headers=None, env=None):
    """POST /webhooks/<provider> ka core. Returns (http_code, dict).
    Rules: unknown provider 404 | secret set nahi 503 (kuch accept nahi) |
    galat signature 401 (payload save NAHI, sirf hash log) |
    sahi signature 202 + event log + queue job | duplicate 200."""
    if provider not in WEBHOOK_PROVIDERS:
        return 404, {"error": f"unknown webhook provider: {provider}"}
    if isinstance(raw_body, str):
        raw_body = raw_body.encode()
    if len(raw_body) > MAX_WEBHOOK_BYTES:
        return 413, {"error": "payload too large"}
    ensure_tables(db)
    secret = webhook_secret(provider, env)
    if not secret:
        return 503, {"error": "webhook secret set nahi hai (env), event accept nahi hua"}
    payload_hash = hashlib.sha256(raw_body).hexdigest()
    if not verify_hmac(secret, raw_body, _signature_from(headers)):
        db.q("INSERT INTO webhook_events(provider,event_type,payload_hash,signature_ok,status) "
             "VALUES(?,?,?,?,?)", (provider, "rejected", payload_hash, 0, "rejected"))
        db.log("webhook", "webhook.rejected", provider)
        return 401, {"error": "invalid signature"}
    try:
        payload = json.loads(raw_body or b"{}")
    except (ValueError, json.JSONDecodeError):
        return 400, {"error": "invalid JSON"}
    event_type = _event_type(provider, payload)
    external_id = _external_id(payload, headers)
    if external_id:
        dup = db.rows("SELECT id FROM webhook_events WHERE provider=? AND external_id=?",
                      (provider, external_id))
        if dup:
            return 200, {"ok": True, "duplicate": True, "event_id": dup[0]["id"]}
    cur = db.q("INSERT INTO webhook_events(provider,event_type,external_id,payload_json,payload_hash,signature_ok,status) "
               "VALUES(?,?,?,?,?,?,?)",
               (provider, event_type, external_id,
                json.dumps(payload), payload_hash, 1, "queued"))
    event_id = cur.lastrowid
    db.q("INSERT INTO webhook_queue(event_id,direction,payload_json,status,next_retry_at) VALUES(?,?,?,?,?)",
         (event_id, "in", json.dumps(payload), "pending", int(time.time())))
    db.log("webhook", "webhook.received", f"{provider} {event_type} #{event_id}")
    return 202, {"ok": True, "queued": True, "event_id": event_id, "event_type": event_type}

def verify_challenge(params, env=None):
    """Meta/WhatsApp GET verification: hub.mode=subscribe + sahi verify token
    ho to hub.challenge wapas. Warna None (403)."""
    env = os.environ if env is None else env
    expected = env.get("ADSOS_WEBHOOK_VERIFY_TOKEN") or ""
    if not expected:
        return None
    if params.get("hub.mode") == "subscribe" and hmac.compare_digest(
            str(params.get("hub.verify_token", "")), expected):
        return str(params.get("hub.challenge", ""))
    return None

# ---------- retry queue ----------
def backoff_seconds(attempts):
    """30s, 60s, 120s, 240s... max 1 ghanta."""
    return min(30 * (2 ** max(attempts - 1, 0)), 3600)

def enqueue_outgoing(db, event_type, payload, env=None):
    """Outgoing webhook queue mein daalo (bhejna alag worker karega).
    URL env se; URL nahi to saaf error, chup-chaap drop nahi."""
    env = os.environ if env is None else env
    url = env.get("ADSOS_WEBHOOK_OUT_URL") or ""
    if not url:
        return None, "ADSOS_WEBHOOK_OUT_URL set nahi hai"
    ensure_tables(db)
    body = json.dumps({"event_type": event_type, "data": payload,
                       "sent_at": int(time.time())})
    cur = db.q("INSERT INTO webhook_queue(direction,target_url,payload_json,status,next_retry_at) "
               "VALUES(?,?,?,?,?)", ("out", url, body, "pending", int(time.time())))
    return cur.lastrowid, ""

def process_queue(db, handler, limit=10, now=None):
    """Due jobs chalao. handler(job_dict) -> True/None success, exception = fail.
    Fail par attempts+1, backoff ke baad retry; max_attempts par 'dead'.
    Handler asli kaam karega (lead banana / HTTP bhejna) — yahan sirf queue logic."""
    ensure_tables(db)
    now = int(time.time()) if now is None else now
    jobs = db.rows("SELECT * FROM webhook_queue WHERE status='pending' AND next_retry_at<=? "
                   "ORDER BY id LIMIT ?", (now, limit))
    done = failed = dead = 0
    for job in jobs:
        # Atomic claim: dusra worker wahi job nahi utha sakta.
        cur = db.q("UPDATE webhook_queue SET status='processing' WHERE id=? AND status='pending'",
                   (job["id"],))
        if cur.rowcount == 0:
            continue
        try:
            handler(job)
        except Exception as e:
            attempts = job["attempts"] + 1
            if attempts >= job["max_attempts"]:
                db.q("UPDATE webhook_queue SET status='dead',attempts=?,last_error=? WHERE id=?",
                     (attempts, str(e)[:500], job["id"]))
                if job["event_id"]:
                    db.q("UPDATE webhook_events SET status='failed' WHERE id=?", (job["event_id"],))
                dead += 1
            else:
                db.q("UPDATE webhook_queue SET status='pending',attempts=?,last_error=?,next_retry_at=? WHERE id=?",
                     (attempts, str(e)[:500], now + backoff_seconds(attempts), job["id"]))
                failed += 1
        else:
            db.q("UPDATE webhook_queue SET status='done',attempts=?,processed_at=CURRENT_TIMESTAMP WHERE id=?",
                 (job["attempts"] + 1, job["id"]))
            if job["event_id"]:
                db.q("UPDATE webhook_events SET status='processed' WHERE id=?", (job["event_id"],))
            done += 1
    return {"done": done, "retry": failed, "dead": dead}
