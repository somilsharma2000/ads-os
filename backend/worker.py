"""Ads OS queue worker — webhook + notification retry.
Stdlib only. Chalao:
  ADSOS_TOKEN=<secret> python3 -m backend.worker --once
  ADSOS_TOKEN=<secret> python3 -m backend.worker --interval 30
Kaam:
- Inbound webhook jobs: lead wale event se asal lead banti hai (score ke saath).
  Pehchan na aaye to job dead nahi hota — 'ignored' note ke saath done,
  kyunki provider ko dobara bhejne ka koi fayda nahi.
- Outbound webhook jobs: signed POST (HMAC) receiving URL par.
- Notifications: outgoing webhook URL set ho to wahan bhejte hain;
  URL na ho to notification 'queued' hi rehti hai — fake 'sent' kabhi nahi.
  Fail par backoff retry, 5 try baad 'dead'.
Sender injectable hai taaki test bina network ke chale.
"""
import argparse, json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import integrations, ops
from backend.db import DB
from tools.lead_scorer import score_lead

LEAD_EVENTS = {"lead_created", "leadgen", "lead_form_submission", "booking_confirmed"}

def _lead_fields(payload):
    """Alag-alag provider shape se name/phone/notes nikaalo. Jo na mile, khaali."""
    data = payload.get("data") if isinstance(payload.get("data"), dict) else payload
    def pick(*keys):
        for k in keys:
            if data.get(k):
                return str(data[k]).strip()
        return ""
    name = pick("name", "full_name", "customer_name")
    phone = pick("phone", "mobile", "phone_number", "contact")
    # Meta leadgen shape: entry[].changes[].value.field_data[{name,values}]
    if not phone:
        try:
            fd = payload["entry"][0]["changes"][0]["value"]["field_data"]
            for f in fd:
                vals = f.get("values") or []
                if not vals:
                    continue
                if f.get("name") in ("phone_number", "phone", "mobile"):
                    phone = str(vals[0]).strip()
                if f.get("name") in ("full_name", "name"):
                    name = str(vals[0]).strip()
        except (KeyError, IndexError, TypeError):
            pass
    return name, phone, pick("notes", "message", "service")

def handle_inbound(db, job):
    payload = json.loads(job["payload_json"] or "{}")
    event_type = integrations._event_type("", payload)
    if event_type not in LEAD_EVENTS:
        return {"ignored": event_type}
    name, phone, notes = _lead_fields(payload)
    digits = "".join(c for c in phone if c.isdigit())[-10:]
    if len(digits) != 10 or digits[0] not in "6789":
        # Galat data par retry se kuch nahi badlega — note karke band karo.
        db.log("worker", "webhook.lead_invalid", f"event={job['event_id']} phone galat")
        return {"ignored": "invalid phone"}
    ops.ensure_tables(db)
    dup = db.rows("SELECT id FROM leads WHERE substr(replace(phone,' ',''),-10)=?", (digits,))
    if dup:
        if event_type == "booking_confirmed":
            amt = payload.get("amount") or (payload.get("data") or {}).get("amount") or 0
            try:
                amt = max(0.0, float(amt))
            except (TypeError, ValueError):
                amt = 0
            db.q("UPDATE leads SET booked=1,amount=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                 (amt, dup[0]["id"]))
            return {"lead_id": dup[0]["id"], "booking_updated": True}
        return {"duplicate_of": dup[0]["id"]}
    d = {"name": name or "(webhook lead)", "phone": digits,
         "service_match": "unknown", "price_accepted": "unknown",
         "area_match": "unknown", "time_ready": "unknown", "notes": notes}
    s = score_lead(d)
    cur = db.q("INSERT INTO leads(name,phone,service_match,price_accepted,area_match,time_ready,"
               "notes,score,stage,reason,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
               (d["name"], digits, "unknown", "unknown", "unknown", "unknown",
                notes, s["score"], s["stage"], s["reason"], "webhook"))
    db.log("worker", "webhook.lead_created", cur.lastrowid)
    return {"lead_id": cur.lastrowid}

def http_sender(url, body_bytes, headers):
    req = urllib.request.Request(url, data=body_bytes, method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=10) as r:
        if r.status >= 300:
            raise RuntimeError(f"HTTP {r.status}")

def handle_outbound(db, job, sender=None, env=None):
    env = os.environ if env is None else env
    url = job.get("target_url") or env.get("ADSOS_WEBHOOK_OUT_URL") or ""
    if not url:
        raise RuntimeError("ADSOS_WEBHOOK_OUT_URL set nahi hai")
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https" and u.hostname not in ("127.0.0.1", "localhost"):
        raise RuntimeError("outgoing webhook sirf HTTPS par jayega")
    if not (env.get("ADSOS_WEBHOOK_OUT_SECRET") or ""):
        raise RuntimeError("ADSOS_WEBHOOK_OUT_SECRET set nahi — bina sign bhejna mana hai")
    body = (job["payload_json"] or "{}").encode()
    headers = {}
    secret = env.get("ADSOS_WEBHOOK_OUT_SECRET") or ""
    if secret:
        headers["X-AdsOS-Signature"] = integrations.sign_payload(secret, body)
    (sender or http_sender)(url, body, headers)
    return {"sent_to": url}

def process_notifications(db, sender=None, env=None, now=None, limit=20):
    """Queued notifications ko outgoing webhook par bhejo (URL ho tabhi).
    Fail: attempts+1 + backoff; 5 try baad dead. URL na ho: kuch mat karo,
    queued hi sach hai."""
    env = os.environ if env is None else env
    url = env.get("ADSOS_WEBHOOK_OUT_URL") or ""
    if not url:
        return {"sent": 0, "retry": 0, "dead": 0, "note": "outgoing URL set nahi, queued hi rahega"}
    from urllib.parse import urlparse
    u = urlparse(url)
    if (u.scheme != "https" and u.hostname not in ("127.0.0.1", "localhost")) or not env.get("ADSOS_WEBHOOK_OUT_SECRET"):
        return {"sent": 0, "retry": 0, "dead": 0,
                "note": "HTTPS URL + signing secret chahiye, queued hi rahega"}
    ops.ensure_notifications_queue(db)
    now = int(time.time()) if now is None else now
    rows = db.rows("SELECT * FROM notifications WHERE status='queued' AND next_retry_at<=? "
                   "ORDER BY id LIMIT ?", (now, limit))
    sent = retry = dead = 0
    for n in rows:
        body = json.dumps({"event_type": "notification", "kind": n["kind"],
                           "title": n["title"], "detail": n["detail"],
                           "severity": n["severity"]}).encode()
        headers = {}
        secret = env.get("ADSOS_WEBHOOK_OUT_SECRET") or ""
        if secret:
            headers["X-AdsOS-Signature"] = integrations.sign_payload(secret, body)
        try:
            (sender or http_sender)(url, body, headers)
        except Exception as e:
            attempts = (n.get("attempts") or 0) + 1
            if attempts >= 5:
                db.q("UPDATE notifications SET status='dead',attempts=?,last_error=? WHERE id=?",
                     (attempts, str(e)[:500], n["id"]))
                dead += 1
            else:
                db.q("UPDATE notifications SET attempts=?,last_error=?,next_retry_at=? WHERE id=?",
                     (attempts, str(e)[:500], now + integrations.backoff_seconds(attempts), n["id"]))
                retry += 1
        else:
            db.q("UPDATE notifications SET status='sent',attempts=?,sent_at=CURRENT_TIMESTAMP WHERE id=?",
                 ((n.get("attempts") or 0) + 1, n["id"]))
            sent += 1
    return {"sent": sent, "retry": retry, "dead": dead}

def run_once(db, sender=None, env=None, now=None):
    def handler(job):
        if job["direction"] == "out":
            return handle_outbound(db, job, sender=sender, env=env)
        return handle_inbound(db, job)
    queue = integrations.process_queue(db, handler, limit=50, now=now)
    notif = process_notifications(db, sender=sender, env=env, now=now)
    return {"queue": queue, "notifications": notif}

def main(argv=None):
    ap = argparse.ArgumentParser(description="Ads OS queue worker")
    ap.add_argument("--once", action="store_true", help="ek baar chalao aur band")
    ap.add_argument("--interval", type=int, default=30, help="seconds (loop mode)")
    args = ap.parse_args(argv)
    if not os.environ.get("ADSOS_TOKEN"):
        print("ADSOS_TOKEN set karo pehle (secret, repo mein mat likho)")
        return 2
    db = DB()
    while True:
        print(json.dumps(run_once(db)))
        if args.once:
            return 0
        time.sleep(max(5, args.interval))

if __name__ == "__main__":
    sys.exit(main())
