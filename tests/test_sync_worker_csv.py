import json, os, sys, threading, time, unittest, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from http.server import ThreadingHTTPServer
from backend.db import DB
from backend import csv_io, integrations, ops, worker
from backend.app import Handler

class TestCsv(unittest.TestCase):
    def setUp(self): self.db = DB(":memory:")
    def test_import_dedupe_and_errors(self):
        text = ("name,phone,service,price,area,time,booked,amount\n"
                "Asha,9876543210,yes,yes,yes,yes,yes,999\n"
                "Dup,919876543210,yes,yes,yes,yes,no,0\n"
                "Bad,123,yes,yes,yes,yes,no,0\n")
        out = csv_io.import_leads_csv(self.db, text)
        self.assertEqual(out["imported"], 1)
        self.assertEqual(out["skipped"], 2)
        self.assertEqual(len(out["errors"]), 2)
        lead = self.db.rows("SELECT * FROM leads")[0]
        self.assertEqual(lead["score"], 100)
        self.assertEqual(lead["amount"], 999)
    def test_import_bad_header(self):
        out = csv_io.import_leads_csv(self.db, "foo,bar\n1,2\n")
        self.assertEqual(out["imported"], 0)
    def test_export_roundtrip(self):
        csv_io.import_leads_csv(self.db, "name,phone\nAsha,9876543210\n")
        text = csv_io.export_csv(self.db, "leads")
        self.assertIn("Asha", text)
        db2 = DB(":memory:")
        out = csv_io.import_leads_csv(db2, text)
        self.assertEqual(out["imported"], 1)

class TestWorker(unittest.TestCase):
    def setUp(self): self.db = DB(":memory:")
    def test_inbound_webhook_creates_lead(self):
        env = {"ADSOS_WEBHOOK_SECRET": "s3cret"}
        body = json.dumps({"event_type": "lead_created", "event_id": "e1",
                           "name": "Ravi", "phone": "9876543210"}).encode()
        sig = integrations.sign_payload("s3cret", body)
        code, _ = integrations.handle_webhook(self.db, "webhooks_in", body,
                                              {"X-AdsOS-Signature": sig}, env=env)
        self.assertEqual(code, 202)
        out = worker.run_once(self.db, env=env)
        self.assertEqual(out["queue"]["done"], 1)
        leads = self.db.rows("SELECT * FROM leads")
        self.assertEqual(len(leads), 1)
        self.assertEqual(leads[0]["source"], "webhook")
    def test_outbound_retry_then_dead(self):
        env = {"ADSOS_WEBHOOK_OUT_URL": "https://example.invalid/hook"}
        jid, err = integrations.enqueue_outgoing(self.db, "lead_created", {"id": 1}, env=env)
        self.assertIsNotNone(jid)
        def fail(url, body, headers): raise RuntimeError("boom")
        now = int(time.time()) + 10
        for _ in range(5):
            out = worker.run_once(self.db, sender=fail, env=env, now=now)
            now += 10000  # backoff paar
        row = self.db.rows("SELECT * FROM webhook_queue WHERE id=?", (jid,))[0]
        self.assertEqual(row["status"], "dead")
        self.assertEqual(row["attempts"], 5)
    def test_notification_no_url_stays_queued(self):
        ops.notify(self.db, "budget", "Budget ALERT", dedup_key="t1")
        out = worker.process_notifications(self.db, env={})
        self.assertEqual(out["sent"], 0)
        self.assertEqual(self.db.rows("SELECT status FROM notifications")[0]["status"], "queued")
    def test_notification_sent_with_sender(self):
        ops.notify(self.db, "budget", "Budget ALERT", dedup_key="t2")
        sent = []
        out = worker.process_notifications(
            self.db, sender=lambda u, b, h: sent.append((u, b)),
            env={"ADSOS_WEBHOOK_OUT_URL": "https://example.com/hook",
                 "ADSOS_WEBHOOK_OUT_SECRET": "x"})
        self.assertEqual(out["sent"], 1)
        self.assertEqual(self.db.rows("SELECT status FROM notifications")[0]["status"], "sent")

class TestSyncStaffApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = DB(":memory:")
        Handler.db = cls.db
        Handler.token = "owner-tok"
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.staff_tok = ops.create_user(cls.db, "Staff1", "staff")
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def req(self, method, path, body=None, token="owner-tok", raw=None, ctype="application/json"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method,
                                   headers={"Content-Type": ctype, "X-AdsOS-Token": token})
        try:
            with urllib.request.urlopen(r) as resp:
                return resp.status, resp.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
    def test_sync_upsert_no_duplicate(self):
        lead = {"client_uid": "u-test-1", "name": "Asha", "phone": "9876543210",
                "service_match": "yes", "price_accepted": "yes",
                "area_match": "yes", "time_ready": "yes"}
        code, body = self.req("POST", "/sync/leads", {"leads": [lead]})
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["pushed"], 1)
        code, body = self.req("POST", "/sync/leads", {"leads": [{**lead, "booked": True, "amount": 999}]})
        data = json.loads(body)
        rows = [l for l in data["leads"] if l["client_uid"] == "u-test-1"]
        self.assertEqual(len(rows), 1)          # dobara sync = duplicate nahi
        self.assertEqual(rows[0]["booked"], 1)  # update lag gaya
    def test_staff_only_assigned(self):
        self.req("POST", "/leads", {"name": "OwnerLead", "phone": "9876543211",
                                    "assigned_to": "KoiAur"})
        code, body = self.req("POST", "/leads",
                              {"name": "StaffLead", "phone": "9876543212"}, token=self.staff_tok)
        self.assertEqual(code, 201)
        code, body = self.req("GET", "/leads", token=self.staff_tok)
        names = [l["name"] for l in json.loads(body)["leads"]]
        self.assertIn("StaffLead", names)
        self.assertNotIn("OwnerLead", names)
        # dusre ki lead badalna mana
        other = self.db.rows("SELECT id FROM leads WHERE name='OwnerLead'")[0]["id"]
        code, _ = self.req("PATCH", f"/leads/{other}", {"booked": 1}, token=self.staff_tok)
        self.assertEqual(code, 403)
    def test_csv_endpoints(self):
        code, body = self.req("POST", "/imports/leads", raw=b"name,phone\nCsvLead,9876543213\n",
                              ctype="text/csv")
        self.assertEqual(json.loads(body)["imported"], 1)
        code, body = self.req("GET", "/exports/leads.csv")
        self.assertEqual(code, 200)
        self.assertIn("CsvLead", body)
    def test_queue_status(self):
        code, body = self.req("GET", "/queue/status")
        self.assertEqual(code, 200)
        self.assertIn("webhook_queue", json.loads(body))

if __name__ == "__main__":
    unittest.main()

class TestQaRegressions(unittest.TestCase):
    """Independent QA probes — ye dobara kabhi pass nahi hone chahiye."""
    @classmethod
    def setUpClass(cls):
        cls.db = DB(":memory:")
        Handler.db = cls.db; Handler.token = "owner-tok"
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.staff = ops.create_user(cls.db, "StaffQ", "staff")
        cls.client = ops.create_user(cls.db, "ClientQ", "client")
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def req(self, method, path, body=None, token="owner-tok", raw=None, ctype="application/json"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        r = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=data, method=method,
                                   headers={"Content-Type": ctype, "X-AdsOS-Token": token})
        try:
            with urllib.request.urlopen(r) as resp: return resp.status, resp.read().decode()
        except urllib.error.HTTPError as e: return e.code, e.read().decode()
    def test_staff_sync_cannot_hijack(self):
        lead = {"client_uid": "U1", "name": "Victim", "phone": "9876543210",
                "booked": True, "amount": 3500, "assigned_to": "KoiAur"}
        self.req("POST", "/sync/leads", {"leads": [lead]})
        code, body = self.req("POST", "/sync/leads",
                              {"leads": [{**lead, "name": "Attacker", "booked": False, "amount": 0}]},
                              token=self.staff)
        row = self.db.rows("SELECT * FROM leads WHERE client_uid='U1'")[0]
        self.assertEqual(row["name"], "Victim")
        self.assertEqual(row["booked"], 1)
        self.assertEqual(row["assigned_to"], "KoiAur")
    def test_client_staff_cannot_export_leads(self):
        for tok in (self.client, self.staff):
            code, _ = self.req("GET", "/exports/leads.csv", token=tok)
            self.assertEqual(code, 403)
    def test_client_cannot_spend_or_approve(self):
        self.assertEqual(self.req("POST", "/spend", {"amount": 9999}, token=self.client)[0], 403)
        code, body = self.req("POST", "/approvals", {"title": "x"})
        aid = json.loads(body)["id"]
        self.assertEqual(self.req("POST", f"/approvals/{aid}/decide",
                                  {"decision": "approved"}, token=self.client)[0], 403)
    def test_csv_formula_injection_neutralised(self):
        db = DB(":memory:")
        csv_io.import_leads_csv(db, 'name,phone,notes\n"=2+5",9876543210,"@SUM(1+1)"\n')
        out = csv_io.export_csv(db, "leads")
        self.assertIn("'=2+5", out)
        self.assertIn("'@SUM", out)
    def test_sync_bad_item_skipped_not_500(self):
        code, body = self.req("POST", "/sync/leads", {"leads": [
            {"client_uid": "U2", "name": "Good", "phone": "9876543214"},
            {"client_uid": "U3", "name": {"x": 1}, "phone": "9876543215"},
            {"client_uid": "U4", "name": "Neg", "phone": "9876543216", "booked": True, "amount": -5000}]})
        self.assertEqual(code, 200)
        data = json.loads(body)
        self.assertEqual(data["pushed"], 1)
        self.assertEqual(data["skipped"], 2)
    def test_server_lead_gets_stable_uid(self):
        self.req("POST", "/leads", {"name": "NoUid", "phone": "9876543217"})
        code, body = self.req("POST", "/sync/leads", {"leads": []})
        rows = [l for l in json.loads(body)["leads"] if l["name"] == "NoUid"]
        self.assertTrue(rows[0]["client_uid"].startswith("srv"))
