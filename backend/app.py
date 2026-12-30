#!/usr/bin/env python3
"""Ads OS backend API. Stdlib http.server + SQLite.
Run: ADSOS_TOKEN=change-me python3 -m backend.app  (port ADSOS_PORT, default 8787)
Auth: header X-AdsOS-Token must match ADSOS_TOKEN. No token set = server refuses start.
Endpoints: GET /health, GET/POST /leads, PATCH /leads/<id>, GET/POST /spend,
GET /budget, GET /budget/cross-platform (Google+Meta combined vs cap),
POST /budget/cross-platform/propose-pause (proposal only, approval gate),
GET/POST /approvals, POST /approvals/<id>/decide,
GET/POST /competitors, GET /report (source-of-truth labels ke saath),
GET /integrations (capability registry ke saath), GET /events/dictionary,
POST /events/validate, GET /webhooks/events,
POST /webhooks/<provider> (HMAC signature auth, token nahi),
GET /webhooks/<provider> (Meta/WhatsApp hub verification)
Money rules: cap default 5000/day, WATCH 70%, ALERT 90%, STOP >=100%.
"""
import datetime, json, math, os, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import budget_guard_x, csv_io, events, integrations, ops, worker
from backend import scheduler
from backend.db import DB
from tools.lead_scorer import score_lead

CAP = float(os.environ.get("ADSOS_DAILY_CAP", "5000"))
_hits = {}
def rate_ok(ip, limit=120, window=60):
    now = time.time(); _hits[ip] = [t for t in _hits.get(ip, []) if now - t < window]
    if len(_hits[ip]) >= limit: return False
    _hits[ip].append(now); return True

def budget_status(spent, cap=CAP):
    pct = (spent / cap * 100) if cap else 0
    state = "STOP" if pct >= 100 else "ALERT" if pct >= 90 else "WATCH" if pct >= 70 else "OK"
    return {"spent": spent, "cap": cap, "pct": round(pct, 1), "state": state}

def validate_lead(d):
    errs = []
    if not str(d.get("name", "")).strip(): errs.append("name required")
    phone = re.sub(r"\D", "", str(d.get("phone", "")))
    if phone.startswith("91") and len(phone) == 12: phone = phone[2:]
    if len(phone) != 10 or phone[0] not in "6789": errs.append("valid 10-digit Indian mobile required")
    for f in ("service_match","price_accepted","area_match","time_ready"):
        if str(d.get(f,"unknown")).lower() not in ("yes","no","unknown","y","n","true","false","1","0","haan","nahi",""):
            errs.append(f"{f} must be yes/no/unknown")
    return errs

class Handler(BaseHTTPRequestHandler):
    db = None; token = None
    def log_message(self, fmt, *args): sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))
    def cors(self):
        # Dashboard (GitHub Pages) se backend call ke liye. Origin env se band
        # kar sakte ho: ADSOS_CORS_ORIGIN=https://somilsharma2000.github.io
        origin = os.environ.get("ADSOS_CORS_ORIGIN", "https://somilsharma2000.github.io")
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-AdsOS-Token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, OPTIONS")
    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.cors()
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def send_csv(self, code, text, filename):
        body = text.encode()
        self.send_response(code); self.send_header("Content-Type","text/csv; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.cors()
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def body_json(self, limit=65536):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit: raise ValueError("body too large")
        return json.loads(self.rfile.read(n) or b"{}")
    def body_raw(self, limit=integrations.MAX_WEBHOOK_BYTES):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit: raise ValueError("body too large")
        return self.rfile.read(n)
    def send_text(self, code, text):
        body = str(text).encode()
        self.send_response(code); self.send_header("Content-Type","text/plain")
        self.cors()
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def auth(self):
        return self.role() is not None
    def user(self):
        return ops.user_for_token(self.db, self.headers.get("X-AdsOS-Token"), self.token)
    def role(self):
        u = self.user()
        return u["role"] if u else None
    def need(self, perm):
        if ops.allowed(self.role(), perm): return True
        self.send_json(403, {"error": f"role {self.role()} ko {perm} permission nahi"})
        return False
    def handle_req(self, method):
        try:
            if method == "OPTIONS":
                self.send_response(204); self.cors(); self.send_header("Content-Length","0"); self.end_headers(); return
            if not rate_ok(self.client_address[0]): return self.send_json(429, {"error":"rate limit"})
            path = self.path.split("?")[0].rstrip("/") or "/"
            if path == "/health": return self.send_json(200, {"ok": True, "service": "ads-os-backend"})
            # Webhook: provider hamara token nahi bhej sakta, auth = HMAC signature.
            # Secret env mein na ho to integrations.handle_webhook 503 dega, kuch accept nahi.
            wm = re.match(r"^/webhooks/([a-z_]+)$", path)
            if wm and wm.group(1) == "events": wm = None  # /webhooks/events owner API hai, provider nahi
            if wm and method == "POST":
                code, out = integrations.handle_webhook(self.db, wm.group(1), self.body_raw(), dict(self.headers))
                return self.send_json(code, out)
            if wm and method == "GET":  # Meta/WhatsApp hub verification challenge
                params = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
                challenge = integrations.verify_challenge(params)
                if challenge is None: return self.send_json(403, {"error":"verify token mismatch"})
                return self.send_text(200, challenge)
            if not self.auth(): return self.send_json(401, {"error":"unauthorized: X-AdsOS-Token required"})
            db = self.db
            if path == "/integrations" and method == "GET":
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                return self.send_json(200, {"connectors": integrations.registry(db),
                    "support_levels": integrations.SUPPORT_LEVELS,
                    "capability_registry": integrations.capability_registry(),
                    "note": "Capability registry plan hai; connector connected + verify hue bina external operation nahi chalega."})
            if path == "/events/dictionary" and method == "GET":
                return self.send_json(200, events.dictionary())
            if path == "/events/validate" and method == "POST":
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                d = self.body_json()
                payload = d.get("payload") if isinstance(d.get("payload"), dict) else {
                    k: v for k, v in d.items()
                    if k not in ("event", "event_type", "name", "payload")}
                return self.send_json(200, events.validate_event(
                    d.get("event") or d.get("event_type") or d.get("name"), payload))
            if path == "/webhooks/events" and method == "GET":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                integrations.ensure_tables(db)
                return self.send_json(200, {"events": db.rows(
                    "SELECT id,provider,event_type,external_id,signature_ok,status,created_at "
                    "FROM webhook_events ORDER BY id DESC LIMIT 200")})
            if path == "/leads" and method == "GET":
                if not self.need("leads_read"): return
                ops.ensure_tables(db)
                if self.role() == "staff":  # staff sirf apni assigned lead dekhega
                    return self.send_json(200, {"leads": db.rows(
                        "SELECT * FROM leads WHERE assigned_to=? ORDER BY id DESC LIMIT 200",
                        (self.user()["name"],))})
                return self.send_json(200, {"leads": db.rows("SELECT * FROM leads ORDER BY id DESC LIMIT 200")})
            if path == "/leads" and method == "POST":
                if not self.need("leads_write"): return
                d = self.body_json(); errs = validate_lead(d)
                if errs: return self.send_json(400, {"error": errs})
                if self.role() == "staff":
                    if d.get("assigned_to") and d["assigned_to"] != self.user()["name"]:
                        return self.send_json(403, {"error":"staff dusre ko lead assign nahi kar sakta"})
                    d["assigned_to"] = self.user()["name"]
                s = score_lead(d)
                ops.ensure_tables(db)
                digits = re.sub(r"\D","",str(d["phone"]))[-10:]
                dup = db.rows("SELECT id FROM leads WHERE substr(replace(phone,' ',''),-10)=?", (digits,))
                cur = db.q("INSERT INTO leads(name,phone,service_match,price_accepted,area_match,time_ready,notes,score,stage,reason,source,gclid,consent,opt_in,assigned_to) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (d["name"], d["phone"], d.get("service_match"), d.get("price_accepted"), d.get("area_match"), d.get("time_ready"), d.get("notes",""), s["score"], s["stage"], s["reason"], d.get("source"), d.get("gclid"), int(bool(d.get("consent"))), int(bool(d.get("opt_in"))), d.get("assigned_to")))
                db.log("api","lead.create",cur.lastrowid)
                return self.send_json(201, {"id": cur.lastrowid, "duplicate_of": [r["id"] for r in dup], **s})
            m = re.match(r"^/leads/(\d+)$", path)
            if m and method == "PATCH":
                if not self.need("leads_write"): return
                ops.ensure_tables(db)
                if self.role() == "staff":
                    own = db.rows("SELECT id FROM leads WHERE id=? AND assigned_to=?",
                                  (int(m.group(1)), self.user()["name"]))
                    if not own: return self.send_json(403, {"error":"ye lead tumhe assigned nahi hai"})
                d = self.body_json()
                if self.role() == "staff" and d.get("assigned_to") not in (None, self.user()["name"]):
                    return self.send_json(403, {"error":"staff lead dusre ko nahi de sakta"})
                sets, args = [], []
                ops.ensure_tables(db)
                for f in ("status","booked","amount","assigned_to","responded_at","opt_in","consent","gclid","source"):
                    if f in d: sets.append(f"{f}=?"); args.append(d[f])
                if not sets: return self.send_json(400, {"error":"nothing to update"})
                sets.append("updated_at=CURRENT_TIMESTAMP")
                args.append(int(m.group(1))); db.q(f"UPDATE leads SET {','.join(sets)} WHERE id=?", args)
                db.log("api","lead.update",m.group(1)); return self.send_json(200, {"ok": True})
            if path == "/spend" and method == "POST":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                d = self.body_json()
                if isinstance(d.get("amount"), bool):
                    return self.send_json(400, {"error":"amount number hona chahiye"})
                amt = float(d.get("amount", 0))
                if not math.isfinite(amt) or amt < 0:
                    return self.send_json(400, {"error":"amount must be a finite number >= 0"})
                # platform naya field hai; channel purana naam hai, dono chalte hain.
                # platform diya gaya ho aur unknown ho to 400 (guess nahi);
                # sirf legacy channel unknown ho to 'other' bucket, channel as-is save.
                if d.get("platform") is not None:
                    platform = budget_guard_x.normalize_platform(d.get("platform"))
                    if platform is None:
                        return self.send_json(400, {"error":"platform google/meta/other mein se ho"})
                    channel = str(d.get("channel") or platform)
                else:
                    channel = str(d.get("channel") or "google")
                    platform = budget_guard_x.normalize_platform(channel, default="other")
                date = d.get("date") or datetime.date.today().isoformat()
                try:
                    datetime.date.fromisoformat(str(date))
                except ValueError:
                    return self.send_json(400, {"error":"date YYYY-MM-DD mein ho"})
                budget_guard_x.ensure_spend_schema(db)
                db.q("INSERT INTO spend(date,amount,channel,platform) VALUES(?,?,?,?)",
                     (str(date), amt, channel, platform))
                spent = self.today_spend(); ops.budget_alert(db, spent, CAP)
                return self.send_json(201, {**budget_status(spent),
                    "date": str(date), "channel": channel, "platform": platform,
                    "cross_platform": budget_guard_x.status_from_db(db, cap=CAP)})
            if path == "/budget" and method == "GET":
                # cross_platform bhi isi mein hai, isliye wahi role gate jo
                # /budget/cross-platform par hai (client = report only).
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                return self.send_json(200, {**budget_status(self.today_spend()),
                    "cross_platform": budget_guard_x.status_from_db(db, cap=CAP)})
            if path == "/budget/cross-platform" and method == "GET":
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                params = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
                def _opt_float(name):
                    return float(params[name]) if params.get(name) not in (None, "") else None
                date = params.get("date") or None
                if date:
                    datetime.date.fromisoformat(date)  # galat date par 400 (ValueError handler)
                return self.send_json(200, budget_guard_x.status_from_db(
                    db, cap=CAP, date=date,
                    google_budget=_opt_float("google_budget"),
                    meta_budget=_opt_float("meta_budget")))
            if path == "/budget/cross-platform/propose-pause" and method == "POST":
                # Proposal sirf approvals queue mein jata hai. Pause execute
                # yahan kabhi nahi hota; owner approval alag step hai.
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                d = self.body_json()
                status = budget_guard_x.status_from_db(
                    db, cap=CAP,
                    google_budget=d.get("google_budget"), meta_budget=d.get("meta_budget"))
                approval_id, note = budget_guard_x.propose_emergency_pause(db, status)
                return self.send_json(201 if approval_id else 200, {
                    "approval_id": approval_id, "note": note,
                    "auto_execute": False, "executed": False,
                    "cross_platform": status})
            if path == "/approvals" and method == "GET":
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                return self.send_json(200, {"approvals": db.rows("SELECT * FROM approvals ORDER BY id DESC LIMIT 200")})
            if path == "/approvals" and method == "POST":
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                d = self.body_json()
                if not str(d.get("title","")).strip(): return self.send_json(400, {"error":"title required"})
                cur = db.q("INSERT INTO approvals(title,detail) VALUES(?,?)",(d["title"], d.get("detail","")))
                return self.send_json(201, {"id": cur.lastrowid, "status": "pending"})
            m = re.match(r"^/approvals/(\d+)/decide$", path)
            if m and method == "POST":
                if self.role() != "owner": return self.send_json(403, {"error":"approval faisla owner hi karega"})
                d = self.body_json()
                if d.get("decision") not in ("approved","rejected"): return self.send_json(400, {"error":"decision approved/rejected"})
                db.q("UPDATE approvals SET status=?,decided_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending'",(d["decision"], int(m.group(1))))
                db.log("owner","approval.decide",f"{m.group(1)} {d['decision']}")
                return self.send_json(200, {"ok": True})
            if path == "/competitors" and method == "GET":
                return self.send_json(200, {"competitors": db.rows("SELECT * FROM competitors ORDER BY id DESC LIMIT 200")})
            if path == "/competitors" and method == "POST":
                if self.role() not in ("owner", "staff"): return self.send_json(403, {"error":"owner/staff only"})
                d = self.body_json()
                if not str(d.get("name","")).strip(): return self.send_json(400, {"error":"name required"})
                cur = db.q("INSERT INTO competitors(name,price,rating,reviews,offer) VALUES(?,?,?,?,?)",
                    (d["name"], d.get("price"), d.get("rating"), d.get("reviews"), d.get("offer","")))
                return self.send_json(201, {"id": cur.lastrowid})
            if path == "/report" and method == "GET":
                if not self.need("report"): return
                leads = db.rows("SELECT * FROM leads"); spend = db.rows("SELECT COALESCE(SUM(amount),0) s FROM spend")[0]["s"]
                booked = [l for l in leads if l["booked"]]; revenue = sum(l["amount"] or 0 for l in booked)
                qualified = [l for l in leads if (l["score"] or 0) >= 45]
                # Reconciled label sirf owner assert kar sakta hai, jab usne
                # payment/invoice se milan kar liya ho. Warna Actual/Platform-reported.
                params = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
                reconciled = self.role() == "owner" and \
                    str(params.get("reconciled", "")).lower() in ("1", "true", "yes")
                labels = events.metric_labels(reconciled=reconciled)
                return self.send_json(200, {"leads": len(leads), "qualified": len(qualified),
                    "bookings": len(booked), "revenue": revenue, "spend": spend,
                    "cost_per_lead": round(spend/len(qualified),2) if qualified and spend else None,
                    "cost_per_booking": round(spend/len(booked),2) if booked and spend else None,
                    "saving_target_per_customer": 300,
                    "reconciled": reconciled,
                    "source_of_truth": labels,
                    "labels": {k: v["label"] for k, v in labels.items()},
                    "label_definitions": events.SOURCE_OF_TRUTH_LABELS})

            if path == "/notifications" and method == "GET":
                if not self.need("notifications"): return
                ops.ensure_tables(db)
                return self.send_json(200, {"notifications": db.rows("SELECT * FROM notifications ORDER BY id DESC LIMIT 200")})
            m = re.match(r"^/notifications/(\d+)/ack$", path)
            if m and method == "POST":
                if not self.need("notifications"): return
                ops.ensure_tables(db)
                db.q("UPDATE notifications SET status='acked',acked_at=CURRENT_TIMESTAMP WHERE id=?", (int(m.group(1)),))
                return self.send_json(200, {"ok": True})
            if path == "/jobs" and method == "GET":
                if not self.need("notifications"): return
                scheduler.ensure_jobs(db)
                return self.send_json(200, {"jobs": db.rows("SELECT * FROM jobs ORDER BY name")})
            if path == "/jobs/run-due" and method == "POST":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                return self.send_json(200, {"ran": scheduler.run_due(db)})
            if path == "/users" and method == "POST":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                d = self.body_json()
                try: tok = ops.create_user(db, str(d.get("name","")).strip() or "user", d.get("role","staff"))
                except ValueError as e: return self.send_json(400, {"error": str(e)})
                return self.send_json(201, {"token_once": tok, "role": d.get("role","staff"),
                    "note": "Token sirf ek baar dikhta hai. Surakshit jagah rakho, chat mein mat bhejo."})
            if path == "/reviews" and method == "POST":
                if not self.need("reviews"): return
                d = self.body_json()
                if self.role() == "staff" and not db.rows(
                        "SELECT id FROM leads WHERE id=? AND assigned_to=?",
                        (int(d.get("lead_id",0) or 0), self.user()["name"])):
                    return self.send_json(403, {"error":"ye lead tumhe assigned nahi hai"})
                try: out = ops.create_review_request(db, int(d.get("lead_id",0)), str(d.get("review_link","")))
                except (ValueError, TypeError) as e: return self.send_json(400, {"error": str(e)})
                return self.send_json(201, out)
            if path == "/reviews" and method == "GET":
                if not self.need("reviews"): return
                ops.ensure_tables(db)
                return self.send_json(200, {"reviews": db.rows("SELECT * FROM review_requests ORDER BY id DESC LIMIT 200")})
            if path == "/followups" and method == "POST":
                if not self.need("followups"): return
                d = self.body_json()
                if self.role() == "staff" and not db.rows(
                        "SELECT id FROM leads WHERE id=? AND assigned_to=?",
                        (int(d.get("lead_id",0) or 0), self.user()["name"])):
                    return self.send_json(403, {"error":"ye lead tumhe assigned nahi hai"})
                try: out = ops.schedule_followups(db, int(d.get("lead_id",0)))
                except (ValueError, TypeError) as e: return self.send_json(400, {"error": str(e)})
                return self.send_json(201, {"followups": out})
            if path == "/followups/due" and method == "GET":
                if not self.need("followups"): return
                return self.send_json(200, {"due": ops.due_followups(db)})
            if path == "/exports/offline-conversions" and method == "GET":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                text, skipped = ops.offline_conversion_csv(db)
                return self.send_json(200, {"csv": text, "skipped_no_gclid_or_consent": skipped})
            if path == "/data-quality" and method == "GET":
                if not self.need("report"): return
                return self.send_json(200, {**ops.data_quality(db),
                    "response_time": ops.response_time_median(db)})
            if path == "/backup" and method == "POST":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                return self.send_json(200, scheduler.run_job(db, "weekly_backup"))
            if path == "/sync/leads" and method == "POST":
                # Dashboard sync: client_uid upsert. Staff dusre ki lead chhu
                # nahi sakta, assignment sync se kabhi nahi badalta, delete
                # tombstone se hota hai. Server har lead ko stable uid deta hai.
                if not self.need("leads_write"): return
                ops.ensure_tables(db)
                d = self.body_json(limit=1048576)
                incoming = d.get("leads") or []
                deletes = d.get("deleted_uids") or []
                if not isinstance(incoming, list) or len(incoming) > 500:
                    return self.send_json(400, {"error":"leads list chahiye, max 500"})
                # purani server lead ko stable uid do (duplicate rok)
                for r in db.rows("SELECT id FROM leads WHERE client_uid IS NULL"):
                    db.q("UPDATE leads SET client_uid=? WHERE id=?", (f"srv{r['id']}", r["id"]))
                pushed = skipped = deleted = 0
                for uid in deletes[:500]:
                    if self.role() == "staff":
                        cur = db.q("DELETE FROM leads WHERE client_uid=? AND assigned_to=?",
                                   (str(uid)[:80], self.user()["name"]))
                    else:
                        cur = db.q("DELETE FROM leads WHERE client_uid=?", (str(uid)[:80],))
                    deleted += cur.rowcount
                for item in incoming:
                    try:
                        if not isinstance(item, dict) or not item.get("client_uid"):
                            skipped += 1; continue
                        if not all(isinstance(item.get(k, ""), (str, int, float, bool, type(None)))
                                   for k in ("name","phone","notes","source","assigned_to")):
                            skipped += 1; continue
                        if validate_lead(item):
                            skipped += 1; continue
                        amount = float(item.get("amount") or 0)
                        import math as _math
                        if not _math.isfinite(amount) or amount < 0:
                            skipped += 1; continue
                    except (TypeError, ValueError):
                        skipped += 1; continue
                    uid = str(item["client_uid"])[:80]
                    exists = db.rows("SELECT id, assigned_to, source FROM leads WHERE client_uid=?", (uid,))
                    if exists and self.role() == "staff" and exists[0]["assigned_to"] != self.user()["name"]:
                        skipped += 1; continue  # dusre ki lead hijack nahi hogi
                    sc = score_lead(item)
                    # assignment/source sync se nahi badalta (purana hi rahega)
                    assigned = exists[0]["assigned_to"] if exists else (
                        self.user()["name"] if self.role() == "staff" else item.get("assigned_to"))
                    source = exists[0]["source"] if exists and exists[0]["source"] else (item.get("source") or "dashboard")
                    vals = (str(item["name"])[:200], str(item["phone"])[:20], item.get("service_match"),
                            item.get("price_accepted"), item.get("area_match"), item.get("time_ready"),
                            str(item.get("notes",""))[:2000], sc["score"], sc["stage"], sc["reason"],
                            1 if item.get("booked") else 0, amount if item.get("booked") else 0,
                            source, assigned)
                    if exists:
                        db.q("UPDATE leads SET name=?,phone=?,service_match=?,price_accepted=?,area_match=?,"
                             "time_ready=?,notes=?,score=?,stage=?,reason=?,booked=?,amount=?,source=?,"
                             "assigned_to=?,updated_at=CURRENT_TIMESTAMP WHERE client_uid=?", vals + (uid,))
                    else:
                        db.q("INSERT INTO leads(name,phone,service_match,price_accepted,area_match,time_ready,"
                             "notes,score,stage,reason,booked,amount,source,assigned_to,client_uid,updated_at) "
                             "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)", vals + (uid,))
                    pushed += 1
                if self.role() == "staff":
                    server = db.rows("SELECT * FROM leads WHERE assigned_to=? ORDER BY id DESC LIMIT 500",
                                     (self.user()["name"],))
                else:
                    server = db.rows("SELECT * FROM leads ORDER BY id DESC LIMIT 500")
                db.log("api", "sync.leads", f"pushed={pushed} skipped={skipped} deleted={deleted}")
                return self.send_json(200, {"pushed": pushed, "skipped": skipped,
                                            "deleted": deleted, "leads": server})
            if path in ("/exports/leads.csv", "/exports/competitors.csv") and method == "GET":
                if "leads" in path and self.role() != "owner":
                    return self.send_json(403, {"error":"lead CSV export owner only"})
                if "competitors" in path and self.role() not in ("owner", "staff"):
                    return self.send_json(403, {"error":"owner/staff only"})
                kind = "leads" if "leads" in path else "competitors"
                return self.send_csv(200, csv_io.export_csv(db, kind), f"ads-os-{kind}.csv")
            if path == "/imports/leads" and method == "POST":
                if not self.need("leads_write"): return
                raw = self.body_raw(limit=1048576)
                try:
                    text = raw.decode("utf-8-sig")
                except UnicodeDecodeError:
                    return self.send_json(400, {"error":"CSV UTF-8 mein bhejo"})
                staff = self.role() == "staff"
                return self.send_json(200, csv_io.import_leads_csv(
                    db, text, default_assigned=self.user()["name"] if staff else None,
                    force_assigned=self.user()["name"] if staff else None,
                    trusted=self.role() == "owner"))
            if path == "/queue/run" and method == "POST":
                if self.role() != "owner": return self.send_json(403, {"error":"owner only"})
                return self.send_json(200, worker.run_once(db))
            if path == "/queue/status" and method == "GET":
                if not self.need("notifications"): return
                integrations.ensure_tables(db); ops.ensure_notifications_queue(db)
                return self.send_json(200, {
                    "webhook_queue": db.rows("SELECT status,COUNT(*) n FROM webhook_queue GROUP BY status"),
                    "notifications": db.rows("SELECT status,COUNT(*) n FROM notifications GROUP BY status")})
            return self.send_json(404, {"error":"not found"})
        except (ValueError, json.JSONDecodeError) as e:
            return self.send_json(400, {"error": str(e)})
        except Exception as e:
            sys.stderr.write(f"ERROR {e!r}\n"); return self.send_json(500, {"error":"internal error"})
    def today_spend(self):
        r = self.db.rows("SELECT COALESCE(SUM(amount),0) s FROM spend WHERE date=date('now','localtime')")
        return r[0]["s"]
    def do_GET(self): self.handle_req("GET")
    def do_POST(self): self.handle_req("POST")
    def do_PATCH(self): self.handle_req("PATCH")
    def do_OPTIONS(self): self.handle_req("OPTIONS")

def main():
    token = os.environ.get("ADSOS_TOKEN")
    if not token: print("ADSOS_TOKEN set karo pehle (secret, repo mein mat likho)"); return 2
    Handler.db = DB(); Handler.token = token
    port = int(os.environ.get("ADSOS_PORT", "8787"))
    host = os.environ.get("ADSOS_HOST", "127.0.0.1")
    print(f"Ads OS backend http://{host}:{port}  cap=₹{CAP}/day")
    print("Public internet par seedha mat kholo — HTTPS reverse proxy peeche rakho (docs/https-hosting.md)")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
if __name__ == "__main__": sys.exit(main())
