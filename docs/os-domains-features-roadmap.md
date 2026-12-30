# Ads OS — Domains, Features, Gap Analysis aur Roadmap

Date: 30 Dec 2026 · Simple Hinglish · Team D file-check (independent QA / launch certificate NAHI, builder ≠ approver)
Padha gaya: `CLIENT_GROWTH_FRAMEWORK.md` (530 line), `docs/backend-map.md`, `docs/domain-map.md` (32 domain), `docs/roadmap.md`, `docs/modules.md`, `docs/gates.md`, `docs/benchmarks.md`, `docs/architecture.md`, `docs/playbooks.md`, `docs/ui-arrangement.md`, `README.md`, `admin/SPEC.md`, 16 `skills/*/SKILL.md`, `niche-packs/spa-jaipur/`, `config/client.example.yaml`, backend/tools/tests file list.
Prior hunt: `github-ads-repos-hunt`, `complete-ads-os-blueprint`, `ads-os-best-mix-workflow-pointers`, `ads-os-qa-gaps-improvements`, `user-resources-evaluation` (sab 2026-12-30, goal files folder mein).
Verify kiya: `python3 -m unittest discover -s tests` → **22 tests PASS** (14 tools + 8 backend), 30 Dec 2026 ko khud chalaya. [Verified]
Rule: paisa sabse last. Cap ₹5,000/day billing cap hai, target nahi. Koi live campaign/spend is doc se authorised nahi. Billing/invoice OS mein NAHI hai (user ne 30 Dec 2026 ko hataya — wapas mat lao).

---

## 0. Ek line ka sach

- OS ka **dimaag mazboot hai** (framework, gates, research, benchmarks ka aadha hissa), **haath kamzor hain** (live API, caller number, review automation, CRM aadat, notifications, scheduler — sab missing/manual).
- Aaj OS = **blueprint + offline tools + local backend + static dashboard**. Live system NAHI hai. Ek bhi live campaign/lead/report asal data se is OS se nahi chala. [Verified — README + backend-map khud ye kehte hain]
- "Best" tab kahenge jab 30 din asal data par cost/booking target ke andar aaye aur weekly loop bina toote chale. Usse pehle "best/perfect/production" bolna jhooth hoga.

### Aaj sach mein kya built hai [Verified — file list + tests]

| Cheez | Sach status |
|---|---|
| Framework | `CLIENT_GROWTH_FRAMEWORK.md` 530 line, 24 section + Appendix A/B/C (61 benchmark row deep-merge) |
| Skills | 16 skill file, har ek sirf 14–18 line (procedure+gates+benchmark — patli hai, gehri nahi) |
| Tools (Python stdlib, ₹0) | 6 tool: lead_scorer, report_generator, budget_guard, approval_queue, competitor_watch, negative_gate |
| Backend | `backend/app.py` (136 line) + `db.py` SQLite, REST API, token auth, rate-limit 120/min, 64KB body limit, audit_log |
| Dashboard | `admin/index.html` static app, data browser **localStorage** mein, khaali shuru, sample labeled demo. Backend se juda NAHI hai |
| Templates | 4: lead-register.csv, call-script-4-sawal, weekly-report, approval-record |
| Niche pack | 1 hi: spa-jaipur. Dusri category (dentist/salon/gym) pack NAHI hai |
| Tests | 22/22 pass [Verified 30 Dec 2026] |
| Live API | Google/Meta/GBP/WhatsApp — **ek bhi juda NAHI** (token/approval pending) |
| Hosting | Local/LAN only. Public internet ke liye HTTPS + reverse proxy + backup plan NAHI hai |

---

## 1. Har domain jo OS mein hona chahiye — features + current status

Status matlab: **Built** = code/file chal raha hai · **Pattern** = sirf likha hai, haath se hota hai · **Partial** = aadha hai · **Missing** = hai hi nahi · **User** = user khud karta hai (OS sirf check kare) · **Later** = jaan-boojh kar baad mein.
Owner final (30 Dec 2026): Muse = ads, leads, reviews, competitor watch, spam filter, budget alerts. User = GBP, website/booking, social, missed-call callback, repeat customer. Later = SEO/GEO/AEO, multi-client.

### A. Strategy aur paisa (dimaag wale domain)

| # | Domain | Features jo hone chahiye | Status | Gap / note |
|---|---|---|---|---|
| 1 | Strategy & unit economics | allowable CPA, margin, ticket/basket, capacity, loss cap, cap vs start budget, break-even CPL | Pattern | ₹300 saving, ₹1,883 basket, 40% margin, CPA ~₹753 — sab **Assumption**, asal margin NOT VERIFIED |
| 2 | Offer & pricing design | price+duration framing, 3-package anchoring, asal scarcity, offer validity, client-approved offer sheet | Pattern | "Normal ₹999" ka matlab **UNKNOWN** — pakka hue bina ad mein nahi. Offer sheet template missing |
| 3 | Market / competitor research | poora census, rating/review median, price-public %, website %, area map, price anchor | **Built (data)** | Jaipur spa 204 census mazboot [Verified]. Dusri city/category ke liye repeatable census tool missing — haath se hoga |
| 4 | Keyword / intent research | intent groups, match type, Hindi variants, negatives day-1, Keyword Planner volume/CPC | Partial | Intent groups + niche pack hai; Jaipur CPC/volume **NOT VERIFIED** (Planner check baki) |
| 5 | Audience / targeting | radius+Presence, schedule=jawab ke ghante, device, demographic, retargeting list, exclusion list | Partial | Radius/schedule likha hai. Retargeting, customer-list upload (consent ke saath), exclusion management — **Missing** |
| 6 | Seasonality / planning calendar | festival/wedding calendar, demand direction, budget pehle se plan | Partial | Direction only, Jaipur data **NOT VERIFIED**. Calendar file missing |
| 7 | Capacity / slot inventory | room/therapist/slot bharne par ad slow/stop, peak-hour rule | Missing | User: "capacity limit nahi" — lekin slot bhar gaya to ad paisa barbaad. Gate likha hai framework mein, system mein nahi |

### B. Campaign banana aur chalana

| # | Domain | Features | Status | Gap / note |
|---|---|---|---|---|
| 8 | Campaign build (Google) | paused-first draft, structure, RSA copy, assets, bidding ladder, QA checklist, owner preview | Pattern | Skill file hai, build haath se Ads UI mein hoga. Bulk build / Editor export / API build — Missing |
| 9 | Meta Ads | CTWA, creative test, policy check, Ad Library read, learning-phase diagnosis | Pattern (Phase 2) | ₹300–500/day test plan hai; CPM/CPC/chat bands **Assumption**, Jaipur-verified nahi |
| 10 | Creative production & asset library | photo/video consent record, copy bank, headline bank, funnel map cold/warm/hot, creative fatigue watch, version history | Partial | Funnel map likha hai. Asset library, consent register, fatigue ka numeric threshold — **Missing/MISSING benchmark** |
| 11 | Landing page / website check | speed test, CTA test, message-match, privacy page, call/WhatsApp button mobile test | User + check only | Page-speed seconds threshold **MISSING**. Muse banayega nahi, launch gate par check karega |
| 12 | Launch gates | policy check, service meaning, tracking test call, number/price, negatives, loss cap, owner haan, paisa last | **Built (checklist)** | Gate pass/fail ka record system mein save nahi hota — approval-record template haath se |
| 13 | Safe-change / approval queue | propose → dry-run → owner haan → backup → execute → verify → rollback, audit log | **Built (tool+API)** | Execute step manual hai (API nahi). Silence = approval nahi, auto-apply OFF — sahi hai |
| 14 | Budget pacing & money safety | cap WATCH 70/ALERT 90/STOP 100, loss cap, spike pause, cost-preview gate, balance alert | **Built (tool+API)** | Spend haath se entry hota hai. Push alert (WhatsApp/email) **Missing** — API token tak manual check |
| 15 | Negative keywords & spam filter | 4-gate negative, allow-list, block list, quality tag, spam score reason | **Built (tool)** | Search-term data haath se laana padta hai; auto search-term mining Missing |
| 16 | Fraud / invalid click watch | invalid-click rate, ajeeb spike, competitor-click shak, IP exclusion soch | Missing | Google khud kuch filter karta hai; OS mein iska koi record/rule nahi |

### C. Lead, CRM aur customer

| # | Domain | Features | Status | Gap / note |
|---|---|---|---|---|
| 17 | Lead capture | call/WhatsApp/form/walk-in/GBP ek register, source tag, signal tag, same-day entry | Partial | Register + scorer hai. Form→CRM auto-entry, WhatsApp inbox — Missing (Phase 2) |
| 18 | Call tracking | call reporting 30s+ primary, duration, missed-call alert, caller number, recording (consent ke saath) | Partial | Google call reporting ₹0 extra [Verified feature], lekin India mein caller number NAHI dikhta, recording US/Canada only. Virtual number Phase 2 (~₹2,000–5,000/mo, secondary quote) |
| 19 | Lead scoring & qualification | score 0–100 + reason, HOT/WARM/COLD, 4-sawal weights, spam −40, invalid phone −30 | **Built (tool+API)** | Weights hamare internal rule hain, asal booking data se calibrate NAHI hue |
| 20 | CRM pipeline | stages New→Contacted→Booked→Visited→Review→Repeat/Lost, status, booked amount, response-time record | **Built (basic)** | Sheet/backend basic hai. Staff assignment, task/reminder auto, dedup (ek number do baar) — Missing |
| 21 | Speed-to-lead | lead time vs jawab time, 5-min rule, median weekly, named human per shift | Partial | Template mein record hai; naapne ka auto tareeka + benchmark **MISSING** (30 din measure) |
| 22 | Follow-up & reactivation | booking reminder, location pin, 30–45 din opt-in reactivation, approval-queue drafts, Take Over | Pattern | Official WhatsApp API + Chatwoot Phase 2. Opt-in bina blast kabhi nahi |
| 23 | Missed-call callback | 5-min callback, number pata ho tabhi | User | Ads report mein number nahi → proper hal virtual number hi hai. OS sirf record rakhe |
| 24 | Repeat / LTV / membership / referral | repeat tag, package, referral code, LTV hisaab | User + Later | CRM tag socha hai, system nahi bana. LTV benchmark MISSING |
| 25 | Appointment / booking ops | slot book, reminder, no-show record, staff task | Partial | Call script 4-sawal hai [Built template]. Appointment system Missing (Phase 2 CRM task) |
| 26 | Staff training / call quality | call script, price batane ka tareeka, objection jawab, call QA checklist | Partial | 4-sawal script hai. Poori training + QA scoring Missing — booking yahin banti-bigadti hai |
| 27 | Payment link (halka finance) | UPI link/QR owner account par, CRM mein record | Later (Phase 2) | Billing/invoice hata diya gaya hai — ye sirf payment record hai, invoice system nahi. Gateway fees NOT VERIFIED |

### D. Bharosa, review aur organic

| # | Domain | Features | Status | Gap / note |
|---|---|---|---|---|
| 28 | Review system | neutral ask har customer ko ek jaisa, QR/link, reply draft + human approve, low-star human, rating trend | Pattern | QR+ask chalega; reply automation GBP API tak draft-only. Fake/incentive/gated review kabhi nahi (legal line) |
| 29 | GBP management | posts, photos, Q&A, offers, verification, categories, services/prices | User | OS check kare, chalaye nahi. GBP API Phase 3 (verified 60+ din + website listed + Basic Access) |
| 30 | Social content | pillars, reel calendar, post approval | User | OS mein system nahi — jaan-boojh kar |
| 31 | SEO / GEO / AEO | local search, AI answers, citations, listing consistency | Later | Research pending. Tab tak OS mein SEO ka daava nahi |
| 32 | Competitor watch | weekly teardown rubric, price/offer/review change alert, Ad Library official read | **Built (snapshot diff)** | Scraping mana hai → aadha manual rahega. Auto alert Missing |

### E. Naap, report aur sudhaar

| # | Domain | Features | Status | Gap / note |
|---|---|---|---|---|
| 33 | Tracking & measurement | call 30s+ primary, WhatsApp click, form, GA4, offline conversion upload (consent), UTM/source tag | Partial | Primary conversion rule pakka hai. GA4 setup check, offline upload — Phase 3, consent + legal verify pehle |
| 34 | Attribution | kaunsi lead kis ad/keyword se, last-click vs asal booking, multi-touch soch | Partial | Source tag hai; keyword-level booking attribution API bina nahi hoga |
| 35 | Reporting | daily one-line, weekly one-page, client simple report (paisa/call/booking/profit-loss), data-adhoora flag | **Built (tool+template)** | Asal numbers se bana client sample abhi NAHI bana. Report-quality benchmark MISSING |
| 36 | Analysis | CPL, cost/booking, booking rate, waste, search terms, segment (area/device/hour) | Pattern + tool math | Audit skill pattern hai; segment data haath se. Call→booking benchmark **MISSING** |
| 37 | Improvement / experiments | kill/scale, min-sample, ek-variable test, creative test, test result log | Pattern | Kill 2–3× CPL + min sample, scale +10–20% — internal rule [Verified as rule, benchmark nahi]. A/B stats tool (GrowthBook) traffic bina bekaar |
| 38 | Data quality | entry completeness, dedup, galat number check, "data adhoora" flag, backup+restore test | Partial | Flag hai; dedup + restore test schedule Missing. CRM discipline hi sabse kamzor kadi hai |

### F. System, suraksha aur agency

| # | Domain | Features | Status | Gap / note |
|---|---|---|---|---|
| 39 | Compliance / policy / legal | ad policy check dono platform, licence/GST kagaz, consent, DPDP, call-recording notice, advertiser verification | Pattern | Spa ad policy exact text **NOT VERIFIED** — launch se pehle dono platform current policy check gate hai |
| 40 | Emergency playbooks | ad reject/appeal, backup number, number-band, spend spike, data kho gaya | **Built (doc)** | `docs/playbooks.md` hai. Backup number asal mein ready hai ya nahi — NOT VERIFIED |
| 41 | Security / access / backup | least access, 2 admin, token auth, secrets env mein, backup, restore test, named maintainer | Partial | Ek token = ek owner. Staff/client roles **Missing**. Restore test gate likha, hua nahi |
| 42 | Automation / API layer | Google Ads API, Meta API, GBP API, WhatsApp Cloud, GA4 MCP, scheduler/cron, notifications | Missing (phased) | Developer token + approvals blocker hain. Scheduler + push notification Phase 2 |
| 43 | Dashboard / admin UI | budget pehle, lead scoring, report, approval, competitor, mobile-first, accessibility | **Built (static)** | localStorage only, backend se juda nahi, ek browser = ek data. Real-device 390px check NOT VERIFIED |
| 44 | Backend / data layer | SQLite tables leads/spend/approvals/competitors/audit_log, client_id har table mein, REST API | **Built (basic)** | Multi-client column ready; portal/roles nahi. HTTPS/hosting nahi |
| 45 | Foundation context / config | ek file = business sach (price/area/rules), har skill wahi padhe, niche pack | Partial | `config/client.example.yaml` + 1 niche pack hai. Asli client config bharna + har skill ka use pakka karna baki |
| 46 | Multi-client / agency mode | per-client register alag, client portal, roles, ek-jagah dashboard (GBP+Ads+GA4) | Later | Data mix kabhi nahi — rule hai, system baad mein |
| 47 | Onboarding / client intake | naye client ka fact-sheet, access checklist, 2-admin setup, expectation setting (no guarantee) | Partial | Framework mein hai; ek-page intake form/checklist file Missing |
| 48 | AI agent governance | agent kya kar sakta hai/kya nahi, eval/checker pass, galti log, human gate har write par | Partial | Safe-change + builder≠approver hai. Agent eval set / galti-register Missing |
| 49 | Observability / uptime | error log, health check, alert jab system band ho | Partial | `/health` + audit_log hai. Uptime alert, error notification Missing |
| 50 | Training / SOP / proof track | operator SOP, roz 15-min / hafte 60–90-min routine, Skillshop/Blueprint cert, case-study portfolio | Partial | Weekly routine skill hai; cert/portfolio track roadmap mein hai, shuru nahi |

**Count ka sach (30 Dec 2026 update):** Phase-1 gaps build ho gaye — notifications queue, scheduler, backup/restore verify, staff/client roles, review draft flow, follow-up drafts, offline export, competitor seed (187), dashboard integrations UI + KPI/tab redesign. Detail: `docs/system-completion-checklist.md`. Tests 52 PASS. Live API ab bhi token/approval par atka hai. Matlab OS ka naksha poora hai, lekin aadhe se zyada domain abhi kagaz/manual par hain. Ye kamzori chhupani nahi hai — yahi roadmap ka kaam hai.

---

## 2. Gap vs Google Ads Manager aur Meta Ads Manager

Pehle sahi baat: **Ads OS ko Ads Manager dobara nahi banana hai.** Google/Meta ke paas auction, bidding ML, audience data hai — wo hum kabhi nahi banayenge, banane ki koshish paisa barbaad hai. OS unke **upar ki parat** hai: paisa-suraksha, lead→booking sach, client report, approval gate. Gap do taraf ka hai.

### Jahan Google/Meta Ads Manager humse aage hain (aur rahenge)

| Feature | Ads Manager mein | Hamare OS mein | Hamara jawab |
|---|---|---|---|
| Live campaign data | Real-time spend/click/conversion | Haath se entry (API token pending) | Phase 2 read-only API; tab tak roz manual entry + data-adhoora flag |
| Smart Bidding ML | Max Conversions, tCPA, auction-time signals | Sirf bidding ladder rule likha hai | Unka ML use karo, hum gate lagayein (tCPA ~30 conv/30 din baad hi) |
| Audience / retargeting | Website visitors, customer list, lookalike/similar | Missing | Phase 2–3, consent ke saath; chhote budget par pehle Search intent |
| Creative diagnostics | Asset rating, ad strength, fatigue signal | Funnel map + manual test | Unke signal padho, faisla qualified call se lo, click se nahi |
| Recommendations tab | Auto-suggestions (aksar budget badhane ko kehta hai) | Hamara kill/scale rule | **Recommendation blindly apply kabhi nahi** — cap aur CPA se check karke hi |
| Experiments | Drafts & experiments, A/B split | Ek-variable test rule, stats tool nahi | Chhota sample = bada faisla nahi; GrowthBook traffic badhne par |
| Policy / disapproval | Turant status + appeal button | Playbook likha hai | Unka status roz check (weekly routine), appeal ek baar saboot ke saath |
| Keyword Planner / reach planner | Volume/CPC estimate official | NOT VERIFIED band | Planner hi source of truth — launch se pehle wahi se number lao |
| Billing / balance | Auto-payment, invoice, GST | OS mein jaan-boojh kar NAHI | User/client khud; OS sirf cap aur spend record rakhe |
| Mobile app + alerts | Push notification, one-click pause | Koi push nahi | Phase 2 notification; tab tak roz 15-min check routine |
| Support / uptime | Google/Meta ka support, 99%+ uptime | Ek local server, ek maintainer | Self-host sirf named maintainer ke saath, warna cloud/manual |

### Jahan hamara OS Ads Manager se aage hai (yahi hamari taqat hai)

| Feature | Ads Manager | Hamara OS |
|---|---|---|
| Asal booking/revenue | Conversion matlab aksar call/page-view; booking ka sach nahi | CRM register: booking + paisa + cost/booking vs ₹300 saving target |
| Call→booking rate | Nahi deta (India mein caller number bhi nahi) | 4-sawal script + register se khud measure hoga |
| Lead quality / spam | Click ginata hai, junk lead nahi pehchanta | Score 0–100 + reason, negative 4-gate, block list |
| Paisa-suraksha gate | Budget badhane ko uksata hai | Cap = cap, loss cap, WATCH/ALERT/STOP, paisa sabse last, owner haan har write par |
| Client-simple report | Vanity metrics (impressions, CTR) bhara hota hai | Ek page: spend, call, booking, revenue, profit/loss — Hinglish mein |
| Local research | Jaipur spa ka data nahi deta | 204 competitor census, price anchor, Mansarovar 53 spa [Verified] |
| Review + follow-up + repeat | Ads Manager ke bahar hai | Neutral review ask, opt-in reactivation, response-time record — ek hi system mein |
| Data ownership | Data platform ke paas | Register/backend apne paas, vendor lock-in nahi, Phase 1 ₹0 extra tool cost |

**Seekh:** Ads Manager = engine, Ads OS = driver + brake + hisaab-kitaab. Engine dobara mat banao; brake aur hisaab mazboot karo.

---

## 3. Benchmarks — label ke saath (koi number bina label nahi)

### Verified (asal data / khud check kiya)
- Jaipur spa census: 204 listings, rating median 4.3, reviews median 98, price public 16.7%, website 20.1%, Mansarovar 53 spa.
- Purane ad accounts: ₹61,000 paid, 61 tracked calls, ₹1,000/call overall, best ₹226/call, Search CTR 9.01%, CPC ₹14.97 (ek campaign ka asal).
- Prices supplied: ₹999–₹3,500, 60 min each (client diya hua; "Normal ₹999" matlab UNKNOWN).
- Tests: 22/22 pass, 30 Dec 2026 khud chalaye.
- Google call reporting India limit: duration dikhta hai, caller number nahi; recording US/Canada only. [Hunt mein verified]
- GBP API gate: verified 60+ din + website listed + Basic Access approval, quota 0 → 300 QPM.

### Assumption (andaaza hai, sach mat bolo)
- ₹300/customer saving, ₹1,883 basket, 40% margin → allowable CPA ~₹753 isi par tika hai.
- Cap ₹5,000/day, start ~₹1,300/day, split Spa ₹4,700 + Brand ₹300 + Hotel ₹0.
- India spa CPC band ₹10–60, median ~₹24.5 (secondary source, Jaipur NOT VERIFIED).
- Meta CPM/CPC/WhatsApp-chat bands — directional guess.
- Review target 50/90 din — target hai, guarantee nahi.
- Phase 2 tool stack ~₹2,000–7,000/mo (secondary quotes; sab paid ek saath lene par range cross ho sakta hai).
- WhatsApp rate ~₹0.86/marketing msg, ~₹0.12 utility/service, 1,000 service msg/mo free (secondary — Meta Billing Hub mein re-verify).
- Virtual number ~₹2,000–5,000/mo; Frappe Cloud $20/mo se; Chatwoot cloud $19/agent/mo se (sab secondary, quote pehle).

### Internal rules (benchmark nahi, paisa-bachao niyam hain)
- Budget WATCH 70% / ALERT 90% / STOP 100%. Kill: 2–3× target CPL + 0 qualified + minimum sample. Scale +10–20% ek baar. Click→real call min 4–5%, target 8–10% (purana asal 1.23% / best 4.62% — target umeed hai, proof nahi). Score HOT ≥75, WARM ≥45. tCPA ~30 conversion/30 din baad.

### MISSING (hai hi nahi — invent karna mana hai)
- Call→booking rate, asal CPL/ROAS, response-time median, creative winner benchmark, report-quality benchmark.
- Jaipur/Mansarovar keyword volume + CPC. Page-speed seconds threshold. Creative fatigue numeric threshold. PMax conversion-volume exact number. OR-Tools lagane ka volume trigger.
- Asal margin/ticket, GST/licence kagaz status, spa ad policy exact text (dono platform), 24x7 claim verification.
- 6 user-resource doc NOT OPENED the — un par koi decision nahi liya gaya.

---

## 4. Skills / repos / frameworks — verdict ke saath (hunt se)

Stars/license = GitHub API snapshot 30 Dec 2026 (badalte rahenge). Rule: **stars ≠ sahi faisla, licence pehle, read-only/gated > autopilot, hosted OAuth bina security audit kabhi nahi, AGPL internal theek / client-service par obligation check.**

### Adopt karo (timing ke saath — sab "abhi" nahi)
| Repo / framework | Verdict | Kab / shart |
|---|---|---|
| AgriciDaniel/claude-ads (12,176★, MIT) | **ADOPT pattern** — audit skills, export-mode, gated write | Abhi; skills padhkar, blind install nahi. Ek hi audit primary rakho |
| Chanlinnn/google-ads-agent-skills (7★, MIT) | **ADOPT pattern** — read-only diagnose + policy-gated write + dry-run digest | Abhi; chhota repo, har file padho |
| kLOsk/adloop (322★, MIT) | **ADOPT pattern, connect nahi** — preview→approval→cap→log | Safety pattern hamare safe-change mein pehle se hai; cloud audit bina nahi |
| mathiaschu/meta-ads-analyzer (489★, MIT) | **ADOPT** Meta test analysis ke liye | Phase 2 Meta test par; data Meta official Ads MCP se |
| coreyhaines31/marketingskills | **ADOPT selective** — 8–10 skill framework adapt | User-resources verdict; poora repo import nahi, SaaS hissa chhodo |
| LeadsOasis guide | **ADOPT patterns** — scoring/approval/opt-out design | Product mat kharido, outbound model nahi |
| Google Ads call reporting | **ADOPT** ₹0 extra | Launch ke saath; forwarding number kabhi print mat karo |
| Official WhatsApp Cloud API + Chatwoot (42,093★, enterprise/ ke bahar MIT) | **ADOPT Phase 2** | Opt-in + approved template; cloud $19/agent/mo ya self-host + named maintainer |
| EspoCRM (3,764★, AGPL) / Frappe CRM (4,195★, AGPL, cloud $20/mo se) | **ADOPT jab sheet chhoti pade** | Named maintainer zaroori; abhi nahi |
| google-api-python-client ya nodejs-client (ek stack) + google-analytics-mcp (4,069★, Apache-2.0, read-only) | **ADOPT approval ke baad** | GA4 number report se pehle GA4 UI mein cross-check |
| ViraBuilds/review-request-kit pattern (0★, MIT) | **ADOPT pattern only** | Code padhkar; proven product mat samjho; neutral ask har customer ko ek jaisa |
| Hamare apne 16 skills + framework | **BASE** | Yahi OS hai; bahar ka pattern ismein ghulega, iski jagah nahi lega |

### Reference (idea lo, install/connect mat karo)
- dgtldept/claude-marketing (282★) — claude-ads se overlap, do audit system mat chalao. nowork-studio/notfair-plugin (4,461★) — skills achhi, hosted $99/mo mehenga. proxy-intell Ad Library MCP (343★) — cost NOT VERIFIED, README nahi, caution. meka-im Trends agent (1,105★) — direction only, Keyword Planner sach hai. synectus/OpenGMB (49★) — GBP pilot candidate, pehle code audit + test profile + read-only, Pari token day-one par nahi. Metabase (51,181★, AGPL) / Evidence (7,237★, MIT) — multi-client reporting baad mein, dono ek saath nahi. GrowthBook (8,773★) — A/B jab traffic kaafi ho. Twenty CRM (62,933★) — overkill abhi. n8n — glue reference, ek aur server hai. Appsmith (41,434★) — bhavishya ke admin panel ki shape. google/skills (official) — Ads API/GA4 data layer ke liye baad mein. The Automation Guy / QVOO / SiteVisit / Real Estate Pipeline — architecture/flow adapt, product/bulk-calling reject. eracle/OpenOutreach + debpalash/OpenGTM — pattern/design steal, deploy nahi. google/or-tools — best quality resource, Phase 2/3 park (lead assignment jab volume rules se bada ho; trigger number MISSING).

### Reject (karan ke saath — dobara mat kholo bina naye saboot ke)
- **Ryze hosted MCP** (irinabuht12 9,887★ funnel, $89/mo) — data unke server par, pehle hi reject. **WAHA / Evolution QR / Baileys** — unofficial WhatsApp, main number ban risk (throwaway prototype / official-gateway reference / samajhne ke liye hi theek). **Ad Library scraper** — ToS risk. **pipeboard meta-ads-mcp** — archived. **cohnen/mcp-google-ads** — 14+ mahine stale. **Adspirer/Markifact hosted OAuth** — bina security audit client account nahi. **SuiteCRM/Superset/Redash/Airbyte** — bhaari/overlap. **FreeSWITCH/Asterisk** — ops bojh + toll-fraud risk. **ReplyBuzz** — GBP approval mila hi nahi, band hai. **Session replay (OpenReplay)** — spa site par DPDP/privacy risk. **Typebot Pari ke liye** — call/WhatsApp button bot se behtar. **Bulk calling/blast** — kabhi nahi. Licence-nahi wale repo — use nahi.

### Jo koi repo cover nahi karta (khud banana padega — yahi asal kaam hai)
1. Mature open-source review automation (Birdeye jaisa) hai hi nahi → QR + neutral ask + human-approved reply apna system.
2. Jaipur spa ka asal data (204 census, keyword, negative, price copy) → hamari research.
3. Call→booking sach → CRM register + roz entry hi batayegi.
4. Safe competitor watch (scraping mana) → aadha manual, alert khud banana.
5. Automatic budget alert → API token tak manual; token = poori self-hosted Google tool duniya ka ekmatra blocker.

---

## 5. Suggestions / add-ons — impact ke order mein

### P0 — launch se pehle, bina inke paisa mat lagao (₹0 extra tool cost)
1. **Teen pakke check:** spa ad policy dono platform current text, "Normal ₹999" ka matlab client se likha hua, website/GBP par call-WhatsApp button mobile test + test call. Ek fail = traffic nahi.
2. **Keyword Planner se Jaipur CPC/volume lao** — CPC band assumption khatm karo, start budget asal number par rakho.
3. **CRM entry sabse aasan banao** — ek line 5 cheez (naam, number, poochha kya, booking haan/na, paisa); entry na ho to report par "data adhoora" bada likho. Yahi sabse bada improvement hai, tool nahi aadat hai.
4. **Backup number asal mein ready karo** + GBP/website/ad mein badalne ke steps likhe hon (playbook hai, number ready hai ya nahi NOT VERIFIED).
5. **Response-time record day-1 se** — lead time + jawab time, haath se hi sahi. Booking rate ka aadha sach yahin hai.
6. **Ek audit primary chuno** (claude-ads) — do audit system = do alag salah = confusion.
7. **Pehli asal report ka sample** purane account numbers (₹61,000/61 call) se banao — client ko format pehle dikhe.
8. **Dashboard ↔ backend jodo ya saaf bolo alag hai** — abhi dashboard localStorage, backend SQLite, dono ka data alag. Ye confusion real use mein toottega. Ya to dashboard backend API padhe, ya ek ko hi sach mano.
9. **Backup + restore test ek baar karke dikhao** — SQLite copy + sheet export, restore karke verify. Gate likha hai, hua nahi.

### P1 — pehle 30 din live data ke saath (₹0–halka kharch, owner haan har kharch par)
10. **Virtual number ka faisla jaldi lo** (~₹2,000–5,000/mo secondary quote) — caller number + missed-call sach chahiye to Phase 2 ka kharch Phase 1 mein laana pad sakta hai; warna pehla mahina aadha andhera.
11. **Google Ads developer token application day-1** — approval time lagta hai, date ka promise client ko kabhi nahi.
12. **Score weights calibrate karo** asal booking data se (30 din baad) — abhi weights andaaza hain.
13. **Dedup + data-quality check** backend mein — ek number do lead, galat number, adhoori entry auto-flag.
14. **Notification ka halka rasta** — budget ALERT par owner ko message (manual routine se shuru, API baad mein).
15. **Creative bank banao** — headline/copy/photo consent register ke saath, winner qualified call se napo.
16. **Call QA checklist** — 4-sawal script ke aage: price batana, objection, booking confirm. Hafte mein kuch call suno (consent ke saath hi recording).
17. **Seasonality calendar file** — Jaipur festival/wedding direction + Trends, data NOT VERIFIED label ke saath.

### P2 — lead badhe tab (~₹2,000–7,000/mo tool stack, quote pehle, owner haan)
18. **Official WhatsApp Cloud API + Chatwoot inbox** — opt-in, approved template, INR billing + number coexistence verify pehle. Message charges tool range se alag.
19. **CRM upgrade** Espo (self-host + maintainer) ya Frappe Cloud — sheet chhoti pade tabhi, pehle nahi.
20. **Meta chhota test ₹300–500/day** — Google baseline ke baad hi, ad spend tool cost se alag, policy check har creative par.
21. **Scheduler/cron** — daily report + budget check auto, lekin bhejne se pehle human nazar.
22. **Staff/client roles** backend mein — staff sirf apni lead dekhe, client sirf report.
23. **Retargeting halka test** — website visitors, consent ke saath, chhota budget, frequency cap soch ke.

### P3 — scale / agency (approval + asal data ke baad hi)
24. **GBP API** (verified 60+ din + Basic Access) — review reply draft auto, human approve, low-star hamesha human. OpenGMB pilot audit + test profile ke baad hi.
25. **Offline conversion upload** — booking import, sirf consent ke saath, sensitive/health data kabhi nahi, legal/policy verify pehle.
26. **Multi-client portal** — Metabase ya Evidence (ek hi), per-client data alag, client consent data ke liye.
27. **Dusre niche pack** — dentist/salon/gym pack tab banao jab dusra client asal mein aaye; pehle se pack banana khichdi hai.
28. **SEO/GEO/AEO system** — Muse research karega kaise karte hain, phir system; tab tak daava nahi.
29. **OR-Tools lead assignment** — volume rules se bada ho tab; trigger number pehle pilot data se banao.

### Kabhi nahi (add-on ke naam par bhi nahi)
Fake/incentive/gated review · fake MRP/discount/scarcity · coded copy · unofficial WhatsApp · scraping · bulk calling/blast · hosted connector bina security audit · auto-apply recommendation · billing/invoice module (user ne hataya) · session replay spa site par.

---

## 6. Improved version roadmap — phases, cost, approval

Cost matlab **extra tool cost**; ad spend hamesha alag hai aur owner ki explicit haan bina kabhi nahi. Labour/hosting/print/CA fees jahan lagein alag likhe hain. Secondary price kharidne se pehle vendor page par re-verify karo.

### Phase 0 — Abhi ke gap band karo (₹0, 1–2 hafte ka kaam, koi approval nahi chahiye siwaaye client fact ke)
- P0 list ke 1–9 item. Dashboard-backend sach ek karo. Restore test. Report sample. Audit primary lock.
- **Exit gate:** launch-gate checklist kagaz par pass, backup number ready, report sample client ko dikhaya.
- Approval: client se "Normal" matlab + price/offer likha hua. Paisa: ₹0.

### Phase 1 — Launch-ready manual system (₹0 extra tool cost)
- Research pakka (Planner CPC), campaign draft paused-first, call reporting, WhatsApp app manual, lead register + scoring, review QR, daily one-line, weekly improvement, developer-token application.
- Start ~₹1,300/day, cap ₹5,000/day (spa-only). **Paisa sabse last, owner haan ke baad hi.**
- **Exit gate (30 din):** asal cost/call, call→booking, cost/booking number aa jaye; data-adhoora din ginne layak kam hon; weekly loop bina toote chale.
- Approval: owner launch haan + budget cap haan. Builder ≠ approver — independent checker launch par.

### Phase 2 — Automation halka karo (~₹2,000–7,000/mo tool stack estimate [Assumption, quote pehle])
- Virtual number, official WhatsApp API + Chatwoot, CRM (Espo/Frappe) jab sheet chhoti pade, scheduler + notifications, staff roles, Meta test ₹300–500/day (ad spend alag).
- Har paid cheez par cost-preview gate: kharch + expected lead pehle likho, phir owner haan.
- **Exit gate:** response-time median naapa ja raha ho, missed-call callback sach mein ho raha ho, WhatsApp opt-in list saaf ho, koi ban/policy strike na ho.
- Approval: har tool kharch par owner haan; self-host par named maintainer ka naam likha ho, warna cloud/manual.

### Phase 3 — API aur scale (tool cost Phase 2 jaisa + hosting/maintainer; approval-gated)
- Google Ads API read-only pehle (spend/calls auto), phir gated write approval queue se hi. GBP API approval ke baad review draft. GA4 MCP read-only. Offline conversion consent ke saath.
- **Exit gate:** manual spend entry band, budget alert sach mein automatic, har write audit log mein, rollback test pass.
- Approval: developer token + GBP Basic Access (date promise nahi), owner har write-class par haan.

### Phase 4 — Multi-client / agency (hosting + maintainer cost, client consent)
- Per-client register/portal, Metabase ya Evidence ek, niche pack dusri category ke liye asal client aane par, onboarding intake system, case-study portfolio + Skillshop/Blueprint cert proof track.
- **Exit gate:** dusra client bina data mix hue chale, ek-jagah dashboard (GBP+Ads+GA4) sach mein jude, maintainer + backup + restore har client par test ho.
- Approval: har client ka data consent, AGPL licence obligation check client-service se pehle.

### Phase 5 — Product banana ho to (alag faisla, abhi NAHI)
- OS ko dusro ko bechna = alag business: support, uptime, legal, pricing, guardian/platform eligibility — ye sab alag se decide hoga. Abhi OS apne client ke liye hai; product ka daava abhi karna galat hoga.

---

## 7. Antim sach (devil's advocate)

- OS ka naksha (50 domain) poora hai, lekin **Built sirf ~11 domain** hain. Baaki pattern/manual/missing hai — ye file usi ko saaf dikhati hai, chhupati nahi.
- Sabse pehle toottega: **CRM entry ki aadat**, phir caller-number gap, phir API approval ka intezaar, phir chhote sample par bade faisle.
- Ads Manager se jeetna maksad nahi hai; uske upar brake + hisaab + booking-sach lagana maksad hai. Wahi hamari alag pehchan hai.
- Pehle 30 din ka kaam "best" saabit karna nahi hai; asal number laana hai — cost/call, call→booking, cost/booking. Uske baad hi scale, Meta, ya bada budget.
- Ye doc file-check hai, independent QA ya legal advice nahi. Launch/major change par independent checker lagega.
