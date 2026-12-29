import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import approval_queue, budget_guard, competitor_watch, lead_scorer, negative_gate, report_generator

class LeadScorer(unittest.TestCase):
    def test_hot_lead(self):
        r = lead_scorer.score_lead({"phone": "9999999999", "service_match": "yes",
            "price_accepted": "yes", "area_match": "yes", "time_ready": "yes"})
        self.assertEqual(r["score"], 100); self.assertEqual(r["stage"], "hot")
    def test_spam_lead(self):
        r = lead_scorer.score_lead({"phone": "123", "service_match": "no",
            "price_accepted": "no", "area_match": "no", "time_ready": "no",
            "notes": "job chahiye"})
        self.assertEqual(r["score"], 0); self.assertTrue(r["flags"])

class Report(unittest.TestCase):
    def test_summary(self):
        rows = [{"score": "90", "booking": "yes", "amount": "2000", "response_minutes": "3"},
                {"score": "60", "booking": "no", "amount": "0", "response_minutes": "9"},
                {"score": "10", "booking": "no", "amount": "0", "response_minutes": ""}]
        s = report_generator.summarize(rows, ad_spend=1000, days=1)
        self.assertEqual(s["qualified_leads"], 2); self.assertEqual(s["bookings"], 1)
        self.assertEqual(s["cost_per_booking_inr"], 1000)
        self.assertTrue(s["saving_target_met_assumption_based"])  # 2000-1000>=300
    def test_no_booking_no_fake_number(self):
        s = report_generator.summarize([{"score": "90", "booking": "no", "amount": "0"}], 500)
        self.assertIsNone(s["cost_per_booking_inr"])

class Budget(unittest.TestCase):
    def test_cap_breach(self):
        self.assertIn("STOP", budget_guard.check_budget(5500, 5000)["alerts"][0])
    def test_kill_needs_sample(self):
        self.assertEqual(budget_guard.kill_check(900, 0, 300, clicks=5)["verdict"], "WAIT-SAMPLE")
        self.assertEqual(budget_guard.kill_check(900, 0, 300, clicks=40)["verdict"], "PAUSE-REVIEW")
        self.assertEqual(budget_guard.kill_check(900, 1, 300, clicks=40)["verdict"], "KEEP")

class Approval(unittest.TestCase):
    def test_flow_and_double_decide_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "q.json")
            it = approval_queue.propose(path, "Pause keyword X", "0 lead")
            self.assertEqual(it["status"], "pending")
            approval_queue.decide(path, 1, "approved", "owner")
            with self.assertRaises(ValueError):
                approval_queue.decide(path, 1, "rejected", "owner")

class Competitor(unittest.TestCase):
    def test_diff(self):
        old = {"a": {"name": "A", "rating": "4.5", "reviews": "10", "price_inr": "999", "offer": ""}}
        new = {"a": {"name": "A", "rating": "4.6", "reviews": "15", "price_inr": "899", "offer": "offer"}}
        changes = competitor_watch.diff(old, new)
        self.assertEqual(len(changes), 4)

class NegativeGate(unittest.TestCase):
    def test_buyer_word_fails(self):
        r = negative_gate.validate(["job", "massage price"], allowlist=[], converting=[])
        self.assertEqual(r[0]["status"], "PASS"); self.assertEqual(r[1]["status"], "FAIL")
    def test_converting_collision_fails(self):
        r = negative_gate.validate(["cheap"], converting=["cheap spa mansarovar"])
        self.assertEqual(r[0]["status"], "FAIL")

if __name__ == "__main__":
    unittest.main(verbosity=2)

class QaFixes(unittest.TestCase):
    def test_multiword_negative_gate(self):
        r = negative_gate.validate(["deep tissue"], allowlist=["deep tissue massage"],
                                   converting=["deep tissue massage jaipur"])
        self.assertEqual(r[0]["status"], "FAIL")
    def test_report_revenue_only_bookings(self):
        rows = [{"score": "90", "booking": "yes", "amount": "5000"},
                {"score": "90", "booking": "no", "amount": "7000"}]
        self.assertEqual(report_generator.summarize(rows, 1000)["revenue_inr"], 5000)
    def test_kill_high_cpl_even_with_lead(self):
        self.assertEqual(budget_guard.kill_check(90000, 1, 300, clicks=99)["verdict"], "PAUSE-REVIEW")
    def test_scorer_garbage_flagged(self):
        r = lead_scorer.score_lead({"phone": "9999999999", "service_match": "yse",
            "price_accepted": "yes", "area_match": "yes", "time_ready": "yes"})
        self.assertTrue(any("invalid" in f for f in r["flags"]))
