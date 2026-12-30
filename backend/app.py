#!/usr/bin/env python3
"""Ads OS backend API. Stdlib http.server + SQLite.
Run: ADSOS_TOKEN=change-me python3 -m backend.app  (port ADSOS_PORT, default 8787)
Auth: header X-AdsOS-Token must match ADSOS_TOKEN. No token set = server refuses start.
Endpoints: GET /health, GET/POST /leads, PATCH /leads/<id>, GET/POST /spend,
GET /budget, GET/POST /approvals, POST /approvals/<id>/decide,
GET/POST /competitors, GET /report, GET /integrations, GET /webhooks/events,
POST /webhooks/<provider> (HMAC signature auth, token nahi),
GET /webhooks/<provider> (Meta/WhatsApp hub verification)
Money rules: cap default 5000/day, WATCH 70%, ALERT 90%, STOP >=100%.
"""
import json, os, re, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend import integrations, ops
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
    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def body_json(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 65536: raise ValueError("body too large")
        return json.loads(self.rfile.read(n) or b"{}")
    def body_raw(self, limit=integrations.MAX_WEBHOOK_BYTES):
        n = int(self.headers.get("Content-Length") or 0)
        if n > limit: raise ValueError("body too large")
        return self.rfile.read(n)
    def send_text(self, code, text):
        body = str(text).encode()
        self.send_response(code); self.send_header("Content-Type","text/plain")
        self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def auth(self):
        return self.role() is not None
    def role(self):
        return ops.role_for_token(self.db, self.headers.get("X-AdsOS-Token"), self.token)
    def need(self, perm):
        if ops.allowed(self.role(), perm): return True
        self.send_json(403, {"error": f"role {self.role()} ko {perm} permission nahi"})
        return False
    def handle_req(self, method):
        try:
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
                return self.send_json(200, {"connectors": integrations.registry(db)})
            if path == "/webhooks/events" and method == "GET":
                integrations.ensure_tables(db)
                return self.send_json(200, {"events": db.rows(
                    "SELECT id,provider,event_type,external_id,signature_ok,status,created_at "
                    "FROM webhook_events ORDER BY id DESC LIMIT 200")})
            if path == "/leads" and method == "GET":
                if not self.need("leads_read"): return
                return self.send_json(200, {"leads": db.rows("SELECT * FROM leads ORDER BY id DESC LIMIT 200")})
            if path == "/leads" and method == "POST":
                if not self.need("leads_write"): return
                d = self.body_json(); errs = validate_lead(d)
                if errs: return self.send_json(400, {"error": errs})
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
                d = self.body_json()
                sets, args = [], []
                ops.ensure_tables(db)
                for f in ("status","booked","amount","assigned_to","responded_at","opt_in","consent","gclid","source"):
                    if f in d: sets.append(f"{f}=?"); args.append(d[f])
                if not sets: return self.send_json(400, {"error":"nothing to update"})
                args.append(int(m.group(1))); db.q(f"UPDATE leads SET {','.join(sets)} WHERE id=?", args)
                db.log("api","lead.update",m.group(1)); return self.send_json(200, {"ok": True})
            if path == "/spend" and method == "POST":
                d = self.body_json()
                amt = float(d.get("amount", 0))
                if amt < 0: return self.send_json(400, {"error":"amount must be >= 0"})
                db.q("INSERT INTO spend(date,amount,channel) VALUES(?,?,?)",(d.get("date"), amt, d.get("channel","google")))
                spent = self.today_spend(); ops.budget_alert(db, spent, CAP)
                return self.send_json(201, budget_status(spent))
            if path == "/budget" and method == "GET":
                return self.send_json(200, budget_status(self.today_spend()))
            if path == "/approvals" and method == "GET":
                return self.send_json(200, {"approvals": db.rows("SELECT * FROM approvals ORDER BY id DESC LIMIT 200")})
            if path == "/approvals" and method == "POST":
                d = self.body_json()
                if not str(d.get("title","")).strip(): return self.send_json(400, {"error":"title required"})
                cur = db.q("INSERT INTO approvals(title,detail) VALUES(?,?)",(d["title"], d.get("detail","")))
                return self.send_json(201, {"id": cur.lastrowid, "status": "pending"})
            m = re.match(r"^/approvals/(\d+)/decide$", path)
            if m and method == "POST":
                d = self.body_json()
                if d.get("decision") not in ("approved","rejected"): return self.send_json(400, {"error":"decision approved/rejected"})
                db.q("UPDATE approvals SET status=?,decided_at=CURRENT_TIMESTAMP WHERE id=? AND status='pending'",(d["decision"], int(m.group(1))))
                db.log("owner","approval.decide",f"{m.group(1)} {d['decision']}")
                return self.send_json(200, {"ok": True})
            if path == "/competitors" and method == "GET":
                return self.send_json(200, {"competitors": db.rows("SELECT * FROM competitors ORDER BY id DESC LIMIT 200")})
            if path == "/competitors" and method == "POST":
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
                return self.send_json(200, {"leads": len(leads), "qualified": len(qualified),
                    "bookings": len(booked), "revenue": revenue, "spend": spend,
                    "cost_per_lead": round(spend/len(qualified),2) if qualified and spend else None,
                    "cost_per_booking": round(spend/len(booked),2) if booked and spend else None,
                    "saving_target_per_customer": 300})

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

def main():
    token = os.environ.get("ADSOS_TOKEN")
    if not token: print("ADSOS_TOKEN set karo pehle (secret, repo mein mat likho)"); return 2
    Handler.db = DB(); Handler.token = token
    port = int(os.environ.get("ADSOS_PORT", "8787"))
    print(f"Ads OS backend http://127.0.0.1:{port}  cap=₹{CAP}/day")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
if __name__ == "__main__": sys.exit(main())
