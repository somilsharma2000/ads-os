import datetime, json, os, sqlite3, sys, tempfile, threading, unittest
import urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "tools"))
from http.server import ThreadingHTTPServer
from backend import budget_guard_x as BX
from backend import events as EV
from backend import integrations as I
from backend.db import DB
from backend.app import Handler
import report_generator

TODAY = datetime.date.today().isoformat()


class TestCrossPlatformMath(unittest.TestCase):
    def test_combined_spend_vs_cap_and_states(self):
        s = BX.cross_platform_status(google_spend=1000, meta_spend=500, cap=5000)
        self.assertEqual(s["combined_spend"], 1500)
        self.assertEqual(s["pct_of_cap"], 30.0)
        self.assertEqual(s["headroom_to_cap"], 3500)
        self.assertEqual(s["state"], "OK")
        self.assertEqual(BX.cross_platform_status(3000, 600)["state"], "WATCH")   # 72%
        self.assertEqual(BX.cross_platform_status(4000, 600)["state"], "ALERT")   # 92%
        self.assertEqual(BX.cross_platform_status(4700, 300)["state"], "STOP")    # 100%
        self.assertEqual(BX.cross_platform_status(4700, 400)["state"], "STOP")    # over cap

    def test_operational_threshold_google_only(self):
        # Google 2x overspend risk: safe nominal = 5000/2 = 2500, reserve 2500.
        s = BX.cross_platform_status(google_spend=100, meta_spend=0, cap=5000)
        self.assertEqual(s["weighted_multiplier"], 2.0)
        self.assertEqual(s["operational_threshold"], 2500)
        self.assertEqual(s["reserve"], 2500)
        self.assertEqual(s["headroom_to_operational"], 2400)
        self.assertEqual(s["threshold_basis"], "spend_mix")

    def test_operational_threshold_meta_only(self):
        s = BX.cross_platform_status(google_spend=0, meta_spend=100, cap=5000)
        self.assertEqual(s["weighted_multiplier"], 1.75)
        self.assertAlmostEqual(s["operational_threshold"], 2857.14, places=2)

    def test_operational_threshold_planned_split_and_worst_case(self):
        # Planned 4700 Google + 300 Meta: weighted 1.985, worst-case
        # 4700*2 + 300*1.75 = 9925, cap se 4925 upar -> unsafe nominal plan.
        s = BX.cross_platform_status(0, 0, cap=5000,
                                     google_budget=4700, meta_budget=300)
        self.assertEqual(s["threshold_basis"], "planned_budgets")
        self.assertAlmostEqual(s["weighted_multiplier"], 1.985, places=3)
        self.assertAlmostEqual(s["operational_threshold"], 2518.89, places=2)
        self.assertEqual(s["worst_case_exposure"], 9925)
        self.assertEqual(s["worst_case_over_cap"], 4925)
        safe = s["safe_nominal_budget_by_platform"]
        self.assertAlmostEqual(safe["google"] + safe["meta"],
                               s["operational_threshold"], places=1)
        # Safe split ka worst-case cap ke andar rahega.
        self.assertLessEqual(safe["google"] * 2 + safe["meta"] * 1.75, 5000 + 1)

    def test_unsafe_planned_budget_warns_even_at_zero_spend(self):
        # Blueprint row 2 acceptance: Google 2600 -> worst 5200 > cap 5000.
        s = BX.cross_platform_status(0, 0, cap=5000, google_budget=2600)
        self.assertEqual(s["budget_plan_state"], "UNSAFE")
        self.assertTrue(s["warnings"])
        s = BX.cross_platform_status(0, 0, cap=5000, meta_budget=3000)
        self.assertEqual(s["budget_plan_state"], "UNSAFE")
        s = BX.cross_platform_status(0, 0, cap=5000, google_budget=1300)
        self.assertEqual(s["budget_plan_state"], "OK")
        self.assertEqual(s["warnings"], [])
        with self.assertRaises(ValueError):
            BX.cross_platform_status(True, 0)

    def test_no_data_conservative_threshold(self):
        s = BX.cross_platform_status(0, 0, cap=5000)
        self.assertEqual(s["threshold_basis"], "conservative_default")
        self.assertEqual(s["operational_threshold"], 2500)
        self.assertEqual(s["state"], "OK")
        self.assertIsNone(s["emergency_pause_proposal"])

    def test_operational_state_warns_before_cap(self):
        # Combined 2400 = cap ka 48% (OK) par operational 2500 ka 96% (ALERT).
        s = BX.cross_platform_status(google_spend=2400, meta_spend=0, cap=5000)
        self.assertEqual(s["state"], "OK")
        self.assertEqual(s["operational_state"], "ALERT")
        self.assertEqual(s["action_state"], "ALERT")
        self.assertIsNotNone(s["emergency_pause_proposal"])

    def test_emergency_pause_is_proposal_only_never_auto(self):
        s = BX.cross_platform_status(google_spend=4700, meta_spend=400, cap=5000)
        p = s["emergency_pause_proposal"]
        self.assertEqual(p["status"], "proposal_only")
        self.assertTrue(p["requires_approval"])
        self.assertFalse(p["auto_execute"])
        self.assertFalse(p["executed"])
        self.assertEqual(p["platforms_to_pause"], ["google", "meta"])

    def test_invalid_numbers_rejected(self):
        for kwargs in ({"google_spend": -1}, {"meta_spend": float("nan")},
                       {"cap": 0}, {"google_budget": -5}):
            with self.assertRaises(ValueError):
                BX.cross_platform_status(**kwargs)

    def test_normalize_platform_aliases(self):
        self.assertEqual(BX.normalize_platform("google_ads"), "google")
        self.assertEqual(BX.normalize_platform("Facebook"), "meta")
        self.assertEqual(BX.normalize_platform("instagram"), "meta")
        self.assertIsNone(BX.normalize_platform("tiktok"))
        self.assertEqual(BX.normalize_platform("tiktok", default="other"), "other")


class TestSpendSchemaMigration(unittest.TestCase):
    def test_old_db_without_platform_column_migrates_and_backfills(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "old.db")
            conn = sqlite3.connect(path)
            conn.execute("CREATE TABLE spend(id INTEGER PRIMARY KEY, "
                         "client_id TEXT DEFAULT 'default', date TEXT, "
                         "amount REAL, channel TEXT DEFAULT 'google', "
                         "created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            conn.executemany("INSERT INTO spend(date,amount,channel) VALUES(?,?,?)",
                             [(TODAY, 1000, "google"), (TODAY, 500, "facebook"),
                              (TODAY, 200, "offline-xyz")])
            conn.commit(); conn.close()
            db = DB(path)  # connect() par safe migration
            rows = db.rows("SELECT channel, platform FROM spend ORDER BY id")
            self.assertEqual([r["platform"] for r in rows],
                             ["google", "meta", "other"])
            self.assertEqual(BX.spend_by_platform(db),
                             {"google": 1000.0, "meta": 500.0, "other": 200.0})
            BX.ensure_spend_schema(db)  # idempotent, data nahi badlega
            self.assertEqual(len(db.rows("SELECT * FROM spend")), 3)

    def test_propose_emergency_pause_queues_approval_once(self):
        db = DB(":memory:")
        db.q("INSERT INTO spend(date,amount,channel,platform) VALUES(?,?,?,?)",
             (TODAY, 5100, "google", "google"))
        status = BX.status_from_db(db, cap=5000)
        approval_id, _ = BX.propose_emergency_pause(db, status)
        self.assertIsNotNone(approval_id)
        again, note = BX.propose_emergency_pause(db, status)
        self.assertEqual(again, approval_id)  # duplicate nahi
        rows = db.rows("SELECT * FROM approvals WHERE status='pending'")
        self.assertEqual(len(rows), 1)
        self.assertIn("auto-execute band", rows[0]["detail"])

    def test_no_proposal_when_ok(self):
        db = DB(":memory:")
        approval_id, _ = BX.propose_emergency_pause(
            db, BX.cross_platform_status(100, 0))
        self.assertIsNone(approval_id)
        self.assertEqual(db.rows("SELECT * FROM approvals"), [])


class TestCapabilityRegistry(unittest.TestCase):
    def test_registry_covers_every_connector_and_is_valid(self):
        self.assertEqual(I.validate_capability_registry(), [])
        self.assertEqual(set(I.capability_registry()), set(I.BY_ID))
        for cid, ops in I.capability_registry().items():
            self.assertGreaterEqual(len(ops), 3, cid)
            for op in ops:
                self.assertIn(op["support"], I.SUPPORT_LEVELS)

    def test_support_levels_are_the_six_required(self):
        self.assertEqual(set(I.SUPPORT_LEVELS),
                         {"api", "read-only", "write", "approval",
                          "manual", "unsupported"})

    def test_dangerous_ops_are_approval_or_unsupported_never_write(self):
        for cid in ("google_ads", "meta_ads"):
            ops = {o["operation"]: o for o in I.operations_for(cid)}
            self.assertEqual(ops["pause_campaign"]["support"], "approval")
            self.assertTrue(ops["pause_campaign"]["approval_required"])
            self.assertEqual(ops["budget_change"]["support"], "approval")
            self.assertEqual(ops["auto_pause_without_approval"]["support"],
                             "unsupported")
        gbp = {o["operation"]: o for o in I.operations_for("gbp")}
        self.assertEqual(gbp["qa_api"]["support"], "unsupported")
        self.assertEqual(gbp["profile_verification"]["support"], "manual")
        wa = {o["operation"]: o for o in I.operations_for("whatsapp_cloud")}
        self.assertEqual(wa["broadcast_without_opt_in"]["support"], "unsupported")
        ga4 = {o["operation"]: o for o in I.operations_for("ga4")}
        self.assertTrue(all(o["support"] != "write" for o in ga4.values()))

    def test_registry_output_carries_operations_and_summary(self):
        for c in I.registry(DB(":memory:"), env={}):
            self.assertTrue(c["operations"], c["id"])
            self.assertEqual(sum(c["support_summary"].values()),
                             len(c["operations"]))
            self.assertEqual(c["status"], "not_connected")  # plan != live

    def test_operations_for_unknown_connector(self):
        with self.assertRaises(ValueError):
            I.operations_for("nope")


class TestEventDictionary(unittest.TestCase):
    def test_all_seven_events_with_meaning_and_source(self):
        self.assertEqual(EV.EVENT_NAMES,
                         ("lead_created", "lead_qualified", "call_connected",
                          "booking_confirmed", "customer_arrived",
                          "revenue_recorded", "repeat_booking"))
        for e in EV.dictionary()["events"]:
            self.assertTrue(e["meaning"] and e["source_of_truth"], e["name"])
            self.assertIn(e["label"], EV.SOURCE_OF_TRUTH_LABELS)
            self.assertTrue(e["required_fields"], e["name"])

    def test_validate_ok_events(self):
        self.assertTrue(EV.validate_event("lead_created", {
            "name": "A", "phone": "9876543210", "source": "google"})["ok"])
        self.assertTrue(EV.validate_event("booking_confirmed", {
            "lead_id": 1, "amount": 1499})["ok"])
        self.assertTrue(EV.validate_event("revenue_recorded", {
            "lead_id": 1, "amount": 1499, "payment_method": "upi",
            "reconciled": True})["ok"])

    def test_validate_rejects_bad_events(self):
        self.assertFalse(EV.validate_event("page_view", {})["ok"])
        self.assertFalse(EV.validate_event("lead_created",
                                           {"name": "A"})["ok"])  # phone/source missing
        self.assertFalse(EV.validate_event("lead_created", {
            "name": "A", "phone": "123", "source": "google"})["ok"])
        self.assertFalse(EV.validate_event("revenue_recorded", {
            "lead_id": 1, "amount": 0})["ok"])
        self.assertFalse(EV.validate_event("lead_qualified", {
            "lead_id": 1, "score": 30})["ok"])  # 45 se neeche qualified nahi
        self.assertFalse(EV.validate_event("call_connected", "nope")["ok"])

    def test_validate_warnings_not_errors(self):
        r = EV.validate_event("revenue_recorded", {
            "lead_id": 1, "amount": 999, "reconciled": True, "extra": 1})
        self.assertTrue(r["ok"])
        self.assertTrue(any("payment_method" in w for w in r["warnings"]))


class TestReportLabelsTools(unittest.TestCase):
    ROWS = [{"score": "90", "booking": "yes", "amount": "2000",
             "response_minutes": "3"},
            {"score": "60", "booking": "no", "amount": "0",
             "response_minutes": "9"}]

    def test_summarize_labels_default_not_reconciled(self):
        s = report_generator.summarize(self.ROWS, ad_spend=1000, days=1)
        self.assertEqual(s["labels"]["bookings"], "Actual")
        self.assertEqual(s["labels"]["revenue_inr"], "Actual")
        self.assertEqual(s["labels"]["ad_spend_inr"], "Platform-reported")
        self.assertEqual(s["labels"]["cost_per_booking_inr"], "Attributed")
        self.assertEqual(s["labels"]["qualified_leads"], "Estimated")
        self.assertNotIn("Reconciled", s["labels"].values())
        self.assertFalse(s["reconciled"])

    def test_summarize_reconciled_only_when_asserted(self):
        s = report_generator.summarize(self.ROWS, 1000, reconciled=True)
        self.assertEqual(s["labels"]["revenue_inr"], "Reconciled")
        self.assertEqual(s["labels"]["ad_spend_inr"], "Reconciled")
        self.assertEqual(s["labels"]["bookings"], "Actual")

    def test_render_shows_labels_and_legend(self):
        text = report_generator.render(
            report_generator.summarize(self.ROWS, 1000))
        for label in ("[Actual]", "[Platform-reported]", "[Attributed]",
                      "[Estimated]", "Reconciled = "):
            self.assertIn(label, text)
        self.assertIn("milan baki", text)


class TestHttpWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Handler.db = DB(":memory:"); Handler.token = "test-token"
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        Handler.db = DB(":memory:")  # har test saaf DB, order par nirbhar nahi

    def call(self, method, path, data=None, token="test-token"):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", method=method,
            data=json.dumps(data).encode() if data is not None else None,
            headers={"Content-Type": "application/json",
                     "X-AdsOS-Token": token})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_spend_platform_field_and_cross_platform_endpoint(self):
        s, b = self.call("POST", "/spend", {"date": TODAY, "amount": 2000,
                                            "platform": "google"})
        self.assertEqual(s, 201); self.assertEqual(b["platform"], "google")
        s, b = self.call("POST", "/spend", {"date": TODAY, "amount": 1000,
                                            "platform": "meta"})
        self.assertEqual(s, 201)
        self.assertEqual(b["cross_platform"]["combined_spend"], 3000)
        s, b = self.call("GET", "/budget/cross-platform"
                                "?google_budget=4700&meta_budget=300")
        self.assertEqual(s, 200)
        self.assertEqual(b["spend_by_platform"]["google"], 2000)
        self.assertEqual(b["spend_by_platform"]["meta"], 1000)
        self.assertEqual(b["combined_spend"], 3000)
        self.assertEqual(b["headroom_to_cap"], 2000)
        self.assertEqual(b["worst_case_exposure"], 9925)
        self.assertIn("reserve", b)
        s, _ = self.call("GET", "/budget/cross-platform", token="wrong")
        self.assertEqual(s, 401)

    def test_spend_legacy_channel_and_bad_platform(self):
        s, b = self.call("POST", "/spend", {"date": TODAY, "amount": 100,
                                            "channel": "facebook"})
        self.assertEqual(s, 201); self.assertEqual(b["platform"], "meta")
        s, _ = self.call("POST", "/spend", {"date": TODAY, "amount": 100,
                                            "platform": "tiktok"})
        self.assertEqual(s, 400)
        s, _ = self.call("POST", "/spend", {"date": "31-12-2026",
                                            "amount": 100})
        self.assertEqual(s, 400)

    def test_propose_pause_endpoint_proposal_only(self):
        self.call("POST", "/spend", {"date": TODAY, "amount": 4700,
                                     "platform": "google"})
        self.call("POST", "/spend", {"date": TODAY, "amount": 400,
                                     "platform": "meta"})
        s, b = self.call("POST", "/budget/cross-platform/propose-pause", {})
        self.assertIn(s, (200, 201))
        self.assertIsNotNone(b["approval_id"])
        self.assertFalse(b["auto_execute"]); self.assertFalse(b["executed"])
        s, b = self.call("GET", "/approvals")
        pending = [a for a in b["approvals"] if a["status"] == "pending"]
        self.assertTrue(any("Emergency pause proposal" in a["title"]
                            for a in pending))

    def test_integrations_endpoint_exposes_capability_registry(self):
        s, b = self.call("GET", "/integrations")
        self.assertEqual(s, 200)
        self.assertEqual(set(b["support_levels"]),
                         {"api", "read-only", "write", "approval",
                          "manual", "unsupported"})
        self.assertEqual(set(b["capability_registry"]),
                         {c["id"] for c in b["connectors"]})
        google = [c for c in b["connectors"] if c["id"] == "google_ads"][0]
        self.assertTrue(google["operations"])
        self.assertIn("approval", google["support_summary"])

    def test_events_dictionary_and_validate_endpoints(self):
        s, b = self.call("GET", "/events/dictionary")
        self.assertEqual(s, 200)
        self.assertEqual([e["name"] for e in b["events"]],
                         list(EV.EVENT_NAMES))
        self.assertIn("Reconciled", b["source_of_truth_labels"])
        s, b = self.call("POST", "/events/validate", {
            "event": "booking_confirmed",
            "payload": {"lead_id": 1, "amount": 1499}})
        self.assertEqual(s, 200); self.assertTrue(b["ok"])
        s, b = self.call("POST", "/events/validate", {
            "event": "booking_confirmed", "lead_id": 1})
        self.assertFalse(b["ok"])

    def test_report_endpoint_labels(self):
        self.call("POST", "/leads", {"name": "A", "phone": "9876543210",
                                     "service_match": "yes",
                                     "price_accepted": "yes",
                                     "area_match": "yes",
                                     "time_ready": "yes"})
        s, b = self.call("GET", "/report")
        self.assertEqual(s, 200)
        self.assertEqual(b["labels"]["leads"], "Actual")
        self.assertEqual(b["labels"]["spend"], "Platform-reported")
        self.assertEqual(b["labels"]["cost_per_lead"], "Attributed")
        self.assertEqual(b["labels"]["qualified"], "Estimated")
        self.assertNotIn("Reconciled", b["labels"].values())
        self.assertFalse(b["reconciled"])
        self.assertIn("source", b["source_of_truth"]["revenue"])
        s, b = self.call("GET", "/report?reconciled=1")
        self.assertTrue(b["reconciled"])  # owner assert kar sakta hai
        self.assertEqual(b["labels"]["revenue"], "Reconciled")


if __name__ == "__main__":
    unittest.main()
