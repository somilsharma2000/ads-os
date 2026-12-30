import json, os, sys, threading, unittest, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from http.server import ThreadingHTTPServer
from backend.db import DB
from backend.app import Handler, budget_status, validate_lead

class TestBackend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Handler.db = DB(":memory:"); Handler.token = "test-token"
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def call(self, method, path, data=None, token="test-token"):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method,
            data=json.dumps(data).encode() if data is not None else None,
            headers={"Content-Type":"application/json","X-AdsOS-Token":token})
        try:
            with urllib.request.urlopen(req) as r: return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e: return e.code, json.loads(e.read())
    def test_health_no_auth(self):
        s,b = self.call("GET","/health",token=""); self.assertEqual(s,200); self.assertTrue(b["ok"])
    def test_auth_required(self):
        s,_ = self.call("GET","/leads",token="wrong"); self.assertEqual(s,401)
    def test_lead_hot_and_spam(self):
        s,b = self.call("POST","/leads",{"name":"A","phone":"9876543210","service_match":"yes","price_accepted":"yes","area_match":"yes","time_ready":"yes"})
        self.assertEqual(s,201); self.assertEqual(b["score"],100)
        s,b = self.call("POST","/leads",{"name":"B","phone":"123","notes":"job vacancy"})
        self.assertEqual(s,400)  # invalid phone validation
    def test_spend_budget_alert(self):
        import datetime
        today = datetime.date.today().isoformat()
        s,b = self.call("POST","/spend",{"date":today,"amount":4600})
        self.assertEqual(b["state"],"ALERT"); self.assertEqual(b["pct"],92.0)
    def test_approval_flow(self):
        s,b = self.call("POST","/approvals",{"title":"Budget badhao","detail":"test"})
        self.assertEqual(s,201)
        s,b = self.call("POST",f"/approvals/{b['id']}/decide",{"decision":"approved"})
        self.assertEqual(s,200)
    def test_report(self):
        s,b = self.call("GET","/report"); self.assertEqual(s,200); self.assertIn("cost_per_lead",b)
    def test_budget_rules(self):
        self.assertEqual(budget_status(1000)["state"],"OK")
        self.assertEqual(budget_status(3600)["state"],"WATCH")
        self.assertEqual(budget_status(5000)["state"],"STOP")
    def test_validate(self):
        self.assertTrue(validate_lead({"name":"","phone":"1"}))
if __name__ == "__main__": unittest.main()
