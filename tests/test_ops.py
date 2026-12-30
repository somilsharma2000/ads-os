import json, os, sys, tempfile, threading, unittest, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from http.server import ThreadingHTTPServer
from backend.db import DB
from backend import ops, scheduler
from backend.app import Handler
from tools.seed_competitors import seed, first_num

def booked_lead(db, **kw):
    ops.ensure_tables(db)
    cur = db.q("INSERT INTO leads(name,phone,score,stage,booked,amount,source,gclid,consent,opt_in) VALUES(?,?,?,?,?,?,?,?,?,?)",
               (kw.get("name","Test"), kw.get("phone","9876543210"), 90, "hot",
                kw.get("booked",1), kw.get("amount",1500), kw.get("source","google"),
                kw.get("gclid","GCLID123"), kw.get("consent",1), kw.get("opt_in",1)))
    return cur.lastrowid

class TestOps(unittest.TestCase):
    def setUp(self): self.db = DB(":memory:")
    def test_budget_alert_dedup(self):
        s1,n1 = ops.budget_alert(self.db, 4600, 5000, day="2026-12-30")
        s2,n2 = ops.budget_alert(self.db, 4700, 5000, day="2026-12-30")
        self.assertEqual(s1,"ALERT"); self.assertIsNotNone(n1); self.assertIsNone(n2)
        self.assertEqual(ops.budget_alert(self.db, 100, 5000)[0], "OK")
    def test_roles(self):
        tok = ops.create_user(self.db, "Staff1", "staff")
        self.assertEqual(ops.role_for_token(self.db, tok, "owner-tok"), "staff")
        self.assertEqual(ops.role_for_token(self.db, "owner-tok", "owner-tok"), "owner")
        self.assertIsNone(ops.role_for_token(self.db, "galat", "owner-tok"))
        self.assertTrue(ops.allowed("staff","leads_write"))
        self.assertFalse(ops.allowed("client","leads_read"))
        self.assertTrue(ops.allowed("client","report"))
    def test_review_neutral_draft_only(self):
        lid = booked_lead(self.db)
        out = ops.create_review_request(self.db, lid, "https://g.page/r/example")
        self.assertEqual(out["status"], "draft")
        self.assertIn("achha ya bura", out["message"])
        lid2 = booked_lead(self.db, booked=0, phone="9876543211")
        with self.assertRaises(ValueError): ops.create_review_request(self.db, lid2, "x")
    def test_followup_optin_gate(self):
        lid = booked_lead(self.db, opt_in=0)
        ops.schedule_followups(self.db, lid)
        due = ops.due_followups(self.db)
        steps = [d["step"] for d in due]
        self.assertIn("booking_reminder", steps)
        self.assertNotIn("reactivation_35d", steps)  # opt-in bina nahi, due bhi nahi
    def test_offline_export_consent_gate(self):
        booked_lead(self.db)
        booked_lead(self.db, phone="9876543212", gclid=None, consent=0)
        text, skipped = ops.offline_conversion_csv(self.db)
        self.assertIn("GCLID123", text); self.assertEqual(skipped, 1)
        self.assertIn("Conversion Value", text)
    def test_backup_restore_verify(self):
        booked_lead(self.db)
        with tempfile.TemporaryDirectory() as td:
            dest = os.path.join(td, "b.db")
            ops.backup(self.db, dest)
            check = ops.verify_backup(dest)
            self.assertTrue(check["ok"]); self.assertEqual(check["counts"]["leads"], 1)
    def test_scheduler_jobs(self):
        with tempfile.TemporaryDirectory() as td:
            os.environ["ADSOS_BACKUP_DIR"] = td
            ran = scheduler.run_due(self.db)
            self.assertIn("budget_check", ran); self.assertIn("daily_report", ran)
            self.assertTrue(ran["weekly_backup"]["verify_ok"])
            self.assertEqual(scheduler.run_due(self.db), {})  # dobara due nahi
    def test_data_quality_and_response(self):
        booked_lead(self.db); booked_lead(self.db)  # same phone duplicate
        q = ops.data_quality(self.db)
        self.assertTrue(q["duplicate_phones"])
        self.assertIsNone(ops.response_time_median(self.db)["median_minutes"])
    def test_seed_competitors(self):
        self.assertEqual(first_num("4.9 Google; 4.5 Justdial"), 4.9)
        self.assertIsNone(first_num("NOT VERIFIED"))
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "c.csv")
            open(p,"w").write("name,area,rating,reviews,price\nSpa A,Mansarovar,4.8,112,Rs999\nSpa A,Mansarovar,4.8,112,Rs999\n")
            made, skipped = seed(p, self.db)
            self.assertEqual((made, skipped), (1, 1))

class TestOpsAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Handler.db = DB(":memory:"); Handler.token = "owner-test"
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def call(self, method, path, data=None, token="owner-test"):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method,
            data=json.dumps(data).encode() if data is not None else None,
            headers={"Content-Type":"application/json","X-AdsOS-Token":token})
        try:
            with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
    def test_client_role_report_only(self):
        s,b = self.call("POST","/users",{"name":"Client","role":"client"})
        self.assertEqual(s,201); tok = b["token_once"]
        s,_ = self.call("GET","/report",token=tok); self.assertEqual(s,200)
        s,_ = self.call("GET","/leads",token=tok); self.assertEqual(s,403)
    def test_lead_dedup_flag_and_notifications(self):
        d = {"name":"A","phone":"9876501234","service_match":"yes","price_accepted":"yes",
             "area_match":"yes","time_ready":"yes","source":"google"}
        s,b = self.call("POST","/leads",d); self.assertEqual(s,201)
        s,b = self.call("POST","/leads",d); self.assertTrue(b["duplicate_of"])
        s,b = self.call("GET","/notifications"); self.assertEqual(s,200)
        s,b = self.call("GET","/data-quality"); self.assertIn("duplicate_phones", b)

if __name__ == "__main__": unittest.main()
