# Meta Ads Manager — Deep Research / Audit (Team B)

**Date:** 30 Dec 2026
**Scope:** Ads Manager structure, objectives, Advantage+, audiences,
Events Manager / Pixel / CAPI, Lead Ads + CRM sync, WhatsApp CTWA,
creative formats, reports/columns, billing (India), Business Manager
(business portfolio) access, policy review, aur backend/API
(Marketing API, app review, access tokens, webhooks, quotas).
**Language:** Simple Hinglish + technical terms (seekhne ke liye).

## Sach seema (honest status) — pehle yeh padho

- Yeh **research audit** hai, live account audit **nahi**. Koi live Meta
  ad account is task mein khola nahi gaya. Account-specific numbers
  (CPM, CPC, cost/conversation, cost/lead Jaipur mein) = **MISSING**.
- Sources zyadatar woh secondary guides hain jo Meta Business Help
  Center / Meta for Developers docs ko check karke likhe gaye hain
  (har source ke saath check-date jahan mila). Jahan number Meta docs
  se aaya hai wahan label hai **Verified (Meta docs)**. Jahan humari
  planning guess hai wahan **Assumption**. Jahan data hi nahi wahan
  **MISSING**. Live screen par launch se pehle har setting dobara
  verify karna — Meta UI aur naam bina notice badalta hai.
- Is doc se koi live campaign/spend authorised nahi hota. Ads OS rule:
  paisa sabse last, owner approval gate pehle.

## Ek-page map — Meta cheez ↔ Ads OS module

| Meta area | Ads OS mein kahan fit | Status |
|---|---|---|
| Campaign/Ad set/Ad structure | `skills/campaign-build`, naming convention | Pattern ready, live build nahi |
| Objectives + performance goal | campaign-build gate | Research done (yeh doc) |
| Advantage+ (budget/audience/placements/creative) | campaign-build + safe-change | Guardrails defined, live test MISSING |
| Custom/Lookalike audiences | lead-capture, crm-pipeline (exclusion lists) | MISSING — seed data chahiye |
| Events Manager/Pixel/CAPI | backend Phase 2/3 integration | MISSING — dataset/pixel abhi nahi |
| Lead Ads (Instant Form) + CRM sync | backend `/leads`, lead_scorer | Webhook design ready (yeh doc), code MISSING |
| WhatsApp CTWA | lead-capture, follow-up | Pattern ready, number/Page link verify MISSING |
| Creative formats/specs | creative checklist | Specs verified (Meta Ads Guide via sources) |
| Reports/columns/attribution | reporting, report_generator | Column set defined, API pull MISSING |
| Billing (India, GST/TDS, prepaid) | budget-alerts, budget_guard | Rules verified, account setup MISSING |
| Business portfolio permissions | security/access gate | Role map ready, live setup MISSING |
| Policy review/appeal | launch-gates, playbooks | Checklist ready |
| Marketing API + tokens + quotas | backend integration layer | Design ready, app/token MISSING |

---

## 1. Ads Manager structure — 3 levels

Har ad 3 level mein banta hai. Galat level par setting dhundhna sabse
badi time-waste hai. [S1][S2]

| Level | Yahan kya set hota hai | Aam galti |
|---|---|---|
| **Campaign** | Objective, buying type (auction aam hai), special ad category, budget **agar** Advantage+ campaign budget on hai | Business ko leads chahiye, objective Traffic chun liya |
| **Ad set** | Conversion location, performance goal (optimization event), audience, placements, budget (agar campaign budget nahi), schedule, attribution setting, bid strategy | Bahut saare chhote ad sets, overlapping audience, learning kabhi complete nahi |
| **Ad** | Identity (Facebook Page + Instagram account), format, creative (image/video), primary text, headline, CTA button, destination URL / message template | Ek hi creative — compare karne ko kuch nahi |

- Ek campaign mein kai ad sets, ek ad set mein kai ads. Ek ad set ke
  saare ads usi audience/budget/schedule/placements share karte hain. [S1]
- **Naming convention (Ads OS rule, Assumption):**
  `Client_Objective_Location_Offer_Date` campaign par,
  `Audience_Placement_Budget` ad set par, `CreativeAngle_Format_vN` ad par.
  Naam se report padhna aasan hota hai, API sync mein bhi kaam aata hai.
- **Consolidation principle:** Advantage+ era mein kam ad sets, har ek
  ko zyada budget. Algorithm ko seekhne ke liye events chahiye
  (Section 5, learning phase). Structure phailaoge to har ad set
  "Learning limited" mein atka rahega.

## 2. Objectives — 6 simplified objectives

Meta ne purane 11 objectives ko 6 mein simplify kiya hai. [S1][S2]

| Objective | Meta kisko dhundhta hai | Local service ke liye kab |
|---|---|---|
| **Awareness** | Reach, ad recall, video views, store traffic | Naya area/brand pehchan; lead expect mat karo |
| **Traffic** | Website/app/Page visit (link click, landing page view) | Website par bhejna hai, conversion tracking kamzor hai |
| **Engagement** | Messages, video views, post engagement | WhatsApp/Messenger chat start karwana (CTWA ka simple start) |
| **Leads** | Instant Form lead, message lead, call, website lead conversion | **Local service ka main objective** — form/call/chat lead |
| **App promotion** | App install / in-app action | Sirf app hai tab |
| **Sales** | Purchase / catalog sales / offsite conversion | Online payment/booking website par hota hai tab |

- **Objective ≠ performance goal.** Objective campaign level par hai;
  performance goal (optimization event) ad set level par — woh exact
  result jiske liye delivery optimize hoti hai (jaise "messaging
  conversations started", "leads", "purchase"). [S2]
- **Conversion location** bhi ad set par hai: website, app, messaging
  apps, instant form, calls. Objective + conversion location +
  performance goal — yeh teeno milkar decide karte hain Meta kis
  insaan ko ad dikhayega.
- Sales, Leads, App promotion par Ads Manager **Advantage+ setup**
  default deta hai (Section 3). Manual settings abhi bhi milti hain. [S1][S2]
- **Ads OS gate:** Objective business outcome se match kare. Primary
  conversion = asal outcome (qualified call / booking / qualified
  lead). Page view, directions, sasta click kabhi primary nahi
  (README core rule 3).

## 3. Advantage+ — Meta AI automation ke 4 levers

Advantage+ matlab: setting tum nahi, Meta ki AI decide kare.
Campaign tab "Advantage+ on" kehlata hai jab teeno — **Advantage+
campaign budget + Advantage+ audience + Advantage+ placements** —
on hon. Koi ek restrict karo to label off ho jata hai. Advantage+
creative alag switch hai, label decide nahi karta. [S3][S4]

| Lever | AI kya decide karta hai | Tum abhi bhi control karte ho |
|---|---|---|
| **Advantage+ campaign budget** (purana CBO) | Budget ad sets ke beech real-time mein move | Total budget, schedule |
| **Advantage+ audience** | Kaun ad dekhega; tumhare age/interest/custom audience sirf **suggestion** hain, hard limit nahi | **Audience controls:** location, minimum age, language, excluded custom audiences |
| **Advantage+ placements** | Ad kahan chalega: Facebook, Instagram, Messenger, WhatsApp, Audience Network, Threads | Placement exclusion (limits ke saath); naye campaigns mein placement chunna hi hat raha hai, exclusion account settings mein ja raha hai [S3] |
| **Advantage+ creative** | Image/video/text ke variations: crop, brightness, text rewrite/generation, music, animation, translation, CTA enhance | Har enhancement on/off alag se |

### Local business ke liye guardrails (sabse important hissa)

- **Location control hamesha hard rakho.** Service area (jaise Jaipur
  radius) audience control hai — Advantage+ audience uske bahar nahi
  jayega jab tak "reach more people likely to respond" type option
  on na karo. Yeh option local service ke liye **off** rakho. [S3]
- **Excluded custom audiences** hard rehte hain: existing customers,
  pehle se lead ban chuke log — inko exclude karo taaki paisa dobara
  unhi par na jaye. [S3][S4]
- **Creative enhancements ek-ek karke check karo.** Kuch default on
  hote hain. AI text rewrite price/promise ka matlab badal sakta hai;
  AI translation us language mein ad dikha sakta hai jisme service
  nahi dete; AI music/animation tone bigaad sakta hai. Price, offer,
  guarantee wale ad par text-generation enhancements **off** rakho. [S3]
- **Advantage+ performance numbers Meta ke apne tests ke hain**,
  independent study nahi. Unhe benchmark mat mano — label:
  **Assumption** jab tak apna 30-din data na aaye. [S3]
- Budget judge campaign level par karo, ad set level par nahi —
  Advantage+ budget jaan-boojh kar barabar split nahi karta. [S1]

## 4. Audiences — Custom, Lookalike, Saved/Detailed

### Custom Audience (apne log)

Do source groups: **apne sources** (website Pixel events, app activity,
catalog, customer list upload, offline activity) aur **Meta engagement**
(video viewers, Page/Instagram engagers, lead form openers, event
responders, WhatsApp/Threads engagement). [S5][S6]

| Baat | Verified (Meta docs) |
|---|---|
| Ek ad account mein custom audiences | Help Center: 500 tak [S6] |
| Website audience retention | 180 din plan karo (Meta pages mein 180/365 dono milte hain — screen hi authority hai) [S5][S6] |
| Page/Instagram engagement retention | 365 din (Help Center) [S5][S6] |
| Customer list | Rolling window nahi; 30 din update na ho to "Outdated" mark, delivery asar pad sakta hai [S6] |
| Minimum size delivery ke liye | Meta single number publish nahi karta; bahut chhoti audience inactive rehti hai, "several hundred" ka ishara milta hai [S6] |
| Expiry | 2 saal active ad set mein use na ho to flag, phir 90 din unused rahe to delete (customer list par pehle instruction maangta hai) [S5] |
| Advantage+ mein role | Included custom audience = **suggestion**; excluded = **hard control** [S5] |

- **Consent rule:** Customer list sirf unhi numbers/emails ki upload
  karo jinhone business ko data dene ki sahmati di ho. List upload
  karte waqt Meta ke customer list terms accept karne padte hain.
  Bina consent ki list = policy + DPDP risk. (Ads OS compliance gate.)
- Website audience **backfill nahi** hoti — banane ke baad se populate
  hoti hai. Pixel pehle lagao, audience baad mein kaam aayegi. [S6]

### Lookalike Audience (milte-julte naye log)

| Baat | Verified (Meta docs) |
|---|---|
| Source (seed) minimum | Kam se kam **100 log**; Meta 1,000–5,000 recommend karta hai [S6][S7] |
| Conversion-based seed | Kam se kam 100 unique conversions, 200+ recommended, 180 din tak ka data [S7] |
| Size ratio | 1%–20%, 1% steps mein; chhota % = zyada similar, bada % = zyada reach [S7] |
| Populate time | ~1–6 ghante [S7] |
| Refresh | Active ad set mein use ho to har 3 din refresh [S7] |
| Inactive | 90 din bina use = inactive; 2 saal = expiring flag [S7] |
| Location | Naye versions mein lookalike ka apna country nahi; ad set ki location targeting decide karti hai [S6] |
| Advantage+ mein role | Sales/Leads/App mein lookalike bhi **suggestion** hai, hard boundary nahi [S7] |

- Seed quality hi sab hai: qualified/booked customers ka seed >
  sirf form-fillers ka seed. Spam leads ka lookalike = spam jaisi
  audience. Isliye CRM stage wapas bhejna (Section 7) important hai.
- Health/financial status suggest karne wali audiences par
  restrictions flag ho sakte hain (Sep 2025 se documented). Spa/clinic
  type business mein seed naming aur source dhyaan se rakho. [S6]

### Detailed targeting (interest/demographic/behaviour)

- Advantage+ audience mein yeh sab suggestion ban gaya hai. Manual
  ad set mein abhi bhi hard targeting milti hai, lekin phir campaign
  Advantage+ nahi rehta.
- **Ads OS approach (Assumption):** Local service mein location +
  age minimum + exclusion hard rakho; interest ko suggestion ke roop
  mein do; asal filtering creative aur offer se karo (price saaf
  likha ho to galat log khud ruk jaate hain).

## 5. Budget, bidding, learning phase

- **Daily budget average hai, hard cap nahi.** Meta kuch din daily
  budget se **75% tak zyada** kharch kar sakta hai, lekin calendar
  week (Sun–Sat) mein 7× daily budget se zyada nahi. [S8]
  Ads OS cap rule ke liye iska matlab: daily budget = cap ÷ 1.75
  safety soch kar rakho, ya account spending limit lagao (Section 11).
- **Learning phase:** Naya ad set ya significant edit ke baad delivery
  unstable rehti hai, cost/result aam taur par zyada. Ad set learning
  se bahar aata hai jab stable deliver kare — aam taur par **last
  significant edit ke baad ke week mein ~50 optimization events**
  ke baad. [S9][S10]
- **Learning limited:** Meta ko lage ki week mein ~50 events nahi
  aayenge (chhoti audience, kam budget, kam bid/cost control,
  overlapping ad sets, rare optimization event, bahut zyada ads).
  Yeh penalty nahi, setup diagnosis hai. [S9][S10]
- **Significant edits learning restart karte hain:** targeting change,
  creative change, optimization event change, naya ad add karna,
  bid strategy change, 7+ din pause. Budget change magnitude par
  depend karta hai (₹100→₹101 nahi, ₹100→₹1,000 haan jaisa example
  Meta deta hai). "20% budget rule" Meta ka published rule **nahi**
  hai — third-party convention hai, label Assumption. [S10]
- **Hisab (formula, benchmark nahi):**
  `Events/week = (Daily budget × 7) ÷ Cost per event`.
  Agar target cost/qualified-lead ₹300 (Assumption) hai to 50
  events/week ke liye daily budget ≈ ₹2,143 chahiye. Chhote test
  budget (₹300–500/day) par qualified-lead optimization learning
  complete nahi karega — isliye shuruaat mein optimization event
  zyada frequent rakho (conversation started / lead), aur quality
  CRM scoring se judge karo. Yeh Ads OS ka sabse bada Meta sach hai.
- **Bid strategies:** Highest volume (default, budget pura kharch
  karke zyada se zyada result), Cost per result goal, ROAS goal,
  Bid cap. Cost goal rakho to daily budget us goal ka kam se kam
  ~5× rakhne ki Meta salah milti hai. [S8] Shuruaat mein Highest
  volume + budget guard hi safe hai; cost cap jaldi lagane se
  delivery ruk jaati hai.
- **Frequency / reach:** Awareness/retargeting mein frequency dekho;
  chhoti local audience mein frequency jaldi badhti hai, creative
  fatigue aata hai. Exact frequency benchmark Jaipur local ke liye
  **MISSING** — apne data se banege.

## 6. Events Manager, Pixel, Conversions API (CAPI), Dataset

### Teen cheezein, ek system

| Cheez | Kya hai |
|---|---|
| **Dataset** | Events Manager ka container. Website, app, offline, messaging, CRM — sab events ek dataset mein aa sakte hain. Purana Pixel ID hi dataset ID ban jaata hai jahan Pixel tha. [S11][S12] |
| **Meta Pixel** | Browser code. Visitor ke browser se event bhejta hai (PageView, ViewContent, Lead, Purchase...). Ad blocker / browser restriction se miss ho sakta hai. |
| **Conversions API (CAPI)** | Server-to-server connection. Tumhara server/CRM seedha Meta ko event bhejta hai. Offline/CRM events bhi isi se jaate hain. |

- Meta ki salah: **Pixel + CAPI dono saath** chalao ("redundant
  setup"). Ek miss kare to doosra pakad le. Duplicate rokne ke liye
  deduplication zaroori hai (neeche). [S13][S14]
- **Events Manager tabs:** Data sources (datasets list), Overview
  (event counts, connection method browser/server, Event Match
  Quality), Test events (live test), Diagnostics (missing parameter,
  duplicate, volume drop jaisi problems), Settings (ID, sharing). [S11][S12]
- **Events Manager count ≠ Ads Manager count.** Events Manager har
  bheja gaya event ginta hai; Ads Manager sirf woh jo ad ko credit
  mila (attribution window ke andar). Dono ka alag hona normal hai. [S12]

### Deduplication — ek action, ek ID

- Browser copy mein `eventID`, server copy mein `event_id` — **same
  value**, aur **same event name** (jaise dono `Lead`). Same dataset
  par 48 ghante ke andar aaya duplicate Meta hata deta hai. [S13][S14]
- ID action ke saath banao: order ID, lead ID, ya server UUID jo
  lead record ke saath save ho. Email/phone ko ID mat banao. Retry
  par **wahi ID** dobara bhejo, naya nahi. [S14]
- Fallback matching `fbp`/`external_id` se bhi hoti hai lekin aam
  taur par tab jab browser event pehle aaya ho — event ID hi reliable
  tareeka hai. [S13]
- Server event ke saath `fbc`/`fbp` cookie values, `action_source`,
  `event_source_url`, client user agent bhejna recommended hai.
  `event_time` 7 din se purana ho to request error de sakti hai
  (website events ke liye). [S13][S15]

### Event Match Quality (EMQ) aur data quality

- EMQ 0–10 score hai: server event ke customer details (hashed
  email/phone, naam, city, IP, user agent) Meta account se kitne
  achhe match hote hain. Meta developer guide **6.0+** ka target
  deta hai jahan mumkin ho. [S11]
- Offline/CRM events par EMQ nahi, **offline data quality score**
  (0–10; 8–10 high, 4–7 medium, 0–3 low) lagta hai — freshness,
  frequency, attribution, accuracy par. [S16]
- PII hamesha normalize + SHA-256 hash karke bhejo (email lowercase,
  phone country code ke saath digits). Raw PII kabhi nahi — sirf
  `lead_id` iska exception hai, woh raw jaata hai (Section 7). [S17]

### Offline / CRM events (purana Offline Conversions API band)

- Standalone Offline Conversions API **May 2025 mein retire** ho gaya.
  Ab offline events dataset + CAPI se jaate hain: CRM event ke liye
  `action_source = system_generated`, store sale ke liye
  `physical_store`. [S16][S17]
- Offline event occurrence ke **62 din** ke andar Meta tak pahunche
  tabhi attribution eligible rehta hai (secondary source; live docs
  se verify karo). [S16]

### Ads OS ke liye matlab

- Website hai to: dataset banao → Pixel lagao → Test events mein
  PageView/Lead verify karo → phir CAPI (platform integration,
  partner, ya apna backend) → dedup check → Diagnostics saaf karo.
- Website nahi / CTWA-only hai to: Pixel ki jagah messaging dataset
  + CRM stage events (Section 7–8) hi tracking backbone hain.
- **MISSING:** Client ka dataset/Pixel exist karta hai ya nahi, EMQ
  kitna hai, Diagnostics mein kya hai — live account khulne par hi
  pata chalega.

## 7. Lead Ads (Instant Forms) + CRM sync

### Instant Form kya hai

- Ad ke andar hi form khulta hai, website par jaana nahi padta.
  Naam/phone/email Meta profile se pre-fill ho sakte hain — isliye
  lead volume zyada, lekin quality aksar kam (galti se tap, purana
  number). Form mein qualifying sawal (area, service, time) aur
  higher-intent review step lagane se quality badhti hai, volume
  ghat-ta hai. Yeh trade-off har client par test hoga — benchmark
  **MISSING**.
- Privacy policy URL form ke liye zaroori hota hai; consent language
  saaf rakho.

### Lead CRM tak kaise pahunche — 3 raaste

| Raasta | Kaise | Kab |
|---|---|---|
| **Manual download** | Ads Manager / Page se CSV | Sirf backup; lead 90 din baad Meta se download nahi hoti [S18] |
| **Partner integration** | Zapier/Make/LeadsBridge/HubSpot/Salesforce type connector | Jaldi start, per-task cost, lead_id mapping check karo |
| **Apna webhook (Ads OS target)** | Meta app → `leadgen` webhook → backend → Graph API se lead fetch → CRM | Long-term sahi; design neeche |

### Webhook flow (Verified design)

1. User Instant Form submit karta hai.
2. Meta tumhare webhook URL par **halki notification** bhejta hai —
   usmein jawab (PII) **nahi** hote, sirf IDs hote hain:
   `page_id`, `form_id`, `ad_id`, `created_time`, `leadgen_id`. [S17][S19]
3. Backend `X-Hub-Signature-256` verify karta hai (App Secret se
   HMAC-SHA256, raw body par), turant HTTP 200 deta hai. [S17]
4. Backend Graph API `GET /{leadgen_id}` Page access token se call
   karke `field_data` (naam, phone, email, custom jawab) leta hai. [S17][S18]
5. Lead CRM mein `leadgen_id` ko external key bana kar **upsert**
   karo — webhook repeat ho sakta hai, idempotent write zaroori hai. [S18]
6. Safety net: har ghante/raat ko `GET /{form-id}/leads` bulk read
   se backfill, taaki miss hua webhook lead na khoye. [S18]

### Permissions aur gotchas (yahi sabse zyada atakta hai)

- Permissions: `leads_retrieval` (lead padhna), saath mein
  `pages_manage_ads`, `pages_read_engagement` type permissions token
  par chahiye. [S17][S18]
- **Leads Access Manager:** Business Settings → Integrations → Leads
  Access mein CRM app/system user ko explicitly assign karna pad sakta
  hai, warna sahi token par bhi lead empty/permission error aata hai. [S17][S19]
- App ko Page par subscribe karna padta hai
  (`POST /{page-id}/subscribed_apps`), warna notification nahi aayegi. [S18][S19]
- **90-day retention:** Meta lead data Graph API mein 90 din rakhta
  hai. Apne DB mein turant persist karo. [S17][S18]
- Rate limit (lead reads): documented formula
  `200 × 24 × (pichhle 90 din mein Page ke leads)` per 24 hours
  (secondary source — live docs verify). [S18]
- Real-time ping kabhi kabhi kuch minute late aa sakta hai —
  response-time SLA is hisaab se rakho. [S18]

### Conversion Leads — CRM stage wapas Meta ko (quality loop)

- Sirf form-fill par optimize karne se Meta saste/spam lead dhundhta
  hai. Sahi loop: CRM stage (Qualified, Booked, Closed Won) CAPI se
  wapas bhejo, taaki delivery asal buyers par optimize ho. [S17][S20]
- Match key hai **`lead_id`** — wahi 15–17 digit `leadgen_id`, raw
  (unhashed) `user_data.lead_id` mein. Email/phone hashed jaate
  hain, lead_id nahi. Galat lead_id wale events Meta reject karta hai. [S17][S20]
- `action_source = system_generated`, CRM dataset Events Manager
  mein banta hai, stage change kam se kam daily bhejo. [S17][S20]
- Meta guidance (secondary): Conversion Leads goal Instant Form leads
  support karta hai; ~200 leads/month, stage lead ke 28 din ke andar,
  stage conversion rate 1%–40% ke beech ho to system achhe se
  seekhta hai. Chhote local client par yeh volume **MISSING** ho
  sakta hai — tab tak optimization conversation/lead par, quality
  judgement CRM scoring par. [S20]

## 8. WhatsApp Ads — Click-to-WhatsApp (CTWA)

### Setup chain (teeno hisse chahiye)

1. **WhatsApp number** — WhatsApp Business app ya WhatsApp Business
   Platform (API) number, display name approved, quality rating Low
   na ho. [S21]
2. **Page ↔ WhatsApp link** — Ads chalane wali Facebook Page se
   WhatsApp number connected ho; yeh prerequisite hai. [S21][S22]
3. **Ad** — Ads Manager mein objective chuno, ad set mein conversion
   location **Messaging apps / Message destinations → WhatsApp**,
   Page + number select karo, message template (greeting + tappable
   sawal) banao, publish. [S22][S23]

### Objective choice CTWA ke liye

| Objective | Optimize kis par | Kab |
|---|---|---|
| Engagement | Conversations started | Simple start, pehle chats chahiye |
| Leads | Conversations / lead goal (jahan available) | Service enquiry + follow-up call model |
| Sales | Conversations / purchase event (jahan available) | Chat mein order/payment hota hai, purchase event wapas bhej sakte ho |
| Traffic/Awareness | Clicks/reach type goals | CTWA ke liye aam taur par nahi |

[S22][S23][S24] — Leads/Sales ke deeper goals par eligibility rules
hote hain; account mein dikhe tabhi use karo. [S24]

### Paisa aur window

- Do alag cost: **ad cost** (Ads Manager budget, metric: cost per
  messaging conversation started) aur **WhatsApp messaging cost**
  (Platform/API use karte ho to). [S23][S25]
- Ad se aaya user chat kare aur tum 24-hour service window mein
  reply karo to **free entry point window** khulta hai, jo **7 din
  tak** reh sakta hai; us window mein tumhare messages par WhatsApp
  charge nahi lagta (Meta ke apne Business Agent messages exception). [S24][S25]
- Window ke baad India rates lagte hain. Secondary sources Oct 2026
  se marketing ~₹0.8631/message, utility ~₹0.115/message + 18% GST
  batate hain — **launch se pehle Meta pricing page se live verify
  karo**, rate badalte hain. Label: Verified (secondary, date-bound). [S23]
- WhatsApp Business **app** (muft wala) se bhi CTWA ad ban sakta hai,
  lekin team inbox, automation, CRM sync, CAPI stage events ke liye
  **Platform/API** chahiye. Ek number ek hi jagah register hota hai —
  app se API par jaana planning se karo, beech campaign mein nahi.

### Tracking CTWA mein

- Chat ke saath ad ki pehchan aa sakti hai (`ctwa_clid`, ad source
  ID/headline) jab Platform provider use karo — contact par save
  karo taaki kaunsi ad se booking aayi, yeh pata chale. [S21]
- Qualified/booking stage par dataset mein conversion event bhejo
  (CAPI for messaging) taaki Meta chat nahi, customer dhundhe. [S21]
- **Ads OS rule:** Har CTWA chat lead register mein entry, response
  time record, 4-sawal qualification, spam tag. Chat count success
  nahi hai; qualified chat → booking success hai.
- **MISSING:** Jaipur spa/local ke liye cost per conversation aur
  chat→booking rate ka koi verified benchmark nahi. Pehle test
  budget se measure hoga.

## 9. Creative formats aur specs

Meta Ads Guide ke hisaab se 4 core formats: **image, video, carousel,
collection**. Spec placement ke hisaab se badalti hai, format ke
hisaab se akeli nahi. [S26][S27]

| Placement / format | Ratio | Recommended size | File limit |
|---|---|---|---|
| Facebook/Instagram Feed image | 4:5 | 1440 × 1800 px | JPG/PNG, 30 MB tak |
| Feed video | 4:5 (FB) / 9:16 (IG) | 1440 × 1800 / 1080 × 1920 | MP4/MOV/GIF, 4 GB tak |
| Stories / Reels | 9:16 | 1440 × 2560 px | Image 30 MB, video 4 GB tak |
| Carousel | 1:1 (2–10 cards) | Kam se kam 1080 × 1080 px | Per card wahi limits |
| Collection cover | 1.91:1 se 1:1 | Kam se kam 1080 × 1080 px | Instant Experience chahiye |

[S26][S27][S28] — Teen ratio kaam ke hain: **4:5 Feed, 9:16
Stories/Reels, 1:1 carousel/square**. Har creative teeno mein export
karo, warna Advantage+ placements crop karke dikhayega.

- **Safe zone:** 9:16 mein upar-neeche UI (profile, CTA, caption)
  text ko dhak sakta hai. Price/CTA beech ke safe hisse mein rakho.
- **Text length:** Placement ke hisaab se primary text/headline ki
  recommended lambai badalti hai (Reels par sabse kam). Pehli line
  mein hi offer + area + price rakho, kyunki wahi dikhta hai. [S27]
- **Video:** Pehle 2–3 second mein hook, captions hamesha (bina awaaz
  dekhne wale zyada hain), asal jagah/asli log consent ke saath.
  AI image use ho to honest caption — asal client photo ka jhootha
  daava kabhi nahi (Ads OS rule).
- **Carousel local service ke liye:** Card 1 = main offer+price,
  beech cards = services/rooms, last card = location + WhatsApp CTA.
  Har card ka apna headline/link ho sakta hai.
- **Collection:** Catalog/product ke liye hai; local service mein
  aam taur par zaroorat nahi.
- **Creative testing:** Ek ad set mein 3–6 alag angle ke ads rakho
  (price-led, trust/review-led, area-led, problem-led). Ek hi
  creative par pura budget = andha test. Winner ka faisla cost per
  **qualified** lead/booking par, sirf CTR par nahi.
- **Advantage+ creative enhancements** Section 3 ke guardrails se
  check karo — khaaskar AI text, translation, music.

## 10. Reports, columns, attribution, experiments, rules

### Columns — default view kaafi nahi hai

Default columns: campaign name, delivery, budget, results, reach,
impressions, cost per result, amount spent. **Columns → Customize
columns** se apna set banao aur save karo. [S29]

Ads OS standard column set (local lead gen):

| Group | Columns |
|---|---|
| Delivery | Delivery status, budget, amount spent, impressions, reach, frequency |
| Click/chat | Link clicks, CTR (link), CPC (link), messaging conversations started, cost per conversation |
| Lead | Results (leads), cost per result, lead form opens/views jahan available |
| Quality (CRM se join) | Qualified leads, bookings, cost/qualified, cost/booking, revenue — yeh Ads Manager mein nahi, Ads OS report mein ad_id join se aayenge |
| Health | Last significant edit, optimization events (learning check), attribution setting |

- **Breakdowns:** Age/gender, placement, device, region, time.
  Breakdown se pata chalta hai paisa kahan ja raha hai — lekin chhote
  budget par har breakdown par faisla mat lo, sample chhota hota hai.
- **Ads Reporting** (pivot style) bade analysis ke liye hai; roz ka
  kaam Ads Manager table + saved columns se hota hai.

### Attribution — number ke saath window hamesha likho

- Attribution setting ad set level par hai; delivery bhi usi par
  optimize hoti hai. Standard windows (website/in-store):
  **1-day ya 7-day click-through, 1-day view-through, 1-day
  engage-through**. Default naye ad sets par aam taur par
  **7-day click, 1-day view** (kuch sources 1-day engagement bhi
  default batate hain — account screen verify karo). [S30][S31]
- March 2026 change: click-through ab **link click** par ginta hai;
  like/share/save engage-through (1-day) mein gaye; video threshold
  5 second hua. Purani guides isiliye galat ho sakti hain. [S30][S31]
- **Compare attribution settings** (Columns menu) report-only hai —
  delivery nahi badalti. 1-day view / 1-day click / 7-day click /
  28-day click side-by-side dikha sakta hai. [S30]
- Meta last-touch credit deta hai aur conversion **impression ki
  date** par report karta hai, sale ki date par nahi — CRM date se
  mismatch ki ek wajah yahi hai. [S30]
- **Ads OS rule:** Har report par window likho — "CPL ₹X (7-day
  click, 1-day view)". Bina window ka number behes ki jad hai.

### Experiments (A/B test) aur Automated rules

- **A/B test:** Experiments tool / Ads Manager toolbar se; audience
  non-overlapping split hoti hai; ek variable ek baar test karo;
  2–5 versions; schedule 1–30 din, Meta kam se kam 7 din, barabar
  budget, 80%+ estimated power recommend karta hai. Winner = sabse
  kam cost per result; 65%+ confidence ko winning mana jaata hai
  (secondary source). [S32][S33]
- **Creative test:** Ad editor ke andar 2–7 creative copies, test
  budget campaign budget ka ~20% se zyada nahi rakhne ki salah. [S33][S34]
- Haath se ad sets on/off karke "test" karna Meta ke hisaab se true
  experimentation nahi hai — overlapping audience, galat nateeja. [S32]
- **Automated rules:** Condition → action (turn off/on, notify,
  budget/bid adjust). Limit: **250 rules per ad account**, ek rule
  mein ek hi level ke objects, social-issue ads par rules nahi
  chalte. [S34]
- **Ads OS gate:** Automated rule paisa bachane ke liye (spend cap
  alert/pause) theek hai; lekin rule se budget badhana owner approval
  ke bina nahi. Rule bhi ek "change" hai — approval queue mein record.

## 11. Billing — India specific

### Do payment model

| Model | Kaise kaam karta hai | Ads OS ke liye |
|---|---|---|
| **Automatic billing** (card) | Spend payment threshold tak pahunche ya monthly bill date aaye, tab card charge. Threshold successful payments se badhta hai; maximum set kar sakte ho. [S35][S36] | Card fail / RBI e-mandate OTP par ads ruk sakte hain |
| **Available funds** (prepaid) | Pehle paisa add karo (UPI/NetBanking India mein), ads usi balance se kat-te hain, din mein ek baar tak deduction. Balance khatm = ads band. [S35][S36] | **Cap control sabse saaf** — jitna add kiya utna hi max kharch |

- Manual methods (UPI/NetBanking) sirf tab milte hain jab account
  country **India** + currency **INR** ho, aur aam taur par pehle
  setup par chunna padta hai. Account banate waqt country/currency
  galat chuna to baad mein badalna mushkil — naya account banana
  pad sakta hai. [S36][S37]
- Available funds expire nahi hote; added amount aam taur par
  non-refundable hai (law exception). Isliye ek baar mein bada top-up
  mat karo — test budget jitna hi add karo. [S36]
- Card India mein: online transactions enabled, CVV, OTP wala phone.
  American Express India flows mein supported nahi bataya gaya. [S35]
- RBI e-mandate: ₹15,000 se upar automatic card charge par OTP
  approval lag sakta hai, charge fail ho sakta hai. Prepaid is
  jhanjhat se bachata hai. [S38]

### Tax — GST + TDS

- India business country wale ad accounts ko ads Meta ki Indian
  entity bechti hai, billing INR mein, **GST aur TDS dono charge par
  judte hain**. [S35][S37]
- GST rate digital advertising par **18%** bataya jaata hai (Meta ka
  page rate print nahi karta; receipt par asal tax dikhta hai).
  Budget plan mein spend + 18% GST hamesha jodo. [S37][S39]
- **GSTIN** add karna optional hai, lekin GST-registered business ko
  input tax credit chahiye to Payment settings → Business info mein
  15-character GSTIN (main state/HQ ka) pehle din se daalo; admin
  access chahiye. Baad ke invoices par purana GSTIN nahi judta. [S35][S37]
- **TDS:** Current rate 2% bataya gaya hai; Meta jo charge karta hai
  usmein TDS shamil hota hai, lekin government ko TDS jama karna
  advertiser ki zimmedari hai. TAN har ad account mein add karo;
  TDS certificate dene par refund **ad credit** mein milta hai, cash
  nahi; financial year ke certificates agle 31 October tak. [S35][S37]
- Yeh tax salah nahi hai — CA se confirm karo. Ads OS billing/invoice
  module mein nahi hai (user ne hataya tha), lekin budget guard ko
  GST-juda kharch samajhna chahiye.

### Safety limits

- **Account spending limit:** Poore account par cap — galti/hack se
  card drain rokta hai. [S38]
- **Daily spending cap** account level par bhi ho sakta hai; ads
  achanak pause hon to pehle yahi check karo. [S36]
- Daily budget 75% overspend (Section 5) + GST + threshold billing —
  teeno milkar "budget se zyada bill" ka ehsaas dete hain. Report
  mein Amount spent (Ads Manager) aur asal charge (Billing &
  payments) alag-alag dikhao. [S37]

## 12. Business Manager = Business Portfolio — access/permissions

Meta ne Business Manager ko **business portfolio** naam diya hai;
assets (Page, Instagram, ad account, dataset/Pixel, catalog, WhatsApp
account) aur log usi ke andar rehte hain. Settings Meta Business
Suite mein milti hai. [S40][S41]

### Do layer access

| Layer | Levels |
|---|---|
| **Portfolio access** | **Full access** (purana full control/admin): sab kuch, log add/remove, portfolio delete tak. **Basic access** (purana employee, default): sirf assigned assets. **Apps and integrations** (purana developer): CAPI setup, apps edit, access tokens. **Finance access** (add-on): invoices/spend/payment view ya manage. [S40][S41] |
| **Asset access** | Har asset alag assign hota hai, full ya partial (task-based). Ad account par: **Manage campaigns** (ads banao/edit karo, reports dekho), **View performance** (sirf dekho), **Manage ad accounts** (full — settings, finance, permissions sab). [S40] |

### Logon ke type

- **People:** Apne Facebook login wale individuals (staff/freelancer).
  Invite email se jaata hai, accept karna padta hai. Temporary access
  3–75 din ke liye bhi mil sakta hai, phir auto-revoke. [S41][S42]
- **Partners:** Doosri business (agency) apne portfolio ID se judi
  jaati hai; sirf chune hue assets share hote hain. Agency ko People
  mein ghusana galat tareeka hai — Partner sahi hai. [S40][S42]
- **System users:** Software/server ki identity API calls ke liye
  (Section 14). Insaan nahi hai. [S41]

### Ads OS access rules

- Client portfolio ka **owner client khud** rahe; agency Partner
  access le. Client ka asset agency portfolio mein "own" kabhi mat
  karo — rishta toote to client apna Page/data kho deta hai.
- Ads chalane wale ko **Manage campaigns** kaafi hai. Manage ad
  accounts (payment + permissions) sirf 1–2 bharosemand logon ko. [S40]
- Kam se kam **2 full-access log** rakho (ek ka account band ho to
  doosra bacha le), lekin full access baant-te mat phiro.
- Page + ad account dono par permission chahiye ads chalane ke liye;
  dataset par alag permission lagti hai (view/manage events). [S41]
- Password kabhi share nahi. Access invite se do, kaam khatm par
  People/Partners se remove karo — removal ka record approval log mein.
- 2-step verification har admin par on; recovery email/phone updated.

## 13. Policy review — rejection, restriction, appeal

### Review kaise hota hai

- Har naya/edited ad Advertising Standards par check hota hai —
  zyadatar automated, kuch cases mein human. Check hota hai: image/
  video/thumbnail, primary text/headline, targeting, destination
  (landing page/form), special ad category, advertiser permissions. [S43][S44]
- Zyadatar ads **24 ghante** ke andar review ho jaate hain (Meta
  statement via secondary). Edit karne se review restart ho sakta
  hai — review mein atke ad ko baar-baar edit mat karo. [S43][S44]

### Teen alag problems, teen alag ilaaj

| Status | Matlab | Kahan fix |
|---|---|---|
| **Rejected** (ek ad) | Us ad ki copy/image/landing page policy toodti hai; baaki ads chalte hain | Ad edit karke resubmit, ya galti lage to Request review |
| **Ad account restricted/disabled** | Account-level faisla; saare ads band. Baar-baar rejection, payment problem, ajeeb login activity wajah ho sakti hai | Business Support Home (purana Account Quality) mein appeal |
| **In review** | Faisla baki hai | Wait karo, edit mat karo |

[S43][S44][S45]

### Local service ko sabse zyada lagne wale rejection

- **Personal attributes:** Ad padhne wale ke baare mein kuch kehna/
  ishara karna mana hai — umar, health, weight, skin, religion,
  paisa, relationship. "Hair fall se pareshan?" reject; "Hair-care
  range, Indian hair ke liye" safer. Product ki baat karo, padhne
  wale ki condition ki nahi. [S43][S45]
- **Before/after + unrealistic outcomes:** Weight/skin/hair
  transformation photos, "guaranteed", "100% cure", "10 din mein
  10 kg" — reject. Product, routine, asal review dikhao. [S43][S45]
- **Misleading claims / fake discount:** Jhootha MRP, fake scarcity,
  coded copy — Ads OS mein pehle se banned hai; Meta par bhi risk hai.
- **Non-functional landing page:** Page khule nahi, galat jagah
  jaaye, ya ad se match na kare to reject.
- **Circumventing review:** Wahi rejected ad baar-baar upload karna,
  doosra ad account bana kar wahi chalana, approval ke baad landing
  page badalna — account restriction ka sabse tez raasta. [S45]

### Appeal ka sahi tareeka

1. Business Support Home mein exact policy naam padho — guess mat karo.
2. Ad sach mein policy toodta hai to **edit** karo; publish par
   dobara review apne aap hoga.
3. Galti lagti hai to **Request review** ek baar karo; Meta 48 ghante
   mein faisle ka aim batata hai (secondary), re-review mein human
   zyada hota hai. Appeal safal ho to violation count nahi hota;
   edit/delete karne se purana violation record se nahi hat-ta. [S44]
4. Account restricted ho to pehle saare violating ads pause/delete,
   outstanding payment clear, phir chhota saaf appeal: kaun ho,
   business kya hai, website link, kya fix kiya. [S46]
5. Severe/repeated violation par ad account, Page ya business
   portfolio restrict ho sakta hai. Business Support Home hafte mein
   ek baar check karo — warning restriction se pehle dikhti hai. [S43][S46]

### Special Ad Categories

- 4 categories: **Housing, Employment, Financial products and
  services** (purana Credit, Jan 2025 se naya naam), aur **Social
  issues/elections/politics**. [S47][S48]
- Pehli teen ki targeting restrictions (age 18–65+ fixed, gender
  nahi, bada location radius, no exclusion/lookalike, limited
  interests) US-based ya US/Canada/listed Europe target karne par
  lagti hain. India-only advertiser par Meta docs ke hisaab se yeh
  restrictions forced nahi hain — opt in/out milta hai. Screen
  declare karne ko kahe to declare karo; imaandari se jawab do. [S47][S48]
- Social issues/politics India mein bhi authorization + "Paid for
  by" disclaimer maangta hai. [S47]
- India ke alag rules: securities/investment ads par SEBI-based
  verification; gambling/online money games par pabandi. Meta
  approval Indian law compliance ki guarantee nahi hai. [S47][S48]
- Spa/clinic/dentist type local service aam taur par special category
  mein nahi aata, lekin health claims wali policy (upar) poori lagti hai.

## 14. Backend / API — Marketing API, app review, tokens, webhooks, quotas

### Marketing API kya hai

- Code se campaign/ad set/ad creative/ad banana-edit karna, audiences
  manage karna, insights (reports) padhna — bina Ads Manager khole.
  Graph API ke upar chalta hai; har call access token maangti hai. [S49][S50]
- Zaroorat: Meta developer account, Meta app (App Dashboard) jismein
  Marketing API product/use case juda ho, ad account par access,
  sahi permission wala token. [S49][S51]

### Permissions — do alag seedhiyan (confuse mat hona)

**Seedhi 1: Permission access level** [S49][S50][S51]

| Permission | Kaam |
|---|---|
| `ads_read` | Reports padhna (read-only) |
| `ads_management` | Ads padhna + manage karna (campaign banana, edit, metrics) |
| `business_management` | Business assets/permissions manage |
| `leads_retrieval` + Page permissions | Lead Ads ke jawab padhna (Section 7) |

- **Standard access:** Apne khud ke ad accounts ke liye kaafi;
  business apps ko aam taur par automatic milta hai. Sirf app-role
  wale log (Admin/Developer/Tester) hi in permissions se jud sakte hain.
- **Advanced access:** Doosron (clients) ke accounts manage karne ke
  liye; har permission ke liye **App Review** + **Business
  Verification** zaroori hai.

**Seedhi 2: Marketing API Access Tier (rate limit tier)** [S49][S50][S51]

| | Limited Access (default, purana Standard) | Full Access (purana Advanced) |
|---|---|---|
| Kaise mile | Marketing API product jodte hi automatic | Qualify karke +Upgrade, App Review ke saath |
| Shart | — | Pichhle 15 din mein **500+ Marketing API calls**, pichhli 500 calls mein error rate **15% se kam** (pehle 1,500 tha, May 2026 mein ghata) |
| Rate limit | Heavy — sirf development ke liye | Light — production ke liye |
| System users | 1 + 1 admin system user | 10 + 1 admin system user |
| Business Manager/Catalog API | Limited | Sab |

- Dono seedhiyan alag hain: permission Advanced hona aur tier Full
  hona ek baat nahi hai. [S50]

### Access tokens — kaun sa kab

| Token | Umar | Kab |
|---|---|---|
| Short-lived user token | ~1–2 ghante | Graph API Explorer mein haath se test |
| Long-lived user token | ~60 din | App insaan ki taraf se kaam kare |
| **System user token** | **Expire nahi hota** (non-expiring option) | **Server/scheduler/automation — Ads OS ka default** |

[S50][S51] — System user business portfolio mein banta hai
(Settings → Users → System users), assets assign hote hain, phir
token generate hota hai. Kami: action kisi insaan se tie nahi hota —
isliye Ads OS approval log mein "kisne approve kiya" alag se record
karo. Token secret hai: env/secret store mein, repo/chat/log mein
kabhi nahi; leak ho to turant revoke + naya banao.

### Webhooks — general pattern

- Webhook = Meta tumhare HTTPS URL par POST bhejta hai jab kuch
  hota hai. Setup do hisso mein: [S52][S53]
  1. **Verification handshake:** Meta GET bhejta hai
     `hub.mode=subscribe`, `hub.verify_token`, `hub.challenge` ke
     saath. Token match ho to `hub.challenge` wapas bhejo (200),
     warna 403. Valid TLS certificate zaroori, self-signed nahi chalega.
  2. **Event notification:** POST JSON + `X-Hub-Signature-256`
     header (`sha256=` + App Secret se HMAC-SHA256, **raw body**
     par — parse karke dobara serialize ki body match nahi karegi).
- Subscription (object, field) jodi se hoti hai — Lead Ads ke liye
  object `page`, field `leadgen`. Phir har Page ko app se subscribe
  karo (`POST /{page-id}/subscribed_apps`, Page token ke saath). [S52][S53]
- App **Live mode** mein ho tabhi asal traffic aata hai; Development
  mode mein sirf test notifications. [S52]
- Backend rules: signature verify → raw payload save → turant 200 →
  kaam queue mein async → idempotent processing (ek event do baar
  aaye to do lead na bane) → fail ho to retry/backfill (Section 7).
  Webhook miss hona normal hai, isliye scheduled bulk-read safety
  net hamesha rakho.

### Quotas / rate limits (Verified numbers, Meta docs via sources)

- Limits per **ad account** lagte hain, sirf per app nahi; active ads
  zyada to quota zyada. Business Use Case (BUC) pools alag-alag
  hain, rolling 1-hour window. [S49][S50]
- Ad account score cap: Limited par **60** (read = 1 point, write =
  3 points), phir 300 second block; Full par **9,000**, phir 60
  second block. [S49]
- Hourly insights quota per ad account: Limited **600 + 400/active
  ad**; Full **190,000 + 400/active ad** (error se pehle ke numbers). [S49][S50]
- `ads_management` pool: Full par ~100,000 calls/hour, Limited par
  ~300, plus 40/active ad (secondary). `custom_audience` pool alag,
  cap 700,000 bataya gaya. [S50]
- **Ads OS ke liye matlab:** Ek client, roz kuch report pulls +
  lead webhooks — Limited tier bhi shuruaat mein kaafi pad sakta
  hai, lekin Meta use "development only" kehta hai. Production
  reporting se pehle 500-call shart poori karke Full Access lo.
  Har API response ke rate-limit headers padho, 429 par ruk jao,
  backoff ke saath retry — zor se retry karna quota aur kharab karta hai.

### API se campaign banane ka safe flow (Ads OS gate ke saath)

1. Dry run: poora payload (campaign/ad set/ad) file mein banao,
   owner ko dikhao, approval lo.
2. Sab kuch **PAUSED** status mein banao. Live karna alag approval hai.
3. Banane ke baad IDs save karo (campaign_id, adset_id, ad_id) —
   CRM lead join aur report isi se hoga.
4. Verify: Ads Manager mein khol kar dekho jo bana wahi hai jo
   approve hua tha (budget, location, objective, creative).
5. Rollback ready: pause/delete ka raasta pehle se likha ho.
6. API version pin karo; Meta versions expire hote hain — changelog
   check karna weekly routine mein rakho. Exact current version
   launch time par docs se verify karo (**MISSING** yahan jaan-boojh
   kar — purana version number likhna galat hoga).

## 15. Ads OS build plan — Meta integration phases

| Phase | Kya bane | Gate / shart |
|---|---|---|
| **0. Manual (abhi)** | Ads Manager haath se, spend/lead haath se backend mein entry, report_generator se report | Owner approval, budget cap, policy checklist |
| **1. Read-only API** | Meta app + system user token (`ads_read`), roz insights pull → spend table, column set Section 10 wala | Standard access kaafi (apna/client-granted account); token secret store mein |
| **2. Lead webhook** | `leadgen` webhook endpoint, signature verify, lead fetch, upsert + scoring, response-time record | Leads Access assignment, Page subscription, 90-day persist rule, backfill job |
| **3. Quality loop** | CRM stage → CAPI events (`lead_id` ke saath), dataset, EMQ/data-quality check | Consent + hashing sahi ho; stage definitions frozen hon |
| **4. CTWA tracking** | WhatsApp Platform provider, `ctwa_clid`/ad_id contact par save, qualified/booking event wapas | Number migration planning; quality rating check |
| **5. Write API** | Paused campaign banana API se, automated-rule jaisi guardrails backend se | Advanced access + Business Verification (clients ke liye), Full Access tier, dry-run→approval→verify→rollback |

### Data model mein Meta fields (backend ke liye)

- `leads`: `source` (meta_lead_form / ctwa / call / walkin),
  `meta_leadgen_id` (unique), `meta_ad_id`, `meta_form_id`,
  `ctwa_clid`, `first_response_at`, `stage`, `stage_changed_at`.
- `spend`: `platform` (google/meta), `campaign_id`, `adset_id`,
  `ad_id`, `date`, `impressions`, `clicks`, `conversations`,
  `leads`, `amount_spent`, `attribution_window`.
- `approvals`: har Meta change (budget, pause, creative, rule)
  propose → approve → execute → verify, system-user action ke saath
  approver ka naam alag se.
- Secrets: app secret, system user token, verify token — sirf env/
  secret store, kabhi repo nahi (README core rule 8).

## 16. Benchmarks — label ke saath (sach table)

### Verified (Meta docs, secondary sources se check kiya gaya)

| Number | Baat |
|---|---|
| 6 objectives | Awareness, Traffic, Engagement, Leads, App promotion, Sales |
| ~50 events/week/ad set | Learning phase exit ka aam threshold |
| Daily budget +75% tak ek din, week mein 7× cap | Budget pacing rule |
| Lookalike seed 100 minimum, 1,000–5,000 recommended | Audience rule |
| Custom audience 500/ad account (Help Center) | Account limit |
| Lead data 90 din | Graph API retention |
| Dedup window 48 ghante, same event name + event ID | Pixel/CAPI rule |
| EMQ target 6.0+/10; offline quality 8–10 high | Data quality |
| CTWA free entry window 7 din tak | WhatsApp messaging |
| GST 18% + TDS 2% (India, receipt par verify) | Billing |
| Full Access: 500 calls/15 din, error <15% | API tier shart |
| Limited score cap 60 / Full 9,000; insights 600 vs 190,000 + 400/active ad per hour | API quotas |
| Automated rules 250/ad account | Account limit |
| A/B test 1–30 din, 7+ din recommended, 80% power | Experiment guidance |
| Creative 4:5 1440×1800, 9:16 1440×2560, 1:1 1080×1080+, carousel 2–10 cards | Ad specs |
| Review zyadatar 24 ghante; appeal faisla aim 48 ghante | Policy process |

### Assumption (planning guess — apne data se badlega)

| Number | Baat |
|---|---|
| ₹300–500/day | Meta test budget shuruaat (docs/benchmarks.md se) |
| ₹300/customer saving target | Allowable CPA ki neev; asal margin NOT VERIFIED |
| 3–6 ads/ad set, 1–3 ad sets/campaign | Structure convention |
| Interest = suggestion, location/exclusion = hard | Local targeting approach |
| Advantage+ performance uplift | Meta ke apne tests; apna data aane tak assumption |

### MISSING (koi verified number nahi — pehle 30 din measure hoga)

- Jaipur local service ke liye Meta CPM / CPC / CTR.
- Cost per WhatsApp conversation (CTWA) aur chat→booking rate.
- Cost per Instant Form lead aur lead→qualified→booking rate.
- Creative winner benchmark (kaunsa angle/format jeet-ta hai).
- Frequency cap jo local audience mein sahi hai.
- Client ka live account status: portfolio ownership, dataset/Pixel,
  EMQ, payment method, account quality warnings — sab live check baki.
- Current Marketing API version aur uski expiry (launch time verify).

## 17. Risk list — Meta par paisa/barbaadi kahan hoti hai

1. **Galat objective** — saste clicks, zero booking. Objective
   business outcome se bandho.
2. **Location control loose** — Advantage+ audience sheher ke bahar
   paisa kharch kare. Location hard, "reach more" off.
3. **AI creative text** — price/promise badal jaaye. Enhancements
   ek-ek check, price wale ad par text generation off.
4. **Learning limited** — bahut ad sets, kam budget, rare event.
   Consolidate karo, event frequent rakho shuruaat mein.
5. **Spam lead optimization** — form-fill par optimize = spam.
   Qualifying sawal + CRM scoring + stage wapas bhejo.
6. **Lead kho jana** — webhook miss, 90 din baad data gayab.
   Persist turant + backfill job.
7. **Access kho jana** — ek hi admin, agency ke portfolio mein asset.
   Client owner, 2 full-access, Partner access.
8. **Policy restriction** — personal attributes, before/after, fake
   discount, repeat upload. Checklist launch gate mein.
9. **Bill surprise** — 75% overspend + GST + threshold. Prepaid
   funds + account spending limit + budget guard.
10. **Token leak** — system user token expire nahi hota; leak =
    permanent darwaza. Secret store, rotation plan, least permission
    (`ads_read` pehle, `ads_management` jab zaroorat ho).

## Sources

Secondary guides jo Meta Business Help Center / Meta for Developers
docs check karke likhe gaye hain; access date 30 Dec 2026. Launch se
pehle har setting live Ads Manager / official docs mein dobara verify
karo — naam aur screens badalte rehte hain.

- [S1] https://www.leadbu.com/en/blog/meta-reklamlari/meta-ads-manager
- [S2] https://webworks101.ee/en/blog/how-to-use-meta-ads-manager/
- [S3] https://y10.ai/blog/meta-advantage-plus-local-business/
- [S4] https://serptale.com/advantage-plus-campaigns/
- [S5] https://blog.adaptivemarketers.com/facebook-custom-audience.html
- [S6] https://powerads.group/hub/meta-custom-lookalike-audiences-guide/
- [S7] https://yusufaslann.com/en/blog/meta-lookalike-audiences/
- [S8] https://www.thebeyondhorizon.com/blog/meta-ads-cost-in-india
- [S9] https://www.mockingbirdhouse.com/learning/campaign-structure/what-is-the-learning-phase
- [S10] https://ads.expert/guides/meta-learning-phase
- [S11] https://kitetrack.io/blog/meta-events-manager
- [S12] https://adsap.ai/blog/meta-events-manager
- [S13] https://growthbees.in/blog/meta-pixel-conversions-api-explained/
- [S14] https://adslytics.io/blog/event-deduplication-in-facebook-capi-eventid-done-right
- [S15] https://megastonegrowth.com/guides/meta-conversions-api
- [S16] https://www.saashero.net/strategy/track-offline-conversions-meta-ads/
- [S17] https://plainrouter.com/library/meta-lead-ads-api
- [S18] https://www.tryadeli.com/blog/facebook-lead-ads-api
- [S19] https://shahriarkabir.vercel.app/blog/meta/facebook-lead-ads-crm
- [S20] https://tofuads.com/resources/send-crm-lead-stages-to-meta-conversions-api
- [S21] https://broadchat.in/guides/click-to-whatsapp-ads-setup-india
- [S22] https://getsetsales.in/blog/click-to-whatsapp-ads
- [S23] https://www.growbro.ai/blog/click-to-whatsapp-ads
- [S24] http://www.thepromoters.in/blog/click-to-whatsapp-ads
- [S25] https://wa.startcloudops.in/blog/a-beginners-guide-to-setting-up-whatsapp-click-to-chat-ads
- [S26] https://foryoucreative.com/blog/meta-ad-specs
- [S27] https://mastratos.com/en/resources/meta-ad-formats-explained/
- [S28] https://www.xmamedia.ai/blog/meta-ads-creative-size-guide
- [S29] https://converted.com:443/how-to/meta-ads-dashboard
- [S30] https://theautomate.ai/blog/meta-ads-attribution-settings/
- [S31] https://blog.filterroas.in/meta-ads-attribution-window/
- [S32] https://powerads.group/hub/meta-ab-testing-experiments-guide/
- [S33] https://useadstudio.com/blog/how-to-run-an-ab-test-on-meta-ads
- [S34] https://adsguru.co/blog/how-to-automate-facebook-ad-creative-testing-step-by-step/
- [S35] https://www.meteoriconsulting.com/blog/meta-ads-billing-india-gst-tds-failed-payments
- [S36] https://simplyads.in/blog/pay-for-meta-ads-india-upi-cards-netbanking-gst/
- [S37] https://www.thebeyondhorizon.com/blog/meta-ads-cost-in-india
- [S38] https://ibact.digital/facebook-ads-payment-failed-india/
- [S39] https://powerads.group/hub/meta-agency-ad-accounts-india/
- [S40] https://theautomate.ai/blog/give-access-to-facebook-ad-account/
- [S41] https://powerads.group/hub/business-manager-roles-permissions/
- [S42] https://blog.adaptivemarketers.com/add-someone-to-facebook-ads-manager.html
- [S43] https://fixflydigital.com/why-meta-ads-rejected-how-to-fix/
- [S44] https://www.only9.co.uk/why-was-my-facebook-ad-rejected-how-to-appeal.html
- [S45] https://www.lentlosites.com/help/meta-ad-rejected
- [S46] https://evotarget.com/en/guides/blocked-meta/
- [S47] https://www.buzzlab.in/post/special-ad-category-facebook
- [S48] https://theautomate.ai/blog/meta-ads-special-ad-category/
- [S49] https://tofuads.com/resources/meta-marketing-api-access-own-ad-accounts
- [S50] https://www.apogee.ad/en/blog/meta-ads-api/
- [S51] https://superclerk.com/meta-ads-api/access/
- [S52] https://hookdeck.com/webhooks/platforms/guide-to-facebook-webhooks-features-and-best-practices
- [S53] https://postgate.studio/blog/facebook-webhooks

*Note: S8 aur S37 ek hi source hai (billing + budget dono ke liye use hua).*
