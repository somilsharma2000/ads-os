# Ads OS — Master Blueprint (GPT 12-Domain Proposal vs Asal Sach)

Date: 30 Dec 2026 · Simple Hinglish + technical terms · File-check hai,
independent QA / launch certificate NAHI (builder ≠ approver).

Padha gaya (evidence): `README.md`, `CLIENT_GROWTH_FRAMEWORK.md` (530 line),
`docs/os-domains-features-roadmap.md`, `docs/backend-map.md`,
`docs/integrations.md`, `docs/system-completion-checklist.md`,
`docs/domain-map.md`, `docs/roadmap.md`, `docs/google-ads-manager-audit.md`,
`docs/meta-ads-manager-audit.md`, `admin/index.html` (4 tab: Home / Lead /
Approval / Aur tools), `admin/SPEC.md`, `backend/*.py` (app, db, ops, integrations,
scheduler, worker, csv_io), `tools/*.py`, `config/client.example.yaml`,
16 `skills/*/SKILL.md`, `niche-packs/spa-jaipur/`.
Verify kiya: `python3 -m unittest discover -s tests` → **99 tests PASS** (QA re-check ke baad 100, neeche dekho),
30 Dec 2026 ko khud chalaya. [Verified]

**Status matlab:** **Built** = code chalta hai + test hai · **Partial** =
aadha bana hai · **Pattern** = sirf likha hai, haath se hota hai ·
**Missing** = hai hi nahi.

**Hard rules (kabhi nahi tootege):** paisa sabse last; cap ₹5,000/day
billing cap hai, target nahi, start ~₹1,300/day; owner ki explicit haan
bina koi live campaign/spend/write nahi; billing/invoice OS mein NAHI hai
(user ne 30 Dec 2026 ko hataya — Finance domain ke naam par wapas mat lao);
fake review/discount/scarcity, coded copy, unofficial WhatsApp, scraping,
hosted connector bina security audit — kabhi nahi. Ek client = ek data
register, data kabhi mix nahi.

---

## 0. Ek line ka verdict

- GPT ka 12-domain naksha **soch ke liye sahi hai, banane ke liye bhaari hai.**
- Ek client (Pari, spa-only, Google-first) ke liye 12 alag module / 8 heavy
  phase banane se paisa aur samay dono barbaad hoga; asal kaam hai:
  **paisa-guard + lead→booking sach + approval gate + ek-page report.**
- OS ka dimaag (framework, gates, research) mazboot hai, haath (live API,
  caller number, message bhejna, push alert) kamzor hain. Aaj OS =
  blueprint + offline tools + local backend + dashboard. **Live system
  NAHI hai** — ek bhi live campaign/lead asal data se is OS se nahi chala.

---

## 1. Honest verdict table — GPT proposal par

| GPT claim / idea | Verdict | Sach + evidence |
|---|---|---|
| 12 domain mein baanto (Command, Advertising, Creative, Tracking, Lead, CRM, Lifecycle, Market, Finance, Analytics, Automation, Integrations) | **Right (naksha), overbuilt (build)** | Domain soch sahi hai — hamare paas pehle se 50-domain map hai (`os-domains-features-roadmap.md`). Lekin 12 alag screen/module ek client ke liye khichdi hai. Dashboard ke 4 tab (Home/Lead/Approval/Aur tools) hi sahi size hain. Domain = checklist rakho, software structure mat banao. |
| Owner control plane (ek jagah se sab control) | **Right, Partial built** | Home tab KPI (kharch/lead/booking/cost-per-booking) + Approval tab + backend roles (owner/staff/client, `backend/ops.py` ROLE_PERMS) hai. Lekin control asal mein manual hai: spend haath se entry, campaign Ads UI mein, push alert nahi (notification sirf queue hai). "Control plane" naam bada hai, kaam abhi "owner dashboard + approval queue" hai. |
| Governance (approval, audit, policy gate) | **Right, sabse mazboot hissa** | Already built: approvals table + owner-only decide (`POST /approvals/<id>/decide`), audit_log, safe-change skill, launch gates, negative 4-gate tool, builder ≠ approver rule. Kami: approval par execute step manual hai (API nahi), gate pass/fail ka record system mein save nahi hota. |
| Evolution centre (system khud sudhre / seekhe) | **Overbuilt — naam hatao, loop rakho** | Alag "centre" banane ki zaroorat nahi. Asal cheez weekly improvement loop hai: kill/scale rule (2–3× CPL + min sample, scale +10–20%), `skills/improvement`, `skills/weekly-routine`, report math. Score weights abhi assumption hain; 30 din asal booking data se calibrate honge — yahi evolution hai, koi self-learning engine nahi. |
| 8 phases | **Wrong size — 5 mein ghatao** | 8 heavy phase ek client par bojh hai. Adapted order Section 4 mein: Phase 0 (sach/gate) → 1 (manual live loop) → 2 (halki automation) → 3 (API read → gated write) → 4 (multi-client). Product bechna alag faisla hai, phase nahi. |
| Cross-platform budget guard (Google 2× daily, Meta +75%) | **Right aur zaroori — ab Built (code, live pause nahi)** | Sach verified hai: Google ek din daily budget ka 2× tak, mahina 30.4× tak (`google-ads-manager-audit.md` §16); Meta ek din +75% tak, hafta 7× cap (`meta-ads-manager-audit.md` §5). Ab `backend/budget_guard_x.py` hai: combined spend vs ek cap, per-platform spend (`spend.platform`, purani DB migration ke saath), worst-case (Google 2× / Meta 1.75×) + unsafe planned budget par explicit `warnings`, operational threshold + reserve, emergency pause sirf proposal (`POST /budget/cross-platform/propose-pause` → approvals queue, auto-execute kabhi nahi). Kami: dashboard par ye guard abhi dikhta nahi (sirf API/scheduler), live API se spend/pause abhi nahi hota, aur operational ALERT par pause proposal cap ke ~45% par bhi ban sakta hai (owner faisla chahiye ki ye jaldi hai ya sahi). |
| Capability registry (har connector kya kar sakta hai) | **Already built** | `backend/integrations.py` CONNECTORS registry: 9 connector (Google Ads, Meta, GBP, GA4, WhatsApp Cloud, CRM, Sheets, Webhooks In/Out), har ek ke env naam, approvals, read/write capabilities, rate limit, status (not_connected/pending/connected/error), aur ab operation-wise support level (api/read-only/write/approval/manual/unsupported) — ye plan hai, `capability_note` har connector ke saath jata hai taaki koi ise live na samjhe. Status khud `connected` kabhi nahi banta — sahi design. Kami sirf itni: **ek bhi live API juda nahi hai.** |
| Event dictionary (har event ka naam + matlab fix) | **Built (code) — asset checklist abhi baki** | `backend/events.py`: 7 event (lead_created → repeat_booking), har ek ka meaning, source-of-truth, label (Actual/Estimated/Platform-reported/Attributed/Reconciled), required/optional fields; `GET /events/dictionary` + `POST /events/validate`. Report (`GET /report`, scheduler daily report, `tools/report_generator.py`) har metric par label lagata hai; Reconciled sirf owner ke assert/`--reconciled` par. Kami: consent/dedup key har event par alag se likha nahi hai, call 30s+ primary rule validate mein enforce nahi hota, aur asset checklist (row 16) abhi banana hai. Bada event-bus system ab bhi overbuilt hai. |
| Source-of-truth (ek hi sach, do jagah nahi) | **Right — abhi toota hua hai** | Dashboard data browser localStorage mein hai, backend SQLite mein. Lead sync ban gaya (`POST /sync/leads`, uid upsert), lekin spend/approval/competitor sync nahi hote — dono jagah alag sach ban sakta hai. `config/client.example.yaml` bhi code padhta nahi (sirf example hai), ₹300 aur cap code mein hard-coded hain. Phase-1 rule: **backend SQLite = sach, dashboard = uski khidki**; sync na ho to screen par "data is phone/browser mein hai" pill pehle se hai — wahi imaandari rakho. |
| Tenant isolation (client ka data alag, mix kabhi nahi) | **Pattern hai, isolation built NAHI hai** | `client_id` column `leads/spend/approvals/competitors/notifications` mein hai (`backend/db.py`, `backend/ops.py`) lekin koi query `client_id` se filter nahi karti, `users` table mein client_id hai hi nahi, review/followup/jobs/integrations mein bhi nahi. Matlab: ek client ke liye theek hai, dusra client aate hi data mix hoga. Dusra client lene se pehle ye Phase-4 ka hard gate hai — tab tak "multi-client ready" bolna jhooth hoga. |
| ₹300 baseline (saving/customer target) | **Right as target, Assumption as sach** | ₹300/customer saving, ₹1,883 basket, 40% margin, allowable CPA ~₹753 — sab **Assumption** hai, asal margin NOT VERIFIED (`docs/benchmarks.md`). Report mein `saving_target_per_customer: 300` aata hai aur dashboard par booking hone par "Target: har booking par ₹300 bachat" likha hai (booking na ho to "—" + wajah) — sahi hai jab tak "target" shabd rahe. Asal margin client se likha hua aaye bina isse profit ka daava kabhi nahi. |
| Client asset ownership (account/asset client ke naam) | **Right — likha hai, system nahi hai** | Google audit: account client ke naam/ownership mein, agency ko manager link. Meta audit: client ka asset agency portfolio mein "own" kabhi mat karo, 2 admin rakho. Lekin OS mein asset register (kaunsa account, kiska naam, kiski access, 2-admin check) koi table/screen nahi hai. Phase-1 mein ek-page asset checklist kaafi hai; bada asset-management module overbuilt hai. |
| Creative domain alag bada module | **Overbuilt abhi** | Funnel map (cold/warm/hot) + copy angles niche pack mein hain. Asset library, consent register, fatigue threshold — Missing hai, lekin ek spa client ke liye pehle headline/copy bank + photo consent note hi kaafi hai. Creative "studio" mat banao. |
| Finance domain | **Aadha right, aadha mana hai** | Spend/cap/cost-per-booking hisaab zaroori hai (built hai). Lekin billing/invoice/payment-gateway user ne hata diya hai — Finance ke naam par wapas laana galat hoga. OS sirf cap aur spend record rakhega; paisa client khud platform ko dega. |
| Lifecycle / CRM bada system | **Overbuilt abhi** | Follow-up + review draft flow built hai (opt-in gate ke saath, `backend/ops.py`), lekin bhejna official WhatsApp API ke bina nahi hoga. Repeat/LTV/membership user ka kaam hai. Espo/Frappe CRM tabhi jab sheet/register chhota pade — pehle nahi. |

**Saar:** GPT ne sahi sawal uthaye (budget overshoot, source-of-truth,
tenant isolation, asset ownership) — ye chaar asal gap hain. Galti sirf
size ki hai: 12 module + 8 phase + evolution centre ek client ke liye
agency-product ka naksha hai, jabki abhi kaam ek client ka paisa bachana
aur booking laana hai.

---

## 2. 12-domain map vs current status (file evidence ke saath)

| # | Domain | Status | Evidence (file) | Asal gap |
|---|---|---|---|---|
| 1 | Command | **Partial** | `admin/index.html` Home KPI + Approval tab, pending badge; `backend/ops.py` roles; notifications queue | Push alert nahi, spend manual entry, ek-jagah GBP+Ads+GA4 view nahi |
| 2 | Advertising | **Pattern** | `skills/campaign-build`, `skills/launch-gates`, `niche-packs/spa-jaipur`, dono Ads Manager audit doc | Campaign object/API build nahi; build haath se Ads UI mein, paused-first; Jaipur CPC/volume NOT VERIFIED |
| 3 | Creative | **Pattern** | Niche pack copy angles + framework funnel map | Asset library, consent register, fatigue ka numeric threshold Missing |
| 4 | Tracking | **Partial** | Primary conversion rule (call 30s+), `leads.source/gclid/consent`, offline conversion CSV export (`ops.offline_conversion_csv`, consent gate) | GA4/Pixel/CAPI live nahi, test-call verification record system mein nahi, caller number India mein nahi dikhta |
| 5 | Lead | **Built (basic)** | `POST /leads`, webhook lead (`backend/worker.py`), CSV import, dashboard sync, `tools/lead_scorer.py` 0–100 + reason, duplicate flag | Form→CRM auto-entry live nahi, WhatsApp inbox nahi; score weights calibrate nahi hue |
| 6 | CRM | **Partial** | `leads.status/booked/amount/assigned_to`, staff sirf apni lead (403 test pass), `GET /data-quality` | Appointment/task system nahi, dedup merge nahi (sirf flag), pipeline stage basic hai |
| 7 | Lifecycle | **Partial** | `ops.schedule_followups` (reminder/next-day/35-din, opt-in gate), review draft (booked-only, neutral ask) | Bhejna nahi hota (WhatsApp/GBP API pending); repeat/LTV user ka kaam, system nahi |
| 8 | Market | **Built (data) + Partial (tool)** | Jaipur census 204, median rating 4.3 / reviews 98; `competitors` table, snapshot diff tool, seed 187 | Refresh manual hai (scraping mana hai), auto alert nahi, dusri city/category ka census tool nahi |
| 9 | Finance | **Partial** | `spend` table (+ `platform` column), cap guard 70/90/100, cross-platform worst-case guard (`backend/budget_guard_x.py`), `GET /report` cost/lead + cost/booking source-of-truth labels ke saath, ₹300 target label | Guard dashboard par nahi dikhta, live spend/pause API nahi; asal margin NOT VERIFIED; billing jaan-boojh kar nahi hai |
| 10 | Analytics | **Partial** | Report math, data-quality + response-time median (`ops.data_quality`), kill-check tool | Segment (area/device/hour) analysis manual, keyword-level booking attribution nahi, call→booking benchmark MISSING |
| 11 | Automation | **Partial** | `backend/scheduler.py` 4 job (budget/report/followup/backup), `backend/worker.py` queue + retry/dead, backup+sha256 verify | Job cron se chalana owner setup hai; message bhejna aur API write abhi nahi; uptime alert nahi |
| 12 | Integrations | **Partial** | Registry 9 connector, HMAC webhook receiver, dedup, retry queue, connection wizard UI | **Live API ek bhi juda nahi** — Google token, Meta app review, GBP Basic Access, WhatsApp official — sab approval pending |

Cross-cutting sach: governance **Built** (approval + audit), capability
registry **Built** (operations + support levels ke saath, plan hai live nahi), event dictionary **Built (code)**, source-of-truth labels **Built (report par)** lekin dashboard↔backend ek-sach ab bhi **Partial (toota hua)**, tenant isolation **Pattern (column hai, filter
nahi)**, asset ownership **Pattern (doc hai, register nahi)**, evolution
**Pattern (weekly loop hai, centre nahi — aur yahi sahi hai)**.

---

## 3. Phase-1 scope mapping — kya banega, kahan, kaise test hoga

Phase-1 matlab: **ek client, Google-first, manual live loop, ₹0 extra tool
cost.** Jo pehle se built hai wo "Built" likha hai; jo Phase-1 mein banana
hai wo "Banana hai". Isse bada kuch Phase-1 mein nahi ghusega.

| # | Screen / Submenu | Button / Setting | API | Backend function | DB table | Automation | Permission | Acceptance test | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Home → KPI row | — (sirf dikhayega) | `GET /report`, `GET /budget` | `app.handle_req` report/budget | `leads`, `spend` | Daily report job snapshot | owner/staff/client (report) | Kharch+lead+booking daalo → KPI wahi number dikhaye; khaali data par fake number nahi, "—" + wajah | Built |
| 2 | Home → Budget Guard | "Kharch save karo"; setting: platform (Google/Meta), daily budget, hard cap | `POST /spend` (platform field), `GET /budget`, `GET /budget/cross-platform`, `POST /budget/cross-platform/propose-pause` | `backend/budget_guard_x.py` (worst-case Google×2 / Meta×1.75, operational threshold, reserve, unsafe plan warning, pause proposal), `ops.budget_alert` | `spend` (`channel` + `platform`, purani DB auto-migration) | WATCH 70 / ALERT 90 / STOP 100 notification queue; scheduler budget_check cross-platform status bhi deta hai | owner only (spend entry, propose-pause); budget dekhna owner/staff | Google budget ₹2,600 + hard cap ₹5,000 → warning (2× = ₹5,200 > cap); Meta ₹3,000 → warning (1.75× = ₹5,250); start ₹1,300 Google → OK (worst ₹2,600) — teeno test pass | Built (API/backend) — dashboard screen par guard dikhana **banana hai** |
| 3 | Home → Report | — | `GET /report` | report math in `app.py`, `tools/report_generator.py` | `leads`, `spend` | `daily_report` job | report permission | 10 qualified, 4 booking, ₹1,300 spend → cost/lead ₹130, cost/booking ₹325, ₹300 target label ke saath | Built |
| 4 | Leads → Lead add | "Lead add karo, score dekho" (4 sawal: service/price/area/time) | `POST /leads` | `tools.lead_scorer.score_lead` | `leads` | Score + stage apne aap | staff (sirf apni), owner | 4× haan → HOT ≥75 reason ke saath; galat phone → 400 error, lead save nahi | Built |
| 5 | Leads → Lead list | Booking haan/na, paisa mila, delete (confirm ke saath) | `PATCH /leads/<id>`, `POST /sync/leads` | sync uid upsert in `app.py` | `leads` (client_uid) | Offline lead sync par upar jaye, duplicate na bane | staff sirf assigned; dusre ki lead 403 | Offline lead add → sync → server par 1 hi lead; dobara sync → duplicate nahi | Built |
| 6 | Leads → Import/Export | "Lead CSV import/export" | `POST /imports/leads`, `GET /exports/leads.csv` | `backend/csv_io.py` | `leads` | Dedupe + error rows report | export owner only; import staff apni lead | Galat row wali CSV → sahi row import, galat row error list mein, chup-chaap gayab nahi | Built |
| 7 | Approval → Naya change | "Approval ke liye bhejo" | `POST /approvals` | approvals insert | `approvals` | Pending badge | owner/staff propose | Title khaali → error; sahi title → pending list mein | Built |
| 8 | Approval → Faisla | "Approve karo" / "Reject karo" | `POST /approvals/<id>/decide` | decide + `audit_log` | `approvals`, `audit_log` | — (execute manual, API Phase-3) | **owner only** | Staff decide kare → 403; owner approve → status badle + audit log entry | Built |
| 9 | Aur → Competitor | "Aaj ki jaankari save karo" | `POST/GET /competitors` | competitor insert, `tools/competitor_watch.py` diff | `competitors` | Weekly snapshot diff (manual data) | owner/staff | Price badal kar dusra snapshot → diff mein change dikhe; scraping kahin nahi | Built |
| 10 | Aur → Negative check | "Check karo" | — (browser/tool) | `tools/negative_gate.py` validate | — (list) | 4-gate check | owner/staff | Buyer word (price/near me) negative mein → FAIL; job/vacancy → PASS | Built |
| 11 | Aur → Kill check | "Faisla dekho"; setting target CPL ₹300 | — (browser/tool) | `tools/budget_guard.py` kill_check | — | Kill rule: ≥3× CPL + 0 qualified + ≥30 click | owner | ₹900 kharch, 0 qualified, 40 click → PAUSE-REVIEW; 10 click → WAIT-SAMPLE | Built |
| 12 | Aur → Connections | "Status check karo", "Lead sync karo", token clear | `GET /integrations`, `POST /sync/leads` | `integrations.registry` | `integrations` | Status khud connected nahi banta | owner/staff; token session-only | Env khaali → not_connected; env bhara → pending, connected kabhi auto nahi; token value kabhi screen/API mein nahi | Built |
| 13 | Aur → Data | "Data download (backup)", sample demo, sab clear | `POST /backup` | `ops.backup` + `verify_backup` sha256 | poora SQLite | Weekly backup job | owner only | Backup banao → verify counts match; sample data sync nahi hota | Built |
| 14 | (Backend) Notifications | Ack button (API) | `GET /notifications`, `POST /notifications/<id>/ack` | `ops.notify`, `ops.budget_alert` dedup | `notifications` | Budget state par ek din ek alert; worker retry/dead | notifications permission | Cap 90% cross → ek ALERT; dobara wahi din → dusra alert nahi; URL na ho to "sent" jhooth nahi, queued rahe | Built (queue) |
| 15 | (Backend) Jobs | "Run due" | `GET /jobs`, `POST /jobs/run-due`, `POST /queue/run` | `scheduler.run_due`, `worker.run_once` | `jobs`, `webhook_queue` | budget_check, daily_report, followup_due, weekly_backup | owner only run | Job chalao → last_result + next_run save; fail job dead list mein dikhe, chhupe nahi | Built |
| 16 | Docs/Code → Event dictionary + Asset checklist | — | `GET /events/dictionary`, `POST /events/validate` | `backend/events.py` | — (code/doc) | Launch gate par check | owner/staff (validate) | Har event: naam/meaning/source/label/required fields likha ho (code mein hai, test pass); har asset: account kiska, access kisko, 2-admin haan/na — khaali khana = launch nahi | Event dictionary **Built**; asset checklist **banana hai** (doc only) |
| 17 | Launch gate (doc + approval) | Owner haan (likha hua) | `POST /approvals` (launch proposal) | — | `approvals`, `audit_log` | — | owner only haan | Policy check, "Normal ₹999" matlab likha, test call, number/price, negatives, worst-case budget — ek bhi fail = paisa nahi | Pattern — gate record save **banana hai** |
| 18 | Review / Follow-up draft | Draft banao (API) | `POST /reviews`, `POST /followups`, `GET /followups/due` | `ops.create_review_request`, `ops.schedule_followups` | `review_requests`, `followups` | Due draft notification; bhejna manual/official channel se | staff sirf apni lead | Bina booking review draft → error; opt-in bina reactivation due nahi | Built (draft) |

Phase-1 mein **nahi** hoga: live API write, auto message bhejna, Meta
campaign (Google baseline ke baad chhota test), CRM software kharidna,
multi-client portal, billing/invoice, creative studio, evolution centre.

---

## 4. Adapted phase order (8 heavy phase ki jagah 5 halke)

| Phase | Kaam | Exit gate (pass bina agla phase nahi) | Approval / paisa |
|---|---|---|---|
| **0 — Sach aur gate band karo** (₹0) | Cross-platform worst-case budget check dashboard par dikhao (backend row 2 built hai), asset checklist doc (row 16; event dictionary built hai), launch-gate record (row 17), "Normal ₹999" matlab + asal margin client se likha, Keyword Planner se Jaipur CPC/volume, backup number ready, dashboard↔backend sach ek (SQLite = sach) | Gate checklist kagaz par pass; worst-case math screen par; report sample client ko dikhaya | Client fact confirm; paisa ₹0 |
| **1 — Manual live loop, 30 din** (₹0 extra tool) | Google Search paused-first draft → owner haan → start ~₹1,300/day, cap ₹5,000; call reporting 30s+ primary; roz lead entry + score; review QR neutral ask; daily one-line, weekly kill/scale; developer-token/Cloud API access apply day-1 | Asal cost/call, call→booking, cost/booking number aaye; data-adhoora din kam hon; weekly loop bina toote chale | Owner launch haan + cap haan; paisa sabse last; independent checker launch par |
| **2 — Halki automation** (~₹2,000–7,000/mo estimate, quote pehle) | Virtual number faisla (caller number/missed-call sach), official WhatsApp Cloud + inbox, Meta chhota test ₹300–500/day (ad spend alag), push notification asal channel par, score weights calibrate | Response-time median naapa jaye; missed-call callback sach mein ho; opt-in list saaf; koi ban/policy strike nahi | Har paid cheez par cost-preview + owner haan; self-host par named maintainer |
| **3 — API: pehle read, phir gated write** | Google Ads API read-only (spend/call auto) → write sirf approval queue se; GBP API (verified 60+ din + Basic Access) review draft; GA4 read; offline conversion consent ke saath | Manual spend entry band; budget alert sach mein automatic; har write audit log mein; rollback test pass | Token/approval bahar ka hai, date promise nahi; har write-class par owner haan |
| **4 — Multi-client / agency** | Tenant isolation asal mein (har query client_id filter, users mein client_id, isolation test), per-client portal/report, dusra niche pack asal client aane par, asset register system | Dusra client bina data mix hue chale; isolation test pass (client A ko B ka data kabhi nahi); backup/restore har client par test | Har client data consent; licence obligation check |

Evolution/governance alag phase nahi hain: governance har phase mein
(approval + audit + builder ≠ approver), evolution har hafte (weekly loop,
kill/scale, weight calibration). OS ko product bana kar bechna alag
business faisla hai — is blueprint mein nahi hai.

---

## 5. Antim sach (devil's advocate)

- 12 domain ka naksha sahi hai, lekin aaj **Built Lead, Market-data, governance,
  capability registry, cross-platform budget guard (backend) aur event
  dictionary/labels** hain; baaki Partial/Pattern hai.
  Ye kamzori chhupani nahi hai.
- Sabse pehle toottega: **CRM entry ki aadat**, phir caller-number gap,
  phir API approval ka intezaar, phir chhote sample par bade faisle.
- ₹300 target hai, sach nahi. Cap ₹5,000 hai, lekin Google 2× aur Meta
  +75% overshoot ke saath daily budget cap ke barabar rakha to ek din cap
  tootega — worst-case check backend mein ban gaya hai, ab use dashboard par dikhana aur launch gate par istemal karna Phase-0 ka kaam hai.
- Tenant isolation abhi naam ki hai (column hai, filter nahi). Dusra
  client lene se pehle Phase-4 gate pass karna hoga, warna data mix hoga.
- "Best" tab kahenge jab 30 din asal data par cost/booking target ke
  andar aaye aur weekly loop bina toote chale. Usse pehle best/perfect/
  production bolna jhooth hoga.
- Ye doc file-check hai, independent QA ya legal advice nahi. Launch /
  major change par independent checker lagega. Koi live campaign/spend
  is doc se authorised nahi hota.
