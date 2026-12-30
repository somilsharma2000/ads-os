# System Completion Checklist — Phase-1 Gaps

Date: 30 Dec 2026 · Rule: paisa sabse last, owner haan bina live kuch nahi.
Status: **Built** = code chalta hai + test hai · **Pattern** = likha hai, haath se ·
**Token/Approval** = bahar ki permission chahiye · **User** = user/client ka kaam.

## Is round mein jo missing tha, jo ban gaya
| Gap | Ab status | Kahan | Test |
|---|---|---|---|
| Notifications/alerts (budget ALERT push nahi tha) | Built (queue) | `backend/ops.py` budget_alert, dedup ek din ek state; `GET /notifications`, ack | test_ops |
| Scheduler/jobs | Built | `backend/scheduler.py` budget_check, daily_report, followup_due, weekly_backup; `POST /jobs/run-due` owner only | test_ops |
| Backup/restore test | Built | `ops.backup` + manifest sha256 + `verify_backup` counts | test_ops |
| Staff/client roles | Built | `users` table, token hash, owner/staff/client; client sirf report, staff lead/report | test_ops API 403 |
| Review request flow | Built (draft) | neutral ask, booked-only gate, `POST/GET /reviews` | test_ops |
| Follow-up sequences | Built (draft) | reminder, next-day, 35-din reactivation; opt-in bina reactivation due nahi | test_ops |
| Offline conversion export | Built | Google CSV format, gclid+consent bina skip count ke saath | test_ops |
| Competitor snapshot seed | Built | `tools/seed_competitors.py` census CSV se; asal file par 187 seed, 17 skip (duplicate/blank) | test_ops + asal run |
| Dashboard integrations UI | Built | admin "Aur" tab Connections card, backend se asal status check | JS check |
| Connection status page | Built | wahi card + `GET /integrations` | integrations tests |
| Lead dedup + data quality | Built | duplicate_of flag, `GET /data-quality`, response-time median (benchmark MISSING label) | test_ops |
| Front-end clutter/walls of text | Built | KPI row + 4 tab (Home/Leads/Approval/Aur), card lead list, table hata | JS check, labels 23 |

## Phase-1 baaki sach (built nahi hai)
| Cheez | Status | Kiske paas atka hai |
|---|---|---|
| Google Ads live data/write | Token/Approval | Google Cloud API access (developer token sunset 9 Sep 2026), owner consent |
| Meta live data/write | Token/Approval | App Review + ad account |
| GBP review automation | Token/Approval | Profile verified 60+ din + Basic Access; verification user karega |
| WhatsApp message bhejna | Token/Approval | Official Cloud API, opt-in, approved template. Tab tak draft queue hi sach hai |
| Caller number / missed-call sach | User faisla | Virtual number ~₹2,000–5,000/mo (secondary quote) |
| "Normal ₹999" matlab, margin, GST/licence kagaz | User/client | Likha hua confirm chahiye |
| Jaipur CPC/volume, call→booking, asal CPL | MISSING | Keyword Planner + 30 din live data; invent nahi hoga |
| Dashboard ↔ backend ek data | Partial | Dashboard localStorage, backend SQLite; Connections check juda hai, lead sync abhi nahi |
| HTTPS hosting, uptime alert | Phase 2 | Server local hai; public se pehle HTTPS |
| Safe Browsing warning hatna | User | Google ko "report an error"; landing page saaf hai, redirect nahi hai |

## Front-end research — dusre kaise banate hain
Check kiye gaye pattern sources (inspiration, code original):
- Dashboard shell patterns (sidebar/topbar, KPI stat cards 3–6, table-first vs card feed):
  github.com/ankush109/lucid-design patterns-app, umacloud/umadev dashboard template,
  Eneryleen/ai-web-design-codex CRM dashboards, ArnavPuri/designskills dashboard-design.
- Ads dashboard decision order (goal → constraint → action queue; business truth vs platform truth):
  sagum.com dashboards-that-drive-better-ads; ANODA marketing analytics redesign
  (performance → forecast/budget → audience → creative reading order).

### Adopt kiya
- KPI row sabse upar, sirf 4 number, har number ke saath context (cap %, kul lead, revenue, target).
- Decision order: paisa (budget) → lead → booking/report → approval → baaki tools.
- Mobile bottom nav 4 tab, ek time ek kaam; desktop par bhi wahi, sidebar ka bojh nahi.
- Table ki jagah card list (mobile par table horizontal scroll karta tha), score badge rang ke saath.
- Empty/loading/error teeno state; toast confirmation; 48px tap target; focus visible;
  16px font (iOS zoom nahi); reduced-motion respect; animation 150–450ms, matlab ke saath.
- Skills: ui_ux_pro_max_design (accessibility/touch pehle), frontend_design (ek visual
  language gold-on-black, plain Hinglish copy), unslop_gate (koi fake number nahi,
  familiar control jagah se nahi hataya — data key `adsos-v1` wahi hai).

### Reject kiya (karan ke saath)
- Sidebar shell desktop-style: user phone-first hai, 4 tab bottom nav zyada aasan.
- Chart-first dashboard: asal data hi nahi hai abhi, khaali chart dikhana jhoothi shaan hai.
- Command palette, bulk actions, dense table: non-technical user ke liye clutter hai.
- Delta/trend arrows: pichla data nahi hai, invent karna mana hai.
- Purple gradient/identical card wall: unslop gate ke khilaf, brand gold-on-black hai.

## Test proof
- `python3 -m unittest discover -s tests` → 52 tests PASS (41 purane + 11 naye ops).
- Admin JS `node --check` pass. Real-phone screenshot 390px NOT VERIFIED — user phone par dekhega.
- Builder ≠ approver: ye file-check hai, independent QA/launch certificate nahi.

## Round 2 (30 Dec 2026) — sync, worker, staff filter, HTTPS, wizard, CSV
| Gap | Ab status | Kahan | Test |
|---|---|---|---|
| Dashboard ↔ backend lead sync | Built | admin sync client (uid upsert, offline fallback, pending pill) + `POST /sync/leads` | test_sync_worker_csv |
| Queue worker (webhook/notification retry) | Built | `backend/worker.py` inbound lead-create, outbound signed POST, notification retry/dead; `POST /queue/run`, `GET /queue/status` | test_sync_worker_csv |
| Staff assigned-lead-only | Built | staff GET/PATCH/sync sirf apni assigned; dusre ko assign 403 | test_sync_worker_csv |
| HTTPS hosting guide/config | Built (guide) | `docs/https-hosting.md` + `deploy/` Caddy/Nginx/systemd/env example | file check |
| Connection setup wizard UI | Built | admin "Aur" tab step-by-step Google/Meta/GBP/WhatsApp, fake connected nahi | JS check |
| Data import/export CSV | Built | dashboard CSV import/export + backend `POST /imports/leads`, `GET /exports/*.csv`, dedupe+error rows | test_sync_worker_csv |

Ab bhi sach: live API token/approval baki; asal HTTPS server/domain owner dega;
dashboard sync ke liye backend HTTPS par hona chahiye (mixed-content rule).
Tests: 69 PASS (QA regression ke saath).
