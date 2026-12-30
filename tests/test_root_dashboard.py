"""Root dashboard: English, minimal, premium, no fake buttons.

The root page IS the dashboard (no marketing landing in front).
Every button must call a real, defined function.
"""
import pathlib
import re
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
ADMIN = (ROOT / "admin" / "index.html").read_text(encoding="utf-8")


class RootIsDashboard(unittest.TestCase):
    def test_kpis_on_first_screen(self):
        for kid in ("k-spend", "k-leads", "k-book", "k-cpb"):
            self.assertIn(f'id="{kid}"', HTML)
        self.assertEqual(HTML.count('class="kpi"'), 4)

    def test_no_landing_blocking(self):
        for gone in ("Dashboard kholo", 'class="features"', "Budget guard</b>"):
            self.assertNotIn(gone, HTML)

    def test_today_action_list(self):
        self.assertIn('id="actions"', HTML)
        self.assertIn("function renderActions", HTML)

    def test_search_leads(self):
        self.assertIn('id="leadsearch"', HTML)

    def test_lead_one_tap_actions(self):
        self.assertIn("tel:+91", HTML)
        self.assertIn("https://wa.me/91", HTML)
        self.assertIn("toggleBooked", HTML)

    def test_budget_bar_colors(self):
        for cls in ("okbar", "alert", "stop"):
            self.assertIn(cls, HTML)

    def test_english_only_visible_copy(self):
        for word in ("karo", "kharch", "garam", "thandi", "baki hai",
                     "ho gaya", "ho gayi", "purani date", "Faisla",
                     "jaankari", "Aaj ka", "lead add"):
            self.assertNotIn(word, HTML, word)

    def test_no_fake_sample_entry(self):
        self.assertNotIn("loadSample", HTML)

    def test_no_external_requests_fast_load(self):
        # No external scripts/styles/images/fonts: single file, instant load.
        self.assertNotRegex(HTML, r'<script[^>]+src=')
        self.assertNotRegex(HTML, r'<link[^>]+rel="stylesheet"')
        self.assertNotRegex(HTML, r'<img[^>]+src="http')
        self.assertLess(len(HTML.encode()), 150_000)

    def test_data_key_unchanged(self):
        self.assertIn('const KEY="adsos-v1"', HTML)


class EveryButtonWorks(unittest.TestCase):
    def test_all_onclick_handlers_defined(self):
        handlers = set(re.findall(r'onclick="([A-Za-z]+)\(', HTML))
        handlers.discard("document")
        self.assertTrue(handlers)
        for h in sorted(handlers):
            self.assertRegex(HTML, rf"(?:async )?function {h}\(",
                             f"button handler {h} not defined")

    def test_action_list_buttons_defined(self):
        for fn in ("goTab", "focusLeadForm", "resetToday"):
            self.assertRegex(HTML, rf"function {fn}\(")

    def test_no_dead_links(self):
        for href in re.findall(r'href="([^"]+)"', HTML):
            self.assertNotIn(href, ("#", "javascript:void(0)"))


class AdminRedirect(unittest.TestCase):
    def test_admin_redirects_to_root(self):
        self.assertIn('location.replace("../")', ADMIN)
        self.assertIn('<a href="../">', ADMIN)


if __name__ == "__main__":
    unittest.main()


class ButtonHarness(unittest.TestCase):
    """Actually run the dashboard JS: add lead, search, booked, budget,
    approvals, tools — every button must do real work."""

    @unittest.skipUnless(shutil.which("node"), "node not available")
    def test_dashboard_buttons_run(self):
        r = subprocess.run(
            ["node", str(ROOT / "tests" / "dashboard_harness.js")],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 FAIL", r.stdout)


class LaptopFirstPremium(unittest.TestCase):
    def test_sidebar_six_sections(self):
        for v in ("home", "leads", "approvals", "reports", "more", "integrations"):
            self.assertIn(f'data-view="{v}"', HTML)
            self.assertIn(f'id="view-{v}"', HTML)
        self.assertIn('class="side"', HTML)
        self.assertIn("grid-template-columns:232px minmax(0,1fr)", HTML)

    def test_topbar_search_and_hero(self):
        for kid in ("topsearch", "hero-num", "insight", "recent", "report-detail"):
            self.assertIn(f'id="{kid}"', HTML)

    def test_phone_separate_design(self):
        self.assertIn("@media(max-width:900px)", HTML)
        self.assertIn("position:fixed;left:10px;right:10px;bottom:10px", HTML)

    def test_no_fake_chart_or_trend(self):
        for gone in ("canvas", "chart.js", "▲", "▼", "+12%", "vs last"):
            self.assertNotIn(gone, HTML)


class SampleDataGuard(unittest.TestCase):
    def test_sample_never_relabelled_real(self):
        self.assertNotIn("S.sample=false", HTML)
        self.assertIn("Clear sample data first", HTML)

class ReferenceClayAudit(unittest.TestCase):
    def test_texture_shining_scale(self):
        for needle in ["feTurbulence", "--clay:inset 0 1px 0", "grid-template-columns:232px minmax(0,1fr)",
                       "font:13.5px", ".topbar h1{font-size:22px", ".kpi b{display:block;font-size:25px",
                       'class="tile"', "border-radius:26px"]:
            self.assertIn(needle, HTML, needle)
        self.assertEqual(HTML.count('class="tile"'), 4)


class ScreenshotDefectFixes(unittest.TestCase):
    """Owner laptop screenshot defects must not come back."""
    def test_full_width_no_dead_gutters(self):
        self.assertNotIn("max-width:1440px", HTML)
        self.assertIn(".shell{display:grid;grid-template-columns:232px minmax(0,1fr);gap:18px;min-height:100vh;padding:18px;width:100%}", HTML)
    def test_no_orphan_search_label(self):
        self.assertNotIn('<label class="skip" for="topsearch">', HTML)
        self.assertIn('aria-label="Search leads"', HTML)
    def test_no_dashed_placeholders(self):
        self.assertNotIn("dashed", HTML)
    def test_sidebar_filled_with_live_snapshot(self):
        for kid in ("side-spend", "side-leads", "side-book"):
            self.assertIn(f'id="{kid}"', HTML)
            self.assertIn(f'$("{kid}").textContent', HTML)
    def test_status_copy_once(self):
        self.assertEqual(HTML.count("Live Ads not connected"), 1)
        self.assertNotIn("k-source", HTML)
    def test_visible_grain_and_richer_kpi(self):
        self.assertIn("--grain:url", HTML)
        self.assertIn(".11 0", HTML)
        self.assertIn("#5f9fa5", HTML)
        self.assertIn("min-height:138px", HTML)
        self.assertIn(".kpi .tile{width:44px;height:44px", HTML)
    def test_budget_groove_and_ticks(self):
        self.assertIn(".bar{height:16px", HTML)
        self.assertIn("bar-ticks", HTML)
