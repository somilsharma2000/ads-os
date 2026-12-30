# Google Ads Manager — Deep Research / Audit (Team A)

> Date: 30 Dec 2026. Language: simple Hinglish + technical terms.
> Scope: Google Ads Manager (UI) ke har feature area + backend Google Ads API.
> Yeh live client account ka audit NAHI hai — koi account login/access is task mein
> use nahi hua. Live account numbers = **MISSING**.
> Label rule: **Verified** = official Google source se check. **Assumption** =
> secondary source / hamari working rule, Google rule nahi. **MISSING** = data nahi,
> invent nahi karna.

## 0. Sabse bada sach pehle (verdict)

- **Verified:** Google Ads ab sirf "campaign banana" nahi hai. System 5 hisso mein
  hai: (1) Campaign + targeting, (2) Bidding + budget, (3) Conversion tracking,
  (4) Reports/diagnostics, (5) Policy + access + billing. Ek hissa galat = paisa waste.
- **Verified — bada badlav:** Developer token **9 Sep 2026 ko sunset** ho gaya.
  API access ab Google Cloud project par hai, MCC API Center par nahi. Token header
  bhejo to ignore hota hai. Hamare `docs/roadmap.md` mein "developer-token
  application" purana hai — coordinator use update kare. [S1]
- **Verified:** Campaign types ghate hain — Search, Performance Max (PMax),
  Demand Gen, Display (Demand Gen mein ja raha), Video, Shopping, App. Smart
  Shopping/Local pehle hi PMax mein gaye, Discovery/Video-action Demand Gen mein. [S2]
- **Assumption (hamara OS rule):** Local service (spa/dentist) ke liye pehle Search,
  phir data aane par PMax/Demand Gen test. Yeh Google rule nahi, paisa-bachao rule hai.
- **MISSING:** Jaipur CPC, search volume, call→booking rate, asal margin — bina
  Keyword Planner (sahi location) + 30 din live data ke koi number pakka nahi.

---

## 1. Account structure — teen layer

- **Verified:** Account → Campaign → Ad group. Budget, location, language, network,
  schedule campaign level par; keywords + ads ad group level par. PMax mein ad group
  ki jagah **asset group** hota hai. [S3]
- **Verified limits:** 10,000 campaigns/account, 20,000 ad groups/campaign,
  20,000 targeting items/ad group, 5 million targeting items/account,
  100 PMax campaigns/account, 3 enabled RSA/ad group, 10,000 negative
  keywords/campaign, negative list 20/account × 5,000/list. Paused bhi count hote hain. [S4]
- **OS mirror:** Ek client = ek account/register. Structure chhota rakho — limit
  hamari problem nahi, zyada tukde (fragmentation) Smart Bidding ko data kam deta hai.
  **Assumption:** consolidation Google ki guidance hai, hard rule nahi.

## 2. Campaign types — kaun kab

| Type | Kahan dikhta hai | Kya dena padta hai | Control | OS use |
|---|---|---|---|---|
| Search | Google Search (+ search partners optional) | Keywords + RSA | Sabse zyada | **Phase 1 main** |
| Performance Max | Search, YouTube, Display, Discover, Gmail, Maps — sab | Asset groups, conversion goal, audience signals | Kam; signals hint hain, fence nahi | Data ke baad test |
| Demand Gen | YouTube/Shorts, Discover, Gmail, Maps, Display Network | Image/video/carousel | Audience + creative | Phase 2/3 |
| Display | Websites/apps (GDN) | Responsive display ads | Audience/placement | Demand Gen mein migrate ho raha |
| Video | YouTube + video partners | YouTube video | Subtype/reach | Awareness only |
| Shopping | Search + Shopping tab | Merchant Center feed | Product feed | Retail only, local service nahi |
| App | Search, Play, YouTube, Display, Discover | App + assets | Kam | Hamare liye nahi |
| Smart (Smart Mode) | Mixed, simplified UI | Business info | Bahut kam | **Avoid** — Expert mode rakho |

- **Verified:** Upar wali list + Display→Demand Gen migration (June 2026 se tool),
  Video-action→Demand Gen (Apr 2025 se naye band), call ads Feb 2026 se naye band,
  Feb 2027 se purane bhi band — call asset use karo. [S2][S5]
- **Verified:** **AI Max** alag campaign type nahi — Search ke andar setting hai:
  search-term matching (keyword se aage), text customization, final URL expansion.
  On karne se control kam, reach zyada. [S2]
- **Gate:** AI Max / broad / PMax tabhi jab conversion tracking sahi + negatives ready.
  Warna paisa galat search par jayega. (Assumption — hamara safety rule.)

## 3. Campaign settings jo OS ko mirror karne hain

- **Objective/goal:** Sales, Leads, Website traffic, Local store visits, Awareness.
  Goal se campaign type + bidding options badalte hain. **Verified** [S2]
- **Networks:** Google Search, search partners, Display Network (Search campaign
  mein optional). Partners/Display alag report mein dekho, mix mat karo.
- **Location targeting:** Radius / city / pin + **Presence** ("in or regularly in")
  vs Presence-or-interest. Local service = Presence, warna bahar ke click aayenge.
  Excluded locations bhi set karo. Location limit ~10,500/campaign. [S4]
- **Language, ad schedule (dayparting), start/end date, device bid adjustment**
  (Smart Bidding mein device adjustment zyadatar kaam nahi karta — signal banta hai).
- **URL options:** tracking template, final URL suffix (UTM), custom parameters.
- **Conversion goal per campaign:** account-default ya campaign-specific goal.
  Galat goal = bidding galat cheez seekhega.
- **Experiments / drafts:** Draft → experiment (traffic split) → apply. Bada change
  seedha live par nahi, experiment se test. Draft limit 25. [S4]

## 4. Keywords, match types, negatives

- **Verified:** Teen match type, sab **meaning/intent** par chalte hain, exact words
  par nahi: **Exact** `[spa in jaipur]` = same meaning/intent; **Phrase**
  `"spa in jaipur"` = meaning include, zyada specific form; **Broad** `spa in jaipur`
  = related searches, kuch bina direct meaning ke bhi. Broad default hai — bina
  symbol likha to broad ban gaya, yahi sabse aam galti hai. [S6]
- **Verified:** Broader narrower ko cover karta hai (broad ⊃ phrase ⊃ exact).
  Exact keyword PMax se priority leta hai; phrase/broad PMax search themes ke saath
  Ad Rank se compete karte hain. [S6]
- **Verified:** Close variants (spelling, singular/plural, same-meaning rewrite)
  sab match type mein aate hain, opt-out nahi hai.
- **Verified negatives:** Negative broad/phrase/exact alag behave karte hain —
  **close variant match nahi karte**. Plural/synonym alag se add karna padega.
  Negative broad = saare words kisi order mein ho to block; phrase = same order;
  exact = sirf wahi search. [S7]
- **Negative levels:** Account-level list (Search/PMax/Shopping/App sab par),
  shared negative list, campaign level, ad group level. Account-level limit
  1,000 (secondary source — **Assumption**, live UI mein verify karo). [S6]
- **Search terms report:** Asal search jo ad laayi. Keyword ≠ search term.
  Weekly review = naye keyword + naye negative ka source. Yeh OS ki core habit hai.
- **Keyword status:** Eligible, low search volume, below first page bid, limited by
  budget, disapproved. Quality Score 1–10 + 3 component (expected CTR, ad relevance,
  landing page experience) — displayed QS auction ka direct input nahi, diagnostic hai. [S8]
- **OS gate (existing):** Day-1 negatives, 4-gate negative check
  (`skills/negative-gates`), broad tabhi jab Smart Bidding + tracking ready.

## 5. Audiences (segments)

- **Verified types:** Affinity (interest/habit), In-market (purchase intent),
  Detailed demographics, Life events, Custom segments (keywords/URLs/apps se bane —
  Search mein nahi), **Your data** (website/app visitors = purana remarketing,
  Customer Match = CRM list, Google-engaged), Lookalike (sirf Demand Gen). [S9]
- **Verified:** Similar audiences 2023 mein retired. Unka kaam ab optimized
  targeting / audience expansion / PMax signals / lookalike karta hai. [S9]
- **Targeting vs Observation:** Targeting = sirf usi audience ko dikhao (reach band).
  Observation = reach band nahi, sirf report + bid signal. Search mein Google
  Observation recommend karta hai. [S9]
- **PMax audience signals:** Hint hai, hard targeting nahi. Customer Match sabse
  strong signal mana jata hai (secondary — Assumption).
- **Customer Match policy:** Sirf apna first-party data, consent ke saath. Sensitive
  category (health) mein advertiser-curated audience (Customer Match, your-data,
  lookalike, expansion) band ho sakta hai — Section 13 dekho. [S10]
- **OS mirror:** Phase 1 mein audience sirf Observation mein lagao (data jama karo),
  targeting band mat karo. List size minimum live UI mein check karo — **MISSING**
  (category/account par depend karta hai, yahan number invent nahi).

## 6. Ads aur Assets (purane "extensions")

- **Verified RSA (Responsive Search Ad):** 3–15 headlines (30 char), 2–4 descriptions
  (90 char), 2 display path (15 char). Pinning se position fix hota hai par
  combination kam hote hain. Ad Strength diagnostic hai, performance guarantee nahi. [S5]
- **Verified asset types:** Sitelinks (25 char, kam se kam 2 tabhi dikhe, 6 desktop/
  8 mobile tak), Callouts (25 char), Structured snippets (13 fixed header, 3–10
  values), Call (verified number, schedule set karo jab staff jawab de), Location
  (GBP se aata hai), Price (3–8 items), Promotion (asli offer only), Image
  (1:1 zaroori, 1.91:1 recommended), Business name/logo (advertiser verification
  chahiye), Lead form (privacy policy zaroori), App, Text disclaimer. [S5][S11]
- **Verified:** Asset add karna free hai; click ka paisa headline click jaisa;
  ek impression par max 2 billable clicks. Asset dikhega hi — guarantee nahi,
  Ad Rank + prediction par hai. [S11]
- **Levels:** Account / campaign / ad group. Sitelinks levels se combine hote hain;
  callout/snippet/call/promotion mein sabse specific level jeet-ta hai. [S11]
- **Automated assets + text customization:** Google khud asset bana sakta hai —
  OS mein OFF rakho ya weekly check karo, warna galat price/claim ja sakta hai.
- **OS gate:** Price asset mein sirf asli price, fake MRP/discount kabhi nahi.
  Call asset ka number = locked client number, website par bhi wahi dikhe.

## 7. Bidding strategies + budget

| Strategy | Goal | Kab | Note |
|---|---|---|---|
| Manual CPC | Apna bid har keyword | Tracking nahi / bahut kam data | eCPC Mar 2025 se band |
| Maximize clicks | Zyada click budget mein | Naya, conversion data nahi | Max CPC cap zaroor lagao |
| Maximize conversions | Zyada conversion budget mein | Tracking sahi, volume kam | Smart Bidding |
| Target CPA (tCPA) | Conversion ek average cost par | Cost/lead pata ho | Kuch conversion mehenga, kuch sasta — average target |
| Maximize conversion value | Zyada value budget mein | Har conversion ki value alag | Value bhejna zaroori |
| Target ROAS (tROAS) | Return ek ratio par | Margin pata, value data ho | Search/Shopping mein 15+ conv/30 din chahiye (secondary) |
| Target impression share | Top position ka share | Brand protection | Max CPC cap ke saath |
| Portfolio strategy | Kai campaign ek strategy | Shared goal | PMax par nahi |

- **Verified:** Pehle chaar Smart Bidding hain, conversion tracking maangte hain.
  June 2026 se "Maximize conversions with tCPA" ka naam sirf "Target CPA" hua —
  sirf label badla. [S12]
- **Verified learning:** Nayi/reactivated strategy ya bada goal change = "Learning"
  status, 7 din tak label; asal settle 1–2 conversion cycles. Budget/target/ad
  change se learning trigger nahi hota. [S12]
- **Assumption (industry rule, Google hard rule nahi):** ~30 conversion/30 din ke
  baad tCPA judge karo; target last-30-day average CPA ke paas se shuru karo;
  target 10–20% step mein badlo, ek time par ek major change.
- **Verified budget:** Average daily budget hai, hard daily cap nahi. Ek din
  **2× tak** spend ho sakta hai (overdelivery), mahine mein **30.4×** se zyada
  bill nahi hota. Monthly budget = daily × 30.4. [S13]
- **Verified:** Shared budget (kai campaign, ek budget — Search/Shopping/Display/
  Video), campaign total budget (fixed period), account budget (billing level cap).
  Shared budget experiment/campaign-group ke saath nahi chalta. [S13]
- **OS mirror (critical):** Client cap ₹5,000/day hai to daily budget cap se neeche
  rakho, kyunki Google 2× tak ja sakta hai. Budget guard tool isi liye hai.
  Budget pacing report + "limited by budget" status daily dekho.

## 8. Conversions + tracking (sabse important hissa)

- **Verified teen layer:** (1) Google tag (browser), (2) **Enhanced conversions** —
  hashed (SHA-256) email/phone bhej kar cookie-miss conversion match, (3) **Offline
  import** — CRM/phone sale click ID (GCLID) se wapas. [S14]
- **Verified 2026 badlav:** Enhanced conversions web + leads ek setting hue
  (Apr–June 2026, "Customer data use"). Offline import ka purana Ads API rasta
  (`UploadClickConversions`) June 2026 se naye users ke liye band — ab **Data
  Manager** (UI: Sheets/SFTP/BigQuery/CRM connectors) ya **Data Manager API**. [S14]
- **Conversion action settings:** Category (purchase/lead/call), primary vs
  secondary (primary = bidding seekhega; secondary = sirf report), count (one/all),
  conversion window, attribution model (data-driven default), value + currency,
  include-in-conversions toggle.
- **Call tracking:** Call asset calls, website call (forwarding number), call
  duration threshold. OS rule: primary = connected qualified call (30s+), sirf
  click/directions/page-view kabhi primary nahi.
- **Consent Mode v2:** EEA/UK/Switzerland ke liye 4 signal — `ad_storage`,
  `ad_user_data`, `ad_personalization`, `analytics_storage`. India-only local
  campaign mein direct zaroorat kam, par privacy/DPDP consent phir bhi rakho. [S14]
- **GA4 link + import:** GA4 conversion import, audience import. Duplicate counting
  se bacho — ek outcome, ek primary source.
- **Diagnostics:** Tag Assistant, conversion status (Recording / No recent /
  Misconfigured), enhanced conversion diagnostics, Data Manager connection status.
- **Gate:** Tracking test call + test form bina launch nahi. Conversion delay
  samjho — aaj ka data kal badal sakta hai, turant kill decision nahi.

## 9. Reports, columns, diagnostics

- **Core columns:** Impr., Clicks, CTR, Avg. CPC, Cost, Conversions, Conv. rate,
  Cost/conv., Conv. value, ROAS, Quality Score, Ad Strength, Status.
- **Verified competitive columns:** Search impr. share (eligible mein se kitna mila),
  **Search lost IS (budget)** = budget khatm hone se miss, **Search lost IS (rank)**
  = Ad Rank (bid+quality) kam hone se miss, Top IS, Absolute top IS, Exact match IS.
  Lost-budget ka fix paisa/narrowing hai, lost-rank ka fix quality/bid/target hai —
  dono ko mix mat karo. [S8]
- **Auction insights:** Kaun competitor same auction mein hai — impression share,
  overlap rate, position above rate, top/absolute-top rate, outranking share.
  Search/Shopping/PMax ke liye. Competitor ka spend/bid/keyword nahi dikhta. [S8]
- **Segments:** Time (day/week/month, day of week, hour), device, network,
  location (user location vs targeted), conversion action, click type.
- **Reports:** Search terms, Keywords, Ads, Assets, Audiences, Locations,
  Landing pages, Bid strategy report, Report Editor (custom table/chart, schedule,
  email), Insights page (demand trend, audience insight — PMax/Demand Gen).
- **Attribution reports:** Paths, assisted conversions — last-click se aage dekho.
- **Data freshness:** Kuch column 1–2 din late update hote hain (secondary).
  **MISSING:** exact delay har report ke liye live check bina mat likho.
- **OS mirror:** Daily line = spend, click, qualified call, booking, cost/booking.
  Impression share/auction insight weekly, daily panic nahi.

## 10. Tools

- **Keyword Planner:** Do kaam — Discover new keywords (words/website se ideas),
  Get search volume & forecasts (list ka volume + forecast). Location/language/
  network pehle set karo, warna number galat market ka hoga. Avg. monthly searches
  rounded estimate hai; bina spend wale account mein broad range (100–1K jaisa)
  dikhta hai. Top-of-page bid low/high ≈ 20th/80th percentile, pichhle 30 din.
  Forecast pichhle 7–10 din + seasonality par. Chhoti location = kam accurate. [S15]
- **Performance Planner / Reach Planner:** Budget scenario forecast (reach planner
  video/display ke liye). Forecast = estimate, promise nahi.
- **Ad Preview & Diagnosis:** Bina impression diye ad dikh raha hai ya nahi, kyun
  nahi (budget, rank, policy, targeting). Apna ad Google par search karke mat dekho
  — impression share kharab hota hai (Assumption, standard practice).
- **Change history:** **Verified** pichhle 2 saal ke change, kisne kiya (user email
  ya API/system), performance graph ke saath. Kuch gadbad ho to pehle yahi dekho. [S16]
- **Recommendations + Optimization score:** **Verified** score 0–100%, setup ka
  estimate hai, result ka nahi. Apply **ya dismiss** dono se 100% hota hai.
  Quality Score se alag hai. [S17]
- **Auto-apply:** **Verified** opt-in hai; on ho to Google khud broad keyword,
  bidding switch, negative removal, search partners expansion jaisi cheezein apply
  kar sakta hai. Budget nahi badhata (secondary). **OS rule: auto-apply OFF,
  har recommendation human approve.** [S16]
- **Rules / scripts:** Automated rules (condition → action, schedule) aur Google
  Ads Scripts (JavaScript, account/MCC level). OS mein script = write access,
  isliye approval gate + dry-run log zaroori.
- **Shared library:** Negative lists, shared budgets, portfolio strategies,
  placement exclusion lists, brand lists.
- **Bulk operations:** Bulk upload (CSV), copy/paste, Google Ads Editor (desktop).
- **Policy manager / Account health:** Disapproved/limited ads, appeal, advertiser
  verification status — Section 13.
- **Billing tools:** Section 11. **Access & security:** Section 12.

## 11. Billing

- **Payments profile:** Asli payer ki pehchan — naam, address, tax info (GSTIN).
  Invoice isi naam par banta hai. Agency ka profile = invoice agency ke naam,
  client ko GST credit problem. Client ka apna profile rakho. [S18]
- **Payment methods:** Automatic payments (postpay, threshold billing), manual
  payments (prepay, paisa pehle add), monthly invoicing (credit line, eligibility
  + manager ownership chahiye). India mein UPI/netbanking/card options account par
  depend — **MISSING**, live billing page par verify karo.
- **Verified (secondary):** India GST 18% Google Ads par; GSTIN state bill-to
  address ke state se match kare. Apne CA se confirm karo, yeh tax advice nahi. [S18]
- **Promotional credit, invalid click credit, overdelivery credit:** Billed cost
  report mein served cost vs billed cost ka farak dikhta hai. [S13]
- **Account budget / spending limit:** Billing level par cap lag sakta hai —
  client cap ke liye dusri safety layer.
- **OS rule (existing):** Paisa sabse last, cap se neeche start, billing/invoice
  OS ke scope se bahar (user decision 30 Dec 2026) — par payments profile kis ka
  hai, yeh launch gate mein check hoga.

## 12. Access, MCC (Manager Account), security

- **Verified 5 access level (account + MCC dono):** Admin (sab, user/link manage),
  Standard (campaign edit, admin kaam nahi), Read-only (dekho + report), Billing
  (sirf billing), Email-only (sirf email/report). [S19][S20]
- **Verified MCC:** Ek login se kai client account, cross-account report, shared
  lists. MCC jis account ko banata hai uska owner ban jata hai — client account
  client ke naam/ownership mein rakho, agency ko manager link do. Monthly
  invoicing MCC se ho to unlink par ads ruk sakte hain — pehle apni billing set karo. [S18][S20]
- **Limits (secondary):** Ek account max 5 manager se manage ho sakta hai;
  manager ke neeche 85,000 account tak. Hamare scale par irrelevant. [S3]
- **Security gates:** Har client ke kam se kam 2 Admin (ek banda gayab = access
  band), 2-Step Verification, allowed domains, purane user turant remove,
  password/OTP kabhi share nahi — access invite/link se do.
- **Advertiser verification (India):** **Verified** Admin → Policy → Account se
  task; organisation = registration document (GST certificate, Certificate of
  Incorporation, Udyam, partnership deed aadi) + authorised representative ka
  photo ID; individual = passport/driving licence/voter ID/physical PAN.
  **Aadhaar accepted nahi.** Naam payments profile se exact match kare. Agency ho
  to "Is your organization an agency?" = Yes, client alag verify hoga. Deadline
  miss = ads pause. [S21]
- **Product links:** GA4, GBP (location asset), Merchant Center, YouTube,
  Search Console — link Admin hi kar sakta hai.

## 13. Policy (ad chalega ya rukega)

- **Status samjho:** Eligible (chal raha), **Eligible (limited)** (chal raha par
  serving restricted — disapproval nahi), Disapproved (band), Under review.
  Reason Policy manager / status hover se padho, guess mat karo. [S10]
- **Bade policy area:** Misrepresentation/misleading content (fake discount, fake
  MRP, guarantee/cure claim, galat identity/qualification), Healthcare & medicines
  (kuch service band, kuch certification se, prescription drug terms restricted),
  Personalized advertising (sensitive category — health — mein advertiser-curated
  audience band), Adult content, Financial services (India mein alag verification),
  Editorial (spelling, caps, punctuation, phone number ad text mein), Destination
  (landing page kaam kare, message match, privacy policy), Trademark (competitor
  brand ad text mein restriction), Circumventing systems (sabse serious — suspension).
- **Spa/wellness khaas dhyaan:** Sexual-coded shabdon se ad + landing page dono
  limited/disapprove ho sakte hain aur account risk banta hai. Saaf professional
  service naam, asli price, asli photo (consent ke saath). (OS rule + policy risk.)
- **Appeal:** Pehle fix karo, phir appeal — "Made changes to comply" ya "Dispute
  decision". Bina fix appeal baar-baar = account risk. 6 mahine se purane decision
  account ke andar appeal nahi hote (secondary, July 2026 se). [S10]
- **Review time:** Zyadatar ad 1 business day mein review (secondary). Launch
  plan mein buffer rakho. [S10]
- **Gate:** Launch se pehle copy + landing page + keyword teeno policy check.
  Ek disapproved ad = poora account check, sirf woh ad nahi.

## 14. Backend — Google Ads API (OS automation ka rasta)

### 14.1 Access model (2026 ke baad wala)

- **Verified:** Developer token 9 Sep 2026 sunset. Access level ab **Google Cloud
  project** par hai — OAuth client ya service account jis project ka hai, wahi
  project ka level lagega. Manager account API signup ke liye ab zaroori nahi.
  Purana token header optional + ignored hai. [S1]
- **Verified 4 access level:**

  | Level | Kahan chalega | Daily operations | Kaise mile |
  |---|---|---|---|
  | Test | Sirf test accounts | 15,000 | API enable karte hi automatic |
  | Explorer | Test + production | Production 2,880 / test 15,000 | Cloud Console se apply, aksar auto-review |
  | Basic | Test + production | 15,000 | Explorer ke baad + brand verification |
  | Standard | Test + production | Unlimited (service limits phir bhi) | Basic ke baad, manual audit, ~10 business days, Required Minimum Functionality |

  "Per day" = sliding 24 ghante. [S22]
- **Verified Explorer restrictions:** Account creation/linking, user management,
  planning (KeywordPlan, AudienceInsights, ReachPlan), billing/account budget,
  multi-party approval — ye Explorer par band hain, Basic/Standard chahiye. [S22]
  Matlab: Keyword Planner API chahiye to Basic tak jana padega.
- **Permissible use (Standard par):** Ad creation/management, Reporting-only,
  ya Researching keywords/recommendations — jo approve hua wahi feature chalega. [S22]

### 14.2 Auth — OAuth, MCC traversal

- **Verified:** Har call mein OAuth 2.0 access token (`Authorization: Bearer ...`),
  scope `https://www.googleapis.com/auth/adwords`. Client account MCC ke through
  access ho to `login-customer-id` header (MCC ID, bina dash) zaroori hai, warna
  `USER_PERMISSION_DENIED`. Direct member ho to header nahi. [S23]
- **Do workflow:** User OAuth (refresh token, banda login karta hai) ya service
  account (domain-wide delegation chahiye). Chhote OS ke liye user OAuth simple hai.
- **Secret rule:** Client secret / refresh token repo/chat mein kabhi nahi.
  Sirf secure vault / environment secret. Ek Cloud project = ek OS identity,
  client ke project mein ghusna nahi.

### 14.3 GAQL — padhna (reporting)

- **Verified:** GAQL = SQL-jaisi query language. `GoogleAdsService.Search`
  (paginated, page size 10,000) aur `SearchStream` (ek stream, bade report ke liye
  better). Ek Search/SearchStream = 1 operation quota mein, rows kitne bhi hon. [S24]
- Query shape: `SELECT campaign.id, metrics.cost_micros, metrics.conversions
  FROM campaign WHERE segments.date DURING LAST_7_DAYS`. Resource (campaign,
  ad_group, keyword_view, search_term_view, asset...) + fields + metrics + segments.
- Paise **micros** mein aate hain (₹1 = 1,000,000 micros) — report code mein
  convert karna mat bhoolo, warna number 10 lakh guna dikhega.
- `IN` clause max 20,000 values. gRPC response max 64 MB. [S24]

### 14.4 Mutate — likhna (change)

- **Verified:** Har resource ka mutate service hai (CampaignService,
  AdGroupService, AdGroupCriterionService = keyword, AssetService, CampaignBudgetService
  aadi). Ek mutate request mein max **10,000 operations**, har operation quota mein
  count hota hai. `GoogleAdsService.Mutate` se cross-resource ek saath. [S24]
- **Safe pattern (OS gate):** `validate_only=true` se pehle dry-run → diff owner ko
  dikhao → approval → backup (purani value save) → execute → GAQL se verify →
  rollback ready. `partial_failure` samjho — kuch operation fail, kuch success ho
  sakte hain; result har operation ka check karo.
- **BatchJobService:** Bahut bade bulk kaam ke liye async job.
- **Billing mutate:** Sirf monthly invoicing accounts par, 1 operation/request,
  account budget change ke beech 12 ghante ruko. [S24]

### 14.5 Quotas (verified numbers)

| Cheez | Limit |
|---|---|
| Explorer production | 2,880 operations/day |
| Basic | 15,000 operations/day |
| Standard | Unlimited daily (service limit phir bhi) |
| Ek mutate request | 10,000 operations |
| Keyword planning | 1 request/sec per CID (ideas/historical/forecast) |
| Audience insights | ~200/day per CID kuch methods par |
| Conversion upload | 2,000 conversions/request |
| Account budget change | 12 ghante gap |

Source: [S24]. Quota cross = `RESOURCE_EXHAUSTED` error. Failed request bhi
quota kha sakti hai agar GoogleAdsFailure return hua. [S24]

### 14.6 API version + deprecation

- **Verified:** Latest v26 (14 Oct 2026), sunset Nov 2027. Ek time par max ~5
  major version jeete hain. Version pin karo + sunset calendar rakho, warna ek
  din API band. [S25]
- **Verified deprecations jo OS ko chhoote hain:** Developer token (Sep 2026),
  offline conversion import Ads API se Data Manager API (June 2026, naye users),
  Customer Match kuch purane tokens par restricted — Data Manager API rasta. [S1][S14]
- **Google Ads MCP server** bhi official hai (API ka bridge) — par write access
  dene se pehle wahi approval gate lagega. **Assumption:** abhi evaluate karna hai,
  adopt nahi kiya. [S26]

## 15. Criteria / gates — OS ko kya mirror karna hai

Har gate: **PASS bina aage nahi.** Yeh checklist `docs/gates.md` ko expand karti hai.

### A. Account setup gate
- [ ] Client ka apna account + payments profile (naam/GSTIN sahi), agency MCC link
- [ ] 2 Admin, 2-Step Verification, purane user remove, auto-apply OFF
- [ ] Advertiser verification complete / deadline pata hai
- [ ] Timezone + currency sahi (galat timezone = report galat din dikhayega)
- [ ] GA4 + GBP product link, conversion goal set

### B. Tracking gate
- [ ] Google tag sitewide, test conversion recording dikha
- [ ] Primary conversion = asal outcome (qualified call/booking), secondary alag
- [ ] Enhanced conversions ON (consent ke saath), call duration threshold set
- [ ] Duplicate counting check (Ads tag + GA4 import dono primary nahi)
- [ ] Offline import plan (Data Manager) — CRM se booking wapas bhejna

### C. Campaign build gate (paused-first)
- [ ] Campaign paused mein bana, budget cap se neeche, 2× overdelivery samjhaya
- [ ] Location Presence + radius + exclusion, schedule staff hours ke hisaab se
- [ ] Match type jaan-boojh kar chuna (broad default galti nahi), day-1 negatives
- [ ] RSA 8+ headlines, assets: call/location/sitelink/callout/snippet/price (asli)
- [ ] Bidding ladder likha: shuruaat strategy + kab badlegi + kitne data par
- [ ] Policy check: copy + keyword + landing page, koi fake claim/discount nahi

### D. Launch gate
- [ ] Owner ki explicit haan, paisa sabse last add
- [ ] Ad Preview se eligible dikha, landing page phone par test, number sahi
- [ ] Kill rule + loss cap likha (kitna spend, 0 qualified lead = band/review)

### E. Daily/weekly run gate
- [ ] Daily: spend vs cap, pacing, disapproved check, qualified lead count
- [ ] Weekly: search terms (negative/keyword), lost IS budget vs rank, auction
      insights, asset performance, change history (kisne kya badla)
- [ ] Ek time par ek major change, learning period mein panic change nahi
- [ ] Recommendation apply karne se pehle reason likha; score ke peeche nahi bhagna

### F. API/automation gate
- [ ] Cloud project apna, access level pata (Test/Explorer/Basic), brand verification
- [ ] Read-only pehle (GAQL report), write baad mein validate_only + approval se
- [ ] Quota budget: roz kitne operation, 2,880 Explorer limit ke andar plan
- [ ] Secret vault mein, repo mein nahi; API version + sunset date calendar mein
- [ ] Har mutate ka log: kisne, kab, purani value, nayi value, rollback kaise

## 16. Benchmarks — verified / assumption / MISSING

| Benchmark | Value | Label |
|---|---|---|
| Daily budget overdelivery | 2× tak ek din, 30.4× mahina cap | **Verified** [S13] |
| API Explorer quota | 2,880 ops/day production | **Verified** [S22] |
| API Basic quota | 15,000 ops/day | **Verified** [S22] |
| Learning label | 7 din tak, settle 1–2 conversion cycle | **Verified** [S12] |
| tROAS minimum (Search) | 15+ conv/30 din | Assumption (secondary) [S12] |
| tCPA judge karne ka data | ~30 conv/30 din | Assumption (industry rule) |
| Target/budget step | 10–20% ek baar | Assumption (OS rule) |
| Keyword Planner bid range | 20th–80th percentile, 30 din | **Verified** (secondary summary) [S15] |
| India GST on Ads | 18% | Assumption — CA se confirm [S18] |
| Jaipur spa CPC / volume | — | **MISSING** (Planner, Jaipur location se) |
| Call→booking rate | — | **MISSING** (30 din live data) |
| Allowable CPA / margin | ₹300 saving assumption par tika | Assumption (repo benchmarks.md) |
| Live account performance | — | **MISSING** (koi account access nahi hua) |

## 17. OS gaps — is audit se kya nikla (priority)

- **P0:** `docs/roadmap.md` ka "developer-token application" purana hai. Naya rasta:
  Cloud project → API enable (Test) → Explorer apply → brand verification → Basic
  (Keyword Planner API ke liye Basic zaroori). Coordinator roadmap update kare.
- **P0:** Auto-apply OFF + automated assets check ko launch gate mein likho —
  abhi gates.md mein nahi hai.
- **P0:** Budget gate mein 2× overdelivery likho — cap ₹5,000 hai to daily budget
  usse neeche, warna ek din cap toot sakta hai.
- **P1:** Offline conversion ke liye Data Manager plan banao (purana Ads API
  upload rasta naye users ke liye band hai). CRM booking → Data Manager → bidding.
- **P1:** Advertiser verification (India documents) launch checklist mein add karo.
- **P1:** Report template mein lost IS (budget) vs (rank) alag column + action.
- **P2:** AI Max / PMax / Demand Gen test criteria likho (kitna conversion data
  aane par test hoga) — abhi sirf "baad mein" hai.
- **P2:** API version sunset calendar + quota budget sheet (Explorer 2,880/day
  mein daily report kitne operation khayegi).
- **MISSING data pehle lao:** Keyword Planner Jaipur volume/CPC, phir 30 din live
  call→booking. Bina iske koi CPA promise nahi.

## Sources

- [S1] Developer token sunset — https://developers.google.com/google-ads/api/docs/api-policy/developer-token
- [S2] Campaign types 2026 summary (secondary, Google Help par based) — https://nicocanton.com/en/blog/google-ads-campaign-types/ ; https://ppcdesk.com/blog/google-ads-campaign-types
- [S3] Account structure + limits summary — https://ppcdesk.com/blog/google-ads-account-structure
- [S4] Account limits (official) — https://support.google.com/google-ads/answer/6372658?hl=en-GB
- [S5] RSA + assets limits — https://khaoticdigital.com/guides/ads/google/ads-and-assets/ ; https://nicocanton.com/en/blog/google-ads-assets/
- [S6] Match types + negatives — https://khaoticdigital.com/guides/ads/google/keywords-and-match-types/
- [S7] Negative keywords (official) — https://support.google.com/google-ads/answer/12437241?hl=en-GB
- [S8] Impression share / Ad Rank / auction insights — https://adprotektor.app/blog/google-ads-impression-share/ ; https://logicalgecko.com/blog/google-ads-auction-insights
- [S9] Audience segments (official + summary) — https://support.google.com/google-ads/answer/2497941?hl=en-GB ; https://searchlab.nl/en/blog/google-ads-audiences
- [S10] Policy: healthcare / personalized ads / eligible (limited) — https://foundgrove.com/blog/why-google-disapproved-healthcare-ads ; https://www.curvecompliance.com/ad-account-rescue/google-ads-healthcare-and-medicines-disapproved
- [S11] Assets guide — https://www.webtonic.io/blog/google-ads-extensions-guide ; https://clickedon.co/learn/paid-media/google-ads-assets
- [S12] Bidding strategies + learning — https://www.kampaio.com/glossary/bid-strategy ; https://withalmanac.com/education/google-ads-bidding-strategies/
- [S13] Budgets / overdelivery (official + summary) — https://support.google.com/google-ads/answer/2375454?hl=en-AU ; https://ppcdesk.com/blog/google-ads-budget
- [S14] Conversion tracking 2026 / enhanced / Data Manager — https://adkorly.com/blog/google-ads-conversion-tracking/ ; https://express.digital/insights/google-ads-conversion-tracking-guide/
- [S15] Keyword Planner — https://nicocanton.com/en/blog/google-ads-keyword-planner/ ; https://business.google.com/in/resources/articles/using-google-ads-keyword-planner/
- [S16] Recommendations / auto-apply / change history — https://ads.expert/insights/auto-applied-recommendations-change-history
- [S17] Optimization score (official) — https://support.google.com/google-ads/answer/9061546
- [S18] Account ownership / billing / GST India — https://digitalsnot.com/blog/who-owns-google-ads-account
- [S19] Access levels (official) — https://support.google.com/google-ads/answer/9978556?hl=en-AU
- [S20] MCC access levels (official) — https://support.google.com/google-ads/answer/9977851?hl=EN-GB&ref_topic=10551905
- [S21] Advertiser verification India (official) — https://support.google.com/adspolicy/answer/9872280?co=GENIE.CountryCode%3DIN
- [S22] API access levels (official) — https://developers.google.com/google-ads/api/docs/api-policy/access-levels
- [S23] API call structure / OAuth / login-customer-id — https://developers.google.cn/google-ads/api/docs/concepts/call-structure?hl=en&authuser=00 ; https://developers.google.com/google-ads/api/rest/examples
- [S24] API limits and quotas (official) — https://developers.google.com/google-ads/api/docs/best-practices/quotas
- [S25] API deprecation/sunset dates (official) — https://developers.google.com/google-ads/api/docs/sunset-dates
- [S26] Google Ads MCP server (official) — https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server

> Note: Secondary sources Dec 2026 mein Google Help padh kar likhe gaye hain, par
> woh Google nahi hain. Jo number paisa decide kare (CPC, CPA, volume), woh live
> account / Keyword Planner se hi final hoga.
