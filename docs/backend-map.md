# Backend Map — Deconstruction, Mapping, Benchmarks

## Sach pehle
- Backend ab **chalta hai**: `backend/` package, SQLite data layer, REST API, token auth, tests.
- Live Google/Meta/GBP/WhatsApp API abhi **nahi** juda — API access approval chahiye, developer token sunset 9 Sep 2026 (Phase 2/3).
- Chalao: `ADSOS_TOKEN=<secret> python3 -m backend.app` → http://127.0.0.1:8787
- Token secret hai, repo mein kabhi mat likho. Bina token server start hi nahi hota.

## Domain deconstruction (har chhoti + badi cheez)
1. **Data model:** leads, spend, approvals, competitors, audit_log (SQLite tables, `backend/db.py`). Har table mein `client_id` — multi-client baad mein bina tod-phod.
2. **API endpoints:** `/health`, `/leads` GET/POST, `/leads/<id>` PATCH, `/spend` POST, `/budget`, `/approvals` GET/POST, `/approvals/<id>/decide`, `/competitors` GET/POST, `/report`.
3. **Auth/roles:** `X-AdsOS-Token` header. Abhi ek owner role; staff/client roles Phase 2 (MISSING).
4. **Lead pipeline:** capture → validation → scoring 0–100 + reason → stage hot/warm/cold → status → booked/amount.
5. **Scoring:** 4-sawal weights 30/25/20/25, spam word −40, invalid phone −30 (tools/lead_scorer.py, backend wahi use karta hai).
6. **Budget guard:** cap ₹5,000/day default, WATCH 70%, ALERT 90%, STOP 100%.
7. **Approvals:** propose → pending → approved/rejected, audit log mein record. Dry-run gate.
8. **Competitor watch:** snapshot save, price/rating/reviews history. Scraping nahi.
9. **Reviews:** abhi pattern only (QR + neutral ask). GBP API automation Phase 3, verified profile + Basic Access ke baad.
10. **Reporting:** leads, qualified (score≥45), bookings, revenue, cost/lead, cost/booking, ₹300 saving target.
11. **Notifications/alerts:** budget state API se milta hai; WhatsApp/email push Phase 2 (MISSING).
12. **Integrations:** Google Ads API (token pending), Meta (Phase 2 test), GBP API (Phase 3), WhatsApp Cloud official only, CRM sheet→Espo/Frappe jab zaroorat.
13. **Jobs/scheduler:** abhi manual; daily report/budget check cron Phase 2 (MISSING).
14. **Backup:** SQLite file copy = backup. Restore test launch se pehle (gate).
15. **Security:** token auth, body size limit 64KB, rate limit 120/min/IP, validation har input par, secrets env mein, XSS escape frontend par.
16. **Logging:** audit_log table + stderr request log. Error par saaf JSON, andar ki detail bahar nahi.
17. **Error handling:** 400 validation, 401 auth, 404, 429 rate limit, 500 generic.
18. **Multi-client:** `client_id` column ready; client portal/roles baad mein.

## Mapping table
| Module | Data | API | File | Gate | Benchmark | Status |
|---|---|---|---|---|---|---|
| Lead capture+scoring | leads | POST /leads | backend/app.py + tools/lead_scorer.py | phone validation | hot≥75, warm≥45 | Built |
| CRM pipeline | leads.status/booked/amount | PATCH /leads/id | backend/app.py | owner approval write par | 0 lead bina status | Built (basic) |
| Budget guard | spend | POST /spend, GET /budget | backend/app.py | cap STOP | WATCH70/ALERT90/STOP100 | Built |
| Approvals | approvals+audit_log | /approvals, /decide | backend/app.py | pending bina decide nahi | har change approved | Built |
| Competitor watch | competitors | /competitors | backend/app.py + tools/competitor_watch.py | manual snapshot, no scraping | price/rating change pakdo | Built |
| Reporting | leads+spend | GET /report | backend/app.py | revenue sirf booking se | cost/booking, ₹300 saving | Built |
| Negative gates | list | — | tools/negative_gate.py | 4 gates | buyer word block nahi | Built (tool) |
| Kill check | keyword data | — | tools/budget_guard.py | min sample | 2–3× CPL + 30 click | Built (tool) |
| Reviews | — | — | skills/review-automation | neutral ask, no gating | 5-min ask, 24h reply | Pattern only |
| Notifications | — | — | — | opt-in only | budget alert turant | MISSING Phase 2 |
| Google Ads API | campaigns | — | — | token+approval | live spend auto | MISSING token |
| Meta API | campaigns | — | — | policy check | ₹300–500/day test | MISSING Phase 2 |
| GBP API | profile/reviews | — | — | verified 60+ din | review reply draft | MISSING Phase 3 |
| WhatsApp Cloud | chats | — | — | official + opt-in | 5-min response | MISSING Phase 2 |
| Scheduler/jobs | — | — | — | — | daily report auto | MISSING Phase 2 |
| Auth roles | — | token | backend/app.py | token bina 401 | staff sirf apni lead | Partial |

## Benchmarks (label ke saath)
- **Verified:** Jaipur census 204, rating median 4.3, reviews median 98; purana account ₹61,000 / 61 calls / ₹1,000 per call, best ₹226/call, CTR 9.01%, CPC ₹14.97.
- **Assumption:** ₹300/customer saving, cap ₹5,000/day, start ~₹1,300/day, CPC band ₹10–60 (Jaipur NOT VERIFIED).
- **Internal rules:** WATCH 70 / ALERT 90 / STOP 100; kill 2–3× CPL + minimum sample; scale +10–20%.
- **MISSING:** call→booking rate, asal CPL/ROAS, response-time median — 30 din live data se banege.
- **Backend quality:** 22/22 tests pass (14 tools + 8 backend), auth/validation/rate-limit test included.

## Honest limits
- Server abhi local/LAN ke liye hai; public internet par daalne se pehle HTTPS + reverse proxy + backup plan lagega.
- Ek token = ek owner. Staff login abhi nahi.
- Live ad data haath se entry hoga jab tak API token nahi milta.
