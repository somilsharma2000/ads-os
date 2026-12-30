import json, os, sys, threading, unittest, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from http.server import ThreadingHTTPServer
from backend.db import DB
from backend import integrations as I
from backend.app import Handler

SECRET = "test-webhook-secret"  # sirf test ka nakli secret, real credential nahi

class TestRegistry(unittest.TestCase):
    def test_all_connectors_present_and_complete(self):
        ids = {c["id"] for c in I.CONNECTORS}
        self.assertEqual(ids, {"google_ads","meta_ads","gbp","ga4","whatsapp_cloud",
                               "crm","google_sheets","webhooks_in","webhooks_out"})
        for c in I.CONNECTORS:
            for f in ("name","auth_type","required_env","approvals","capabilities","rate_limits"):
                self.assertTrue(c[f], f"{c['id']} missing {f}")
            self.assertIn("read", c["capabilities"]); self.assertIn("write", c["capabilities"])
            self.assertIn("internal_per_minute", c["rate_limits"])

    def test_status_derivation_never_auto_connected(self):
        c = I.BY_ID["google_ads"]
        self.assertEqual(I.derived_status(c, {}), "not_connected")
        self.assertEqual(I.derived_status(c, {"GOOGLE_ADS_DEVELOPER_TOKEN": "x"}), "pending")
        full = {k: "x" for k in c["required_env"]}
        self.assertEqual(I.derived_status(c, full), "pending")  # verify baki hai

    def test_registry_never_leaks_secret_values(self):
        env = {"GOOGLE_ADS_DEVELOPER_TOKEN": "super-secret-value"}
        blob = json.dumps(I.registry(DB(":memory:"), env=env))
        self.assertNotIn("super-secret-value", blob)
        self.assertIn("GOOGLE_ADS_DEVELOPER_TOKEN", blob)  # sirf naam dikhta hai

    def test_set_status_validation(self):
        db = DB(":memory:")
        I.set_status(db, "meta_ads", "error", "token expired")
        row = [c for c in I.registry(db, env={}) if c["id"] == "meta_ads"][0]
        self.assertEqual(row["status"], "error"); self.assertIn("expired", row["last_error"])
        with self.assertRaises(ValueError): I.set_status(db, "meta_ads", "live")
        with self.assertRaises(ValueError): I.set_status(db, "nope", "pending")

class TestHmac(unittest.TestCase):
    def test_sign_and_verify(self):
        sig = I.sign_payload(SECRET, b'{"a":1}')
        self.assertTrue(I.verify_hmac(SECRET, b'{"a":1}', sig))
        self.assertTrue(I.verify_hmac(SECRET, b'{"a":1}', sig[7:]))  # bare hex
        self.assertFalse(I.verify_hmac(SECRET, b'{"a":2}', sig))     # payload badla
        self.assertFalse(I.verify_hmac("galat", b'{"a":1}', sig))
        self.assertFalse(I.verify_hmac(SECRET, b'{"a":1}', ""))
        self.assertFalse(I.verify_hmac("", b'{"a":1}', sig))

class TestWebhookReceiver(unittest.TestCase):
    def setUp(self):
        self.db = DB(":memory:")
        self.env = {"ADSOS_WEBHOOK_SECRET_WHATSAPP_CLOUD": SECRET}
    def post(self, provider, payload, secret=SECRET, env=None):
        raw = json.dumps(payload).encode()
        headers = {"X-Hub-Signature-256": I.sign_payload(secret, raw)} if secret else {}
        return I.handle_webhook(self.db, provider, raw, headers, env=self.env if env is None else env)

    def test_valid_event_queued_and_logged(self):
        code, out = self.post("whatsapp_cloud", {"event_type": "messages", "id": "w1"})
        self.assertEqual(code, 202); self.assertTrue(out["queued"])
        ev = self.db.rows("SELECT * FROM webhook_events")
        self.assertEqual(len(ev), 1); self.assertEqual(ev[0]["signature_ok"], 1)
        self.assertEqual(ev[0]["status"], "queued")
        q = self.db.rows("SELECT * FROM webhook_queue")
        self.assertEqual(len(q), 1); self.assertEqual(q[0]["status"], "pending")

    def test_bad_signature_rejected_payload_not_saved(self):
        code, _ = self.post("whatsapp_cloud", {"id": "w2", "phone": "9876543210"}, secret="galat")
        self.assertEqual(code, 401)
        ev = self.db.rows("SELECT * FROM webhook_events")
        self.assertEqual(ev[0]["status"], "rejected"); self.assertIsNone(ev[0]["payload_json"])
        self.assertEqual(self.db.rows("SELECT * FROM webhook_queue"), [])

    def test_no_secret_configured_accepts_nothing(self):
        code, _ = self.post("whatsapp_cloud", {"id": "w3"}, env={})
        self.assertEqual(code, 503)
        self.assertEqual(self.db.rows("SELECT * FROM webhook_events"), [])

    def test_unknown_and_non_webhook_provider_404(self):
        self.assertEqual(self.post("hacker", {"id": "x"})[0], 404)
        self.assertEqual(self.post("gbp", {"id": "x"})[0], 404)      # GBP ka webhook nahi
        self.assertEqual(self.post("ga4", {"id": "x"})[0], 404)

    def test_duplicate_event_not_queued_twice(self):
        self.post("whatsapp_cloud", {"event_type": "messages", "id": "dup1"})
        code, out = self.post("whatsapp_cloud", {"event_type": "messages", "id": "dup1"})
        self.assertEqual(code, 200); self.assertTrue(out["duplicate"])
        self.assertEqual(len(self.db.rows("SELECT * FROM webhook_queue")), 1)

    def test_meta_shape_event_type(self):
        payload = {"object": "whatsapp_business_account",
                   "entry": [{"changes": [{"field": "messages"}]}]}
        code, out = self.post("whatsapp_cloud", payload)
        self.assertEqual(code, 202)

    def test_verify_challenge(self):
        env = {"ADSOS_WEBHOOK_VERIFY_TOKEN": "verify-me"}
        ok = {"hub.mode": "subscribe", "hub.verify_token": "verify-me", "hub.challenge": "12345"}
        self.assertEqual(I.verify_challenge(ok, env), "12345")
        self.assertIsNone(I.verify_challenge({**ok, "hub.verify_token": "galat"}, env))
        self.assertIsNone(I.verify_challenge(ok, {}))  # token set hi nahi

class TestQueue(unittest.TestCase):
    def setUp(self):
        self.db = DB(":memory:")
        env = {"ADSOS_WEBHOOK_SECRET_CRM": SECRET}
        raw = json.dumps({"event_type": "lead_created", "id": "c1"}).encode()
        I.handle_webhook(self.db, "crm", raw, {"X-AdsOS-Signature": I.sign_payload(SECRET, raw)}, env=env)

    def test_process_success(self):
        seen = []
        res = I.process_queue(self.db, lambda job: seen.append(job["id"]))
        self.assertEqual(res, {"done": 1, "retry": 0, "dead": 0}); self.assertEqual(len(seen), 1)
        self.assertEqual(self.db.rows("SELECT status FROM webhook_events")[0]["status"], "processed")

    def test_retry_backoff_then_dead(self):
        def fail(job): raise RuntimeError("server down")
        now = 1_000_000
        self.db.q("UPDATE webhook_queue SET next_retry_at=?", (now,))
        res = I.process_queue(self.db, fail, now=now)
        self.assertEqual(res["retry"], 1)
        job = self.db.rows("SELECT * FROM webhook_queue")[0]
        self.assertEqual(job["attempts"], 1)
        self.assertEqual(job["next_retry_at"], now + 30)  # pehla backoff 30s
        # due hone se pehle dobara nahi chalega
        self.assertEqual(I.process_queue(self.db, fail, now=now + 10)["retry"], 0)
        for i in range(4):  # kul 5 attempts -> dead
            self.db.q("UPDATE webhook_queue SET next_retry_at=0")
            I.process_queue(self.db, fail, now=now)
        job = self.db.rows("SELECT * FROM webhook_queue")[0]
        self.assertEqual(job["status"], "dead"); self.assertEqual(job["attempts"], 5)
        self.assertEqual(self.db.rows("SELECT status FROM webhook_events")[0]["status"], "failed")

    def test_backoff_grows_and_caps(self):
        self.assertEqual([I.backoff_seconds(a) for a in (1, 2, 3)], [30, 60, 120])
        self.assertEqual(I.backoff_seconds(20), 3600)

    def test_enqueue_outgoing_needs_url(self):
        job_id, err = I.enqueue_outgoing(self.db, "budget_alert", {"pct": 92}, env={})
        self.assertIsNone(job_id); self.assertIn("URL", err)
        job_id, err = I.enqueue_outgoing(self.db, "budget_alert", {"pct": 92},
                                         env={"ADSOS_WEBHOOK_OUT_URL": "https://example.invalid/hook"})
        self.assertIsNotNone(job_id)
        job = self.db.rows("SELECT * FROM webhook_queue WHERE id=?", (job_id,))[0]
        self.assertEqual(job["direction"], "out")
        self.assertIn("budget_alert", job["payload_json"])

class TestHttpWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Handler.db = DB(":memory:"); Handler.token = "test-token"
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        os.environ["ADSOS_WEBHOOK_SECRET_WEBHOOKS_IN"] = SECRET
        os.environ["ADSOS_WEBHOOK_VERIFY_TOKEN"] = "verify-me"
    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        os.environ.pop("ADSOS_WEBHOOK_SECRET_WEBHOOKS_IN", None)
        os.environ.pop("ADSOS_WEBHOOK_VERIFY_TOKEN", None)
    def call(self, method, path, raw=None, headers=None):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method,
                                     data=raw, headers=headers or {})
        try:
            with urllib.request.urlopen(req) as r: return r.status, r.read().decode()
        except urllib.error.HTTPError as e: return e.code, e.read().decode()

    def test_webhook_post_without_owner_token_but_with_signature(self):
        raw = json.dumps({"event_type": "lead_created", "id": "h1"}).encode()
        s, b = self.call("POST", "/webhooks/webhooks_in", raw,
                         {"Content-Type": "application/json",
                          "X-AdsOS-Signature": I.sign_payload(SECRET, raw)})
        self.assertEqual(s, 202); self.assertIn("queued", b)
        s, _ = self.call("POST", "/webhooks/webhooks_in", raw,
                         {"Content-Type": "application/json", "X-AdsOS-Signature": "sha256=bad"})
        self.assertEqual(s, 401)

    def test_hub_verification_get(self):
        s, b = self.call("GET", "/webhooks/whatsapp_cloud?hub.mode=subscribe"
                                "&hub.verify_token=verify-me&hub.challenge=999")
        self.assertEqual((s, b), (200, "999"))
        s, _ = self.call("GET", "/webhooks/whatsapp_cloud?hub.mode=subscribe"
                                "&hub.verify_token=galat&hub.challenge=999")
        self.assertEqual(s, 403)

    def test_integrations_endpoint_needs_token(self):
        s, _ = self.call("GET", "/integrations")
        self.assertEqual(s, 401)
        s, b = self.call("GET", "/integrations", headers={"X-AdsOS-Token": "test-token"})
        self.assertEqual(s, 200)
        data = json.loads(b)
        self.assertEqual(len(data["connectors"]), 9)
        self.assertNotIn(SECRET, b)  # secret value kabhi bahar nahi
        s, b = self.call("GET", "/webhooks/events", headers={"X-AdsOS-Token": "test-token"})
        self.assertEqual(s, 200); self.assertIn("events", json.loads(b))

if __name__ == "__main__":
    unittest.main()
