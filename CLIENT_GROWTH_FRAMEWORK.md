# Client Growth Framework — Local Service Business ke liye

- Ye framework kisi bhi local service client par chalega — spa, dentist, salon, gym, clinic, repair, hotel.
- Base hamara Ads OS hai. Har client ke liye sirf niche pack, price, area aur keyword badlega.
- Rule ek hai: **paisa sabse last, pehle research, gate aur tracking.**
- Jhootha number, fake review, fake discount — kabhi nahi. Jo pakka nahi, wo NOT VERIFIED / MISSING likha jayega. Number ya to measured hoga, client ka diya hoga, ya MISSING — beech wala andaza number nahi banega.

## Do Hard Gates — ye kabhi skip nahi honge

- **Gate 1: Tracking nahi, to ad nahi.** Call tracking, WhatsApp click, form aur website event — jo channel chalega uska tracking pehle test lead se verify hoga. Bina tracking ka kharch na sudhrega, na sach report banegi.
- **Gate 2: Offer nahi, to ad nahi.** Service, price, validity, capacity aur booking ka raasta likha hua aur client se approved hoga. Ad offer ko bada karta hai, offer invent nahi karta.
- Saath wale gate: landing page nahi to traffic campaign nahi (call-only search alag se socha jayega); lead uthane wala named owner nahi to lead campaign nahi; budget cap approved nahi to launch nahi; spa/wellness creative upload se pehle policy check.

## 1. Domain Deconstruction — pehle poora map

- Client ka business chhote-chhote hisso mein todo: service, price, area, customer, competitor, channel, lead, booking, paisa.
- Har hisse ke liye likho: abhi kya hai, kya missing hai, kaun karega, kab hoga.
- Ek shabd mile to poora domain kholo — jaise "ads" matlab research, keyword, creative, budget, tracking, report, improvement, sab.
- Poora domain map yahan hai: [docs/domain-map.md](docs/domain-map.md)
- System ka structure: [docs/architecture.md](docs/architecture.md) · [docs/modules.md](docs/modules.md)

## 2. Research aur Competitor Benchmark

- Area ke saare competitor ginno — sirf 10-20 nahi, poori list. Chain ki har location alag gino.
- Har competitor ke liye: rating, review count, price dikh raha hai ya nahi, website hai ya nahi, offer, photo, timing.
- Benchmark banao: median rating, median review, kitne % price dikhate hain, kitne % ke paas website hai.
- Client ka gap saaf dikhega — jaise review kam hain, ya price chhupaya hai.
- Skill: [skills/research/SKILL.md](skills/research/SKILL.md)
- Competitor par nazar baad mein bhi: [skills/competitor-watch/SKILL.md](skills/competitor-watch/SKILL.md) · tool: [tools/competitor_watch.py](tools/competitor_watch.py)
- Example niche pack: [niche-packs/spa-jaipur/README.md](niche-packs/spa-jaipur/README.md)

## 3. Offer aur Pricing

- Price saaf likho — service + duration + price, ek saath. Chhupaya price matlab kam call.
- Fake MRP ya jhootha discount kabhi nahi — Google misleading content par ad rok sakta hai, bharosa bhi tootega.
- Legal psychology use karo:
  - Anchoring: mehenga package paas rakho, beech wala sahi lagega.
  - Teen package: chhota, beech wala (main), bada.
  - Asli scarcity: sirf tab bolo jab sach mein slot kam ho.
  - Price framing: "₹999 full 1 hour" — sirf "₹999" se zyada saaf.
- Har service ka matlab pakka karo — customer ko jo milega, ad mein wahi likho.
- Economics pehle: ek customer se kitna bachta hai, to ek lead par kitna kharch chalega. Ye number poora system chalata hai.

## 4. Funnel — customer kahan se aayega

- **Google Search (pehle):** jo khud dhoondh raha hai, wahi sabse garam lead hai. Exact + Phrase keyword, tight area, Presence targeting.
- **Google Business Profile (GBP):** map par dikhna, call, direction, review. Profile sahi aur verified hona chahiye.
- **Meta Ads (baad mein):** Google se baseline milne ke baad chhota test. Price creative mein saaf, WhatsApp CTA.
- **Website / landing page:** saaf price, call button, WhatsApp button, fast page. Ad ka paisa yahin vasool hota hai ya barbaad.
- **WhatsApp:** catalogue, price list, ready reply, location pin. Bina permission ke broadcast nahi.
- Channel ek-ek karke kholo. Pehle din sab chalana matlab paisa aur dhyaan dono baantna.
- Campaign banana: [skills/campaign-build/SKILL.md](skills/campaign-build/SKILL.md)
- Negative keyword ke 4 safety gate: [skills/negative-gates/SKILL.md](skills/negative-gates/SKILL.md) · tool: [tools/negative_gate.py](tools/negative_gate.py)

## 5. Launch Gates — paisa lagane se pehle jaanch

- Sahi phone, sahi price, sahi website — teeno test call karke check.
- Call tracking on hai ya nahi. Primary conversion = 30 second se lambi connected call.
- Direction, website visit, engagement — ye lead nahi hai, secondary signal hai.
- Negative keyword list day one se lagi ho.
- Budget cap likha ho, kill rule likha ho, approval mil gaya ho.
- Gate pass nahi, to launch nahi. [skills/launch-gates/SKILL.md](skills/launch-gates/SKILL.md) · [docs/gates.md](docs/gates.md)

## 6. Lead Capture, Scoring aur CRM

- Lead teen jagah se: call, WhatsApp, form. Teeno ka ek hi register.
- Har lead ki ek line: naam, number, service, booking hua ya nahi, paisa kitna aaya.
- **Lead scoring 0–100:** 4 sawaal — Service kya chahiye, Price manzoor hai, Area paas hai, Time kab chahiye.
- Score ke saath wajah bhi likho. Spam lead alag, garam lead pehle.
- Template: [templates/lead-register.csv](templates/lead-register.csv) · call script: [templates/call-script-4-sawal.md](templates/call-script-4-sawal.md)
- Skill: [skills/lead-capture/SKILL.md](skills/lead-capture/SKILL.md) · [skills/crm-pipeline/SKILL.md](skills/crm-pipeline/SKILL.md) · [skills/spam-filter/SKILL.md](skills/spam-filter/SKILL.md)
- Tool: [tools/lead_scorer.py](tools/lead_scorer.py)
- Sach: CRM mein roz entry nahi hui to poora system andha ho jayega. Ye sabse pehle tootne wali cheez hai.

## 7. Follow-up

- Missed call par turant callback — der matlab customer dusre ke paas gaya.
- WhatsApp par price, location aur slot ki saaf jaankari bhejo.
- Jo lead aaj nahi bana, use 30–45 din baad permission ke saath dobara yaad dilao.
- Har follow-up ka record register mein. [skills/follow-up/SKILL.md](skills/follow-up/SKILL.md)

## 8. Reviews — bharosa banana

- Har khush customer se service ke turant baad review maango. WhatsApp par Google review link bhejo.
- Har review ka jawab 24 ghante ke andar.
- Fake review, paisa dekar review, sirf khush customer ko link bhejna (gating) — teeno mana hai. Profile band ho sakta hai.
- Benchmark yaad rakho: competitor ke review median se client kitna peeche hai, wahi target hai.
- Skill: [skills/review-automation/SKILL.md](skills/review-automation/SKILL.md)

## 9. Repeat Customer aur LTV

- Pehla customer sasta nahi padta, dusri baar aane wala customer munafa deta hai. LTV matlab ek customer poori zindagi mein kitna paisa deta hai.
- Membership / package: 5 session ek saath — paisa pehle, customer bandha hua.
- Dusri visit ka genuine offer, referral par dono ko fayda.
- Purane customer ki list hi sabse sasti marketing hai.

## 10. Reporting — paisa ka hisaab

- Roz 15 minute check: kharch, call, booking, koi warning.
- Hafte mein 60–90 minute bada review: search term saaf karo, galat keyword band, achha keyword badhao.
- Report mein sirf ye number: paisa laga, lead aayi, booking hui, revenue aaya, ek booking kitne ki padi.
- Click aur direction report ki shaan nahi hai — booking aur paisa hi sach hai.
- Skill: [skills/reporting/SKILL.md](skills/reporting/SKILL.md) · [skills/weekly-routine/SKILL.md](skills/weekly-routine/SKILL.md)
- Template: [templates/weekly-report.md](templates/weekly-report.md) · tool: [tools/report_generator.py](tools/report_generator.py)
- Admin dashboard: [admin/index.html](admin/index.html) · plan: [admin/SPEC.md](admin/SPEC.md)

## 11. Analysis aur Improvement Loop

- Har hafte ek sawaal: paisa kahan barbaad hua, aur kahan zyada lagana chahiye?
- **Kill rule:** keyword target lead cost ka 2–3 guna kha jaye aur lead na de, to band ya sakht review. Lekin minimum sample se pehle band mat karo — chhota data jhooth bolta hai.
- **Scale rule:** jo chal raha hai use 10–20% badhao, ek baar mein ek hi bada change.
- Creative test ek-ek karke: headline, price wala angle, Hindi copy, photo/video.
- Skill: [skills/analysis/SKILL.md](skills/analysis/SKILL.md) · [skills/improvement/SKILL.md](skills/improvement/SKILL.md)
- Budget alert: [skills/budget-alerts/SKILL.md](skills/budget-alerts/SKILL.md) · tool: [tools/budget_guard.py](tools/budget_guard.py)

## 12. Safe Change — koi change bina haan ke nahi

- Har change: pehle proposal, phir dry run (sirf dikhana), phir owner ki haan, phir lagana, phir verify, galat ho to rollback.
- Approval ka record rakho: [templates/approval-record.md](templates/approval-record.md)
- Skill: [skills/safe-change/SKILL.md](skills/safe-change/SKILL.md) · tool: [tools/approval_queue.py](tools/approval_queue.py)
- Builder apni cheez ka approver nahi hota. Jaanch alag se hogi.

## 13. Benchmarks — number se faisla

- Mazboot benchmark asal data se banta hai: competitor census, purana account audit, client ka apna 30 din ka data.
- Kamzor benchmark dusre source ka band hai — planning ke liye theek, guarantee nahi.
- Missing benchmark live test se banege — jaise call se booking ka rate.
- Teeno ko mila kar mat bolo. Jo assumption hai, use assumption likho.
- Detail: [docs/benchmarks.md](docs/benchmarks.md)

## 14. Phases — sahi order

- **Phase 1 (₹0 extra tool kharch):** research, offer, campaign draft, call tracking, lead register, review QR, roz report.
- **Phase 2:** CRM tool, official WhatsApp API, virtual number, Meta chhota test, admin panel live.
- **Phase 3:** API automation, offline conversion upload, multi-client mode, client report portal.
- Detail: [docs/roadmap.md](docs/roadmap.md)
- Mushkil ghadi ke plan: [docs/playbooks.md](docs/playbooks.md)

## 15. Ownership — kaun kya karega

- **Muse:** ads chalana, manage, analysis, report, improvement; lead laana aur manage; review automation; competitor par nazar; spam/fake lead filter; budget alert.
- **User / client side:** GBP management, website, booking page, social content, missed-call callback, repeat customer system.
- **Baad mein:** SEO ka tareeka research karke, multi-client mode.
- **Hata diya:** billing/invoice module.
- Sach: ad ka result website, GBP aur callback par tika hai. Launch gate par ye sab check hoga, chahe kaam kisi ka bhi ho.

## 16. Money Rules

- Budget cap pehle likho. Cap matlab zyada se zyada itna, kam chalega, zyada nahi.
- Shuruaat cap se neeche, chhote test se. Result aaye tab badhao.
- Ad ka paisa client ka, billing client ke naam. Tool kharch ad kharch se alag rakho.
- Paisa sabse last — setup, tracking aur gate pass hone ke baad hi.
- Ek din ka kharch cap ke paas pahunche to alert. Bina soche budget badhana mana hai.

## 17. Mistakes to Avoid — dusron ki galtiyon se seekh

- Direction aur engagement ko lead samajhna — sabse badi purani galti.
- Negative keyword bina Broad chalana.
- Ek business ke teen account, paisa aur data bikhra hua.
- Booking ka record hi nahi, phir profit-loss andhere mein.
- Unofficial WhatsApp tool — main number ban ho sakta hai. Sirf official API.
- Fake review, fake discount, stock photo ko asal jagah bolna.
- Bina audit ke 50 skill ya bada repo install kar lena. Star zyada matlab sahi nahi.
- Dashboard dikhna matlab result nahi. Booking aur paisa hi result hai.

## 18. Honest Limits — sach seema

- Ye framework planning aur system hai. "Best" tab hoga jab 30 din asal data mein lead sasti aaye aur booking ho.
- Live API automation ke liye Google Ads developer token aur approval lagega. Tab tak kaam browser aur file data se chalega.
- GBP review automation ke liye verified profile aur Google approval chahiye.
- Area ka asal CPC aur booking rate live test se hi pakka hoga.
- Koi guarantee nahi ki kitni lead aayegi. Guarantee sirf itni hai: har paisa naapa jayega, galti jaldi pakdi jayegi.

## 19. Stage-wise Benchmark aur Gate — har stage ka pass rule

- Har stage ke liye teen cheez likho: kya hoga, benchmark kya hai, gate pass hue bina agla paisa nahi lagega.
- **Business research:** service, price, margin, capacity (room/chair/slot), peak time, area, purane lead source, revenue baseline. Gate: capacity pata ho — ad utna hi beche jitna business de sakta hai.
- **Competitor research:** area ke competitor, offer, price, rating, review ki baat, listing. Gate: ek saaf gap jo client apna sake — price, speed, speciality, location ya proof.
- **Competitor ads research:** Meta Ad Library aur Google Ads Transparency Center se 10 asal competitor ad save karo, har ek ke saath ek line — ye kyun chal raha hoga. Jo ad lambe samay se live hai, wo aksar kaam kar raha hota hai. Gate: creative angle saboot se chuno, pasand se nahi.
- **Offer design:** ek campaign, ek primary offer. Gate: client ki likhi hui haan.
- **Tracking:** test lead poora raasta tay karke CRM mein sahi source ke saath dikhe. Gate: verified test conversion.
- **Landing page:** ad aur page ki baat ek jaisi, price saaf, asal review hi proof, call/WhatsApp/form, phone par fast. Gate: form CRM mein jaaye aur event fire ho.
- **Campaign build:** kill/scale rule aur daily cap launch se pehle likhe hon. Gate: bina rule ke launch nahi.
- **Lead capture:** har lead source, campaign aur time ke saath register mein. Gate: har shift ka named response owner.
- **CRM:** koi lead bina owner ya bina next action ke nahi. Gate: paisa ka hisaab rupee tak mile.
- **Automation:** har automation ka consent basis likha ho aur owner ko dikhne wala ON/OFF switch ho.
- **Content:** hafte ka plan time par nikle; content enquiry aur save/share se naapo, sirf reach se nahi.
- **SEO/GEO/listings:** GBP poora sahi, naam-pata-phone har jagah ek jaisa (NAP consistency), AI answer mein cite ho sake aisi saaf entity jaankari. Gate: galat phone/timing wali listing pehle theek, phir ad wahan bhejo.
- **Newsletter/event:** sirf permission wale purane customer, har send ke saath naapne layak offer, festival/season campaign ek mahina pehle plan. Kharidi hui list kabhi nahi.
- **Analytics:** dashboard ke number ad platform aur CRM se milao; farak chhupao mat, wajah likho. Gate: jiska revenue raasta track nahi, use scale mat karo — roko ya theek karo.
- **Improvement:** har change ke saath hypothesis (kyun kar rahe hain) aur result likho. Sabse kamzor funnel step pehle theek karo: ad → page → response → booking → show → repeat.

## 20. Speed-to-Lead — jawab ki raftaar hi paisa hai

- Working hours mein human first response ka target: 5 minute se kam.
- Hafte mein median first-response time naapo. 1 ghante se purani bina-jawab lead red flag.
- Instant auto-reply sirf official WhatsApp API se. Auto-reply jawab nahi hai — asal baat human karega.
- Har shift mein ek named owner. Owner nahi, to lead campaign launch nahi.

## 21. CRM Pipeline — lead ka poora raasta

- Stage fix rakho: New → Contacted → Booked → Visited → Paid → Repeat.
- Assignment ka simple rule pehle (round-robin); volume badhe tabhi smart assignment socho.
- No-show alag se gino — booking hua par customer aaya nahi, ye alag problem hai.
- Paisa ke field: advance, paid, pending. Hafte mein hisaab milao, farak ho to wajah likho.
- Staff ko sirf apni lead dikhe, owner ko sab. Customer ka number sabke paas ghumna band karo.

## 22. Automation ke niyam

- Review ask, appointment reminder, purane customer ko reactivation, adhoori enquiry ka follow-up — sab permission ke saath.
- Sirf official WhatsApp API template. Unofficial QR-linked automation mana hai.
- Opt-out turant maano. Template approved hai ya nahi, iska record rakho.
- Har automation ka ON/OFF switch owner ko dikhe. Band karna ho to ek jagah se band ho.

## 23. Agent Team — role alag, checker hamesha alag

- **Researcher:** business, competitor aur competitor ads ka evidence pack.
- **Ads lead:** offer sheet, campaign structure, kill/scale log.
- **Creative:** hook, angle, ad format, content script.
- **Tracking/CRM engineer:** verified event, CRM pipeline, automation.
- **Content/social:** hafte ka plan, post, listing, newsletter.
- **Analytics:** dashboard aur hafte ki saaf bhasha wali report.
- **Checker / Devil's Advocate:** har gate par alag jaanch. Builder apni cheez khud pass nahi karega.
- Ek aadmi/agent kai role le sakta hai, lekin checker us stage ke builder se alag rahega.

## 24. Client-Type Variations — stage wahi, zor alag

- **Spa/wellness:** policy-safe creative sabse zaroori, WhatsApp booking, capacity = room × ghante, repeat-visit offer, review engine. Jo service nahi hai ya timing sach nahi hai, wo kabhi mat likho.
- **Hotel/dhaba/restaurant:** Google Search aur Maps intent pehle, listing platform, asal photo aur asal price, weekend/event push.
- **Gym:** January aur season peak, trial offer, lead-se-trial show rate hi asal number, member retention automation.
- **Real estate:** bada ticket, lamba cycle, lead quality volume se upar, agent-wise assignment, site-visit tracking.
- **Dental/clinic:** bharosa aur proof pehle, appointment reminder aur recall, flat-fee package, patient data sirf staff login ke peeche.


## 25. PDF Deep Benchmark Extraction — stage-wise table (naam nahi, number)

- Source PDF: `CLIENT_GROWTH_FRAMEWORK.pdf` 6 page, Version 1, 2026-12-30. Har row mein: benchmark/threshold, gate, kaise naapenge, source label.
- Source label matlab: **PDF claim** = PDF mein likha, hamne live verify nahi kiya. **Our verified** = hamara audit/census data. **MISSING** = number hai hi nahi, invent nahi hoga. **CONFLICT** = PDF aur hamara data/faisla alag, dono likhe hain.
- Kul extracted benchmark/gate/threshold rows: **61** (B01-B61). Appendix A mein wahi master table hai.

### Hard Gate 1

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B01 | Tracking firing+verified BEFORE first rupee: Pixel/CAPI, GA4 events, call tracking, WhatsApp-click tracking | No tracking = no ads (never waived) | Test lead end-to-end seen in Meta Events Manager + GA4 + CRM with correct source | PDF claim; our rule same, call 30s+ primary |

### Hard Gate 2

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B02 | Exact offer+price+validity+booking path written + client-approved before campaign build | No offer = no ads (never waived) | Written offer sheet signed/approved | PDF claim; our rule same |

### Supporting gate

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B03 | No landing page -> no traffic campaign | Traffic blocked; call-only search alag decision (our deviation, labelled) | Page live check | PDF claim; CONFLICT: hum call-only raasta khula rakhte hain |
| B04 | No lead-response owner -> no lead campaign | Launch blocked | Named owner per shift roster | PDF claim; adopted |
| B05 | No client-approved budget cap -> no launch | Launch blocked | Cap written: spa case Rs5,000/day cap, start ~Rs1,300/day | PDF claim + our verified money rule |
| B06 | Spa/wellness creative Meta policy check before upload | Upload blocked till pass | Policy checklist pass/fail log | PDF claim; adopted |

### S1 Business research

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B07 | Every fact sourced from client or live listing; unknowns = MISSING | Capacity known before ads | Fact sheet: services, prices, margins, capacity rooms/chairs/tables/slots, peak hours, area, lead sources, monthly revenue baseline | PDF claim |
| B08 | Ads must never sell more than business can serve (capacity ceiling) | Capacity gate pass | Capacity = rooms x hours (spa); compare lead volume vs slots | PDF claim; our data: 8 rooms/8 therapists supplied, capacity effectively not limit per user - CONFLICT label dono |

### S2 Competitor research

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B09 | Minimum 5 named competitors with evidence links | Research incomplete till 5 | Evidence links list | PDF claim; CONFLICT: hamara census 204 listings, median rating 4.3, reviews 98 - zyada mazboot |
| B10 | Official Places data, not scraped phone harvesting | Scraping route banned | Source column per competitor | PDF claim; adopted |
| B11 | One clear gap client can own: price/speed/speciality/location/proof | Gap named before offer | Gap statement with evidence | PDF claim |

### S3 Competitor ads

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B12 | 10 real competitor ads saved (Meta Ad Library + Google Transparency Center) | Creative angles evidence-based, not taste | Ad library save folder + links | PDF claim; our status: direct Ad Library check NOT VERIFIED (account link pending) |
| B13 | Each saved ad: one-line 'why this works'; longevity = likely working | Angle chosen vs evidence | Hook/format/offer/days-live column | PDF claim; longevity is inference, not proof - labelled |

### S4 Offer design

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B14 | One primary offer per campaign: service+price anchor+validity+capacity limit+booking path | Client approves in writing (Hard Gate 2) | Offer sheet | PDF claim |
| B15 | Offer fits margin + capacity from S1; scarcity/urgency only if true | Fake scarcity banned | Margin math: saving/customer; spa assumption Rs300, basket Rs1,883, margin 40%, allowable CPA ~Rs753 - ALL ASSUMPTION | PDF claim + our assumption labelled |

### S5 Tracking

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B16 | Meta Pixel+CAPI, GA4+GTM events, UTM convention, call tracking number, WhatsApp click event, CRM source field every lead | Verified test conversion (Hard Gate 1) | Test lead fired, seen Meta+GA4+CRM correct source | PDF claim |
| B17 | Primary conversion definition (our addition): connected call 30s+; directions/engagement secondary only | Local actions ko lead ginna banned | Call duration report; purana audit: 61 tracked calls vs 2,334 directions | Our verified audit data |

### S6 Landing page

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B18 | One page per offer; headline matches ad; price; real reviews only proof; form+WhatsApp+call | Page live + form into CRM + events fire | Message-match check, test form submission | PDF claim |
| B19 | Load fast on mid-range phone; phone-first; one primary action per screen | Speed pass (PDF number nahi deta = MISSING threshold) | PageSpeed test; exact seconds threshold MISSING in PDF | PDF claim, threshold MISSING |

### S7 Campaign build

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B20 | Meta: Leads objective WhatsApp/form, prospecting vs retargeting split, CBO, creative matrix hook x angle x format | Structure written pre-launch | Campaign structure sheet | PDF claim; CONFLICT: hum Google Search first, Meta baad mein chhota test Rs300-500/day |
| B21 | Google: Search first, intent ladder, match-type gates; Performance Max only with guardrails + conversion volume | PMax blocked till volume+tracking | Exact/Phrase first, Broad later controlled; negatives day one | PDF claim + our rule |
| B22 | Kill/graduate/scale rules + fatigue watch + budget split written BEFORE launch (marketingskills decision system) | No rules = no launch | Kill: 2-3x target CPL, 0 qualified lead + minimum sample; Scale +10-20% one change | PDF claim + our numeric rules |

### S8 Speed-to-lead

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B23 | Every lead in CRM with source+campaign+timestamp; instant WhatsApp auto-reply official API only | No owner = no launch | CRM timestamp audit | PDF claim |
| B24 | Human first response under 5 minutes in working hours | Named human per shift | Median first-response measured weekly | PDF claim; our benchmark MISSING (measure first 30 days) |
| B25 | Lead older than 1 hour without contact = red flag | Red list daily clear | Ageing report >60 min | PDF claim |

### S9 CRM

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B26 | Pipeline 6 stages: New>Contacted>Booked>Visited>Paid>Repeat | Zero leads without owner or next action | Stage count + owner/next-action audit | PDF claim |
| B27 | Assignment round-robin first; solver only when volume justifies | No over-engineering | Assignment rule written | PDF claim |
| B28 | No-show tracked; money advance/paid/pending reconciled to the rupee | Staff own leads only, owner sees all | Weekly money reconciliation, farak ki wajah likhi | PDF claim |

### S10 Automation

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B29 | Review ask honest, no gating/filtering unhappy; reminders, reactivation, abandoned-enquiry follow-up | Owner-visible ON/OFF switch every automation | Automation register | PDF claim; adopted |
| B30 | Official WhatsApp API templates only; no QR unofficial; opt-out honoured instantly; template approval tracked; consent basis recorded | No consent = no message | Consent field + template status + opt-out log | PDF claim; unofficial = ban risk (our research) |

### S11 Content

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B31 | Weekly plan published on schedule; judged on enquiries + saves/shares, not vanity reach | No fake review/stock-as-own; AI disclosed where required | Weekly content calendar + enquiry attribution | PDF claim; owner: user side |

### S12 SEO/GEO/listings

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B32 | GBP 100% complete: category, hours, services, photos, Q&A; NAP name/address/phone identical everywhere | Wrong phone/hours = fix before ads point there | GBP completeness % + NAP audit table | PDF claim; owner: user side |
| B33 | Local SEO service+area pages; GEO entity facts AI can cite; listings per vertical, quote-only where no publish API | Listing truth gate | Listing checklist | PDF claim; SEO baad mein (user decision) |

### S13 Newsletter/event

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B34 | Monthly newsletter to consented past customers only; seasonal/event planned 1 month ahead; every send trackable offer | No purchased lists, ever | Consent list size + offer code/UTM per send | PDF claim; Phase 1 bojh nahi (our decision) |

### S14 Analytics

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B35 | One dashboard: spend, leads, CPL, bookings, show rate, revenue, ROAS by channel+campaign; weekly one-page plain report | No tracked revenue path = pause/fix, not scale | Dashboard vs platform vs CRM reconciliation; discrepancies explained not hidden | PDF claim |
| B36 | Outcome targets CPL/ROAS: MISSING until first tracked data; no invented target | Target invent karna banned | Spa purana: Rs1,000/call overall, best Rs226/call, CTR 9.01%, CPC Rs14.97 (audit); Jaipur CPC band Rs10-60 median ~Rs24.5 secondary NOT VERIFIED | PDF claim + our verified audit |

### S15 Improvement

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B37 | Weekly kill losers, graduate winners, refresh fatigued creative; fix weakest funnel step first: ad>page>response>booking>show>repeat | Scale only tracked profit, in steps, watch CPL as budget rises | Weekly change log | PDF claim |
| B38 | Monthly offer+budget review with client; every change logged reason+result; no change without hypothesis | Hypothesis-less change banned | Hypothesis log: change, wajah, expected, actual | PDF claim |

### Team

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B39 | 7 roles: Researcher S1-3, Ads lead S4/7/15, Creative S7/11, Tracking/CRM S5/6/8/9/10, Content S11-13, Analytics S14, Checker every gate | Checker always separate from builder of that stage | Role-output table; ek agent kai role, checker alag | PDF claim |

### Repo claim

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B40 | coreyhaines31/marketingskills 69,418 stars, MIT, 43/45 KEEP - ads decision, creative, CRO, tracking, Stages 4/7/15 | Method engine candidate | Star/KEEP PDF claim - NOT independently verified by us | PDF claim UNVERIFIED |
| B41 | google/skills 27,940 stars, Apache-2.0, official, 36/45 KEEP account-gated - Ads API diagnostics, not campaign builder | Needs client account + developer token | NOT TESTED live | PDF claim UNVERIFIED |
| B42 | google/or-tools 16,880 stars, Apache-2.0, 34/45 KEEP-LATER - lead assignment/scheduling when volume outgrows rules | Later only | Volume trigger MISSING number | PDF claim UNVERIFIED |
| B43 | Kappaemme-git/codex-first-customer-finder-skill 1,506 stars, MIT, 43/45 KEEP - evidence-scored prospecting, never sends outreach | Outreach auto-send banned | Prospect score audit | PDF claim UNVERIFIED |
| B44 | Dropped: OpenGTM AGPL licence trap; Google-Maps-Scrapper Maps ToS + spam risk, official Places instead | Reject | Licence/ToS check | PDF claim |
| B45 | OpenOutreach conditional only: cold-email deliverability risk, paid credits, founder approval gate | Approval bina nahi | Risk note | PDF claim |
| B46 | Learning path performance-marketing-roadmap: metrics>Google>Meta>tracking>CRO>creative | Team joining path | Certification track added in roadmap | PDF claim; doc reviewed by us |

### Variation spa

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B47 | Policy-safe creative critical; WhatsApp booking; capacity rooms x hours; repeat offers; review engine; never claim 24x7/services not offered | Truth gate | Creative policy check | PDF claim; CONFLICT: client claims 24x7 supplied - verify before claim |

### Variation hotel

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B48 | Google Search+Maps intent first; listings; real photos/prices; weekend/event pushes | Truth gate | Listing audit | PDF claim |

### Variation gym

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B49 | Jan/season peaks; trial offer; lead-to-trial show rate key metric; retention automation | Show rate measured | Trial show % | PDF claim |

### Variation real estate

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B50 | High ticket long cycle; quality over volume; agent assignment own-lead visibility; site-visit tracking; portals quote-only no API | Visibility gate | Site-visit stage | PDF claim |

### Variation dental

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B51 | Trust/proof first; reminders+recall; flat-fee packages; never claim clinical verification; patient data staff login only | Data gate | Access audit | PDF claim |

### Worked spa

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B52 | Budget Rs5,000/day approx Rs1,50,000/month; structure not promise; MISSING from client before launch | Cap approved | Rs5,000x30=Rs1,50,000 math | PDF worked example; our cap same, start Rs1,300/day |
| B53 | Research: services/prices/capacity MISSING in PDF; 5+ Jaipur competitors; 10 competitor ads Meta Library | Evidence pack | Our actual: 204 census, prices Rs999-3,500 supplied, Mansarovar 53 | PDF MISSING vs our verified - dono label |
| B54 | Offer price+validity MISSING, client approval; tracking verified test lead; landing form into CRM | Hard gates | Test lead log | PDF worked example |
| B55 | Meta Leads WhatsApp prospecting+retargeting + Google Search 'spa near me'; split decided AFTER S3 evidence, not before; kill/scale pre-written | Split evidence-based | Our split: Spa Rs4,700 + Brand Rs300 + Hotel Rs0 cap, Google first | PDF claim vs our decision CONFLICT label |
| B56 | Speed <5 min, named owner/shift; CRM pipeline+money+owner dashboard; automation official API; weekly content, GBP complete, monthly consented broadcast | Stage gates | Weekly report | PDF worked example |
| B57 | Analytics spend>leads>CPL>bookings>revenue>ROAS weekly plain report; target CPL/ROAS MISSING; weekly kill/graduate/refresh, scale tracked profit only | No invented target | Report template | PDF worked example |

### Honest limit

| ID | Benchmark / threshold | Gate | Kaise naapenge | Source |
|---|---|---|---|---|
| B58 | Framework NOT run end-to-end live client real spend; first live run = pilot, benchmarks update from results | Pilot label | 30-day data review | PDF claim |
| B59 | google/skills diagnostics NOT TESTED; 3 bundle PDFs (53 skills, 500 commands, Gojiberry) audit pending, not evidence | Not cited | Audit queue | PDF claim |
| B60 | WhatsApp API, Meta/Google accounts, payment, domain connect-ready only till client/founder completes; nothing fake-live | Fake-live banned | Connection checklist | PDF claim |
| B61 | Benchmarks are PROCESS benchmarks; outcome CPL/ROAS by niche only from measured client data later | Outcome claim banned till measured | Benchmark register | PDF claim |

## Appendix A — PDF Benchmark Master Table (saare number ek jagah)

| ID | Stage | Benchmark / threshold | Gate | Source |
|---|---|---|---|---|
| B01 | Hard Gate 1 | Tracking firing+verified BEFORE first rupee: Pixel/CAPI, GA4 events, call tracking, WhatsApp-click tracking | No tracking = no ads (never waived) | PDF claim; our rule same, call 30s+ primary |
| B02 | Hard Gate 2 | Exact offer+price+validity+booking path written + client-approved before campaign build | No offer = no ads (never waived) | PDF claim; our rule same |
| B03 | Supporting gate | No landing page -> no traffic campaign | Traffic blocked; call-only search alag decision (our deviation, labelled) | PDF claim; CONFLICT: hum call-only raasta khula rakhte hain |
| B04 | Supporting gate | No lead-response owner -> no lead campaign | Launch blocked | PDF claim; adopted |
| B05 | Supporting gate | No client-approved budget cap -> no launch | Launch blocked | PDF claim + our verified money rule |
| B06 | Supporting gate | Spa/wellness creative Meta policy check before upload | Upload blocked till pass | PDF claim; adopted |
| B07 | S1 Business research | Every fact sourced from client or live listing; unknowns = MISSING | Capacity known before ads | PDF claim |
| B08 | S1 Business research | Ads must never sell more than business can serve (capacity ceiling) | Capacity gate pass | PDF claim; our data: 8 rooms/8 therapists supplied, capacity effectively not limit per user - CONFLICT label dono |
| B09 | S2 Competitor research | Minimum 5 named competitors with evidence links | Research incomplete till 5 | PDF claim; CONFLICT: hamara census 204 listings, median rating 4.3, reviews 98 - zyada mazboot |
| B10 | S2 Competitor research | Official Places data, not scraped phone harvesting | Scraping route banned | PDF claim; adopted |
| B11 | S2 Competitor research | One clear gap client can own: price/speed/speciality/location/proof | Gap named before offer | PDF claim |
| B12 | S3 Competitor ads | 10 real competitor ads saved (Meta Ad Library + Google Transparency Center) | Creative angles evidence-based, not taste | PDF claim; our status: direct Ad Library check NOT VERIFIED (account link pending) |
| B13 | S3 Competitor ads | Each saved ad: one-line 'why this works'; longevity = likely working | Angle chosen vs evidence | PDF claim; longevity is inference, not proof - labelled |
| B14 | S4 Offer design | One primary offer per campaign: service+price anchor+validity+capacity limit+booking path | Client approves in writing (Hard Gate 2) | PDF claim |
| B15 | S4 Offer design | Offer fits margin + capacity from S1; scarcity/urgency only if true | Fake scarcity banned | PDF claim + our assumption labelled |
| B16 | S5 Tracking | Meta Pixel+CAPI, GA4+GTM events, UTM convention, call tracking number, WhatsApp click event, CRM source field every lead | Verified test conversion (Hard Gate 1) | PDF claim |
| B17 | S5 Tracking | Primary conversion definition (our addition): connected call 30s+; directions/engagement secondary only | Local actions ko lead ginna banned | Our verified audit data |
| B18 | S6 Landing page | One page per offer; headline matches ad; price; real reviews only proof; form+WhatsApp+call | Page live + form into CRM + events fire | PDF claim |
| B19 | S6 Landing page | Load fast on mid-range phone; phone-first; one primary action per screen | Speed pass (PDF number nahi deta = MISSING threshold) | PDF claim, threshold MISSING |
| B20 | S7 Campaign build | Meta: Leads objective WhatsApp/form, prospecting vs retargeting split, CBO, creative matrix hook x angle x format | Structure written pre-launch | PDF claim; CONFLICT: hum Google Search first, Meta baad mein chhota test Rs300-500/day |
| B21 | S7 Campaign build | Google: Search first, intent ladder, match-type gates; Performance Max only with guardrails + conversion volume | PMax blocked till volume+tracking | PDF claim + our rule |
| B22 | S7 Campaign build | Kill/graduate/scale rules + fatigue watch + budget split written BEFORE launch (marketingskills decision system) | No rules = no launch | PDF claim + our numeric rules |
| B23 | S8 Speed-to-lead | Every lead in CRM with source+campaign+timestamp; instant WhatsApp auto-reply official API only | No owner = no launch | PDF claim |
| B24 | S8 Speed-to-lead | Human first response under 5 minutes in working hours | Named human per shift | PDF claim; our benchmark MISSING (measure first 30 days) |
| B25 | S8 Speed-to-lead | Lead older than 1 hour without contact = red flag | Red list daily clear | PDF claim |
| B26 | S9 CRM | Pipeline 6 stages: New>Contacted>Booked>Visited>Paid>Repeat | Zero leads without owner or next action | PDF claim |
| B27 | S9 CRM | Assignment round-robin first; solver only when volume justifies | No over-engineering | PDF claim |
| B28 | S9 CRM | No-show tracked; money advance/paid/pending reconciled to the rupee | Staff own leads only, owner sees all | PDF claim |
| B29 | S10 Automation | Review ask honest, no gating/filtering unhappy; reminders, reactivation, abandoned-enquiry follow-up | Owner-visible ON/OFF switch every automation | PDF claim; adopted |
| B30 | S10 Automation | Official WhatsApp API templates only; no QR unofficial; opt-out honoured instantly; template approval tracked; consent basis recorded | No consent = no message | PDF claim; unofficial = ban risk (our research) |
| B31 | S11 Content | Weekly plan published on schedule; judged on enquiries + saves/shares, not vanity reach | No fake review/stock-as-own; AI disclosed where required | PDF claim; owner: user side |
| B32 | S12 SEO/GEO/listings | GBP 100% complete: category, hours, services, photos, Q&A; NAP name/address/phone identical everywhere | Wrong phone/hours = fix before ads point there | PDF claim; owner: user side |
| B33 | S12 SEO/GEO/listings | Local SEO service+area pages; GEO entity facts AI can cite; listings per vertical, quote-only where no publish API | Listing truth gate | PDF claim; SEO baad mein (user decision) |
| B34 | S13 Newsletter/event | Monthly newsletter to consented past customers only; seasonal/event planned 1 month ahead; every send trackable offer | No purchased lists, ever | PDF claim; Phase 1 bojh nahi (our decision) |
| B35 | S14 Analytics | One dashboard: spend, leads, CPL, bookings, show rate, revenue, ROAS by channel+campaign; weekly one-page plain report | No tracked revenue path = pause/fix, not scale | PDF claim |
| B36 | S14 Analytics | Outcome targets CPL/ROAS: MISSING until first tracked data; no invented target | Target invent karna banned | PDF claim + our verified audit |
| B37 | S15 Improvement | Weekly kill losers, graduate winners, refresh fatigued creative; fix weakest funnel step first: ad>page>response>booking>show>repeat | Scale only tracked profit, in steps, watch CPL as budget rises | PDF claim |
| B38 | S15 Improvement | Monthly offer+budget review with client; every change logged reason+result; no change without hypothesis | Hypothesis-less change banned | PDF claim |
| B39 | Team | 7 roles: Researcher S1-3, Ads lead S4/7/15, Creative S7/11, Tracking/CRM S5/6/8/9/10, Content S11-13, Analytics S14, Checker every gate | Checker always separate from builder of that stage | PDF claim |
| B40 | Repo claim | coreyhaines31/marketingskills 69,418 stars, MIT, 43/45 KEEP - ads decision, creative, CRO, tracking, Stages 4/7/15 | Method engine candidate | PDF claim UNVERIFIED |
| B41 | Repo claim | google/skills 27,940 stars, Apache-2.0, official, 36/45 KEEP account-gated - Ads API diagnostics, not campaign builder | Needs client account + developer token | PDF claim UNVERIFIED |
| B42 | Repo claim | google/or-tools 16,880 stars, Apache-2.0, 34/45 KEEP-LATER - lead assignment/scheduling when volume outgrows rules | Later only | PDF claim UNVERIFIED |
| B43 | Repo claim | Kappaemme-git/codex-first-customer-finder-skill 1,506 stars, MIT, 43/45 KEEP - evidence-scored prospecting, never sends outreach | Outreach auto-send banned | PDF claim UNVERIFIED |
| B44 | Repo claim | Dropped: OpenGTM AGPL licence trap; Google-Maps-Scrapper Maps ToS + spam risk, official Places instead | Reject | PDF claim |
| B45 | Repo claim | OpenOutreach conditional only: cold-email deliverability risk, paid credits, founder approval gate | Approval bina nahi | PDF claim |
| B46 | Repo claim | Learning path performance-marketing-roadmap: metrics>Google>Meta>tracking>CRO>creative | Team joining path | PDF claim; doc reviewed by us |
| B47 | Variation spa | Policy-safe creative critical; WhatsApp booking; capacity rooms x hours; repeat offers; review engine; never claim 24x7/services not offered | Truth gate | PDF claim; CONFLICT: client claims 24x7 supplied - verify before claim |
| B48 | Variation hotel | Google Search+Maps intent first; listings; real photos/prices; weekend/event pushes | Truth gate | PDF claim |
| B49 | Variation gym | Jan/season peaks; trial offer; lead-to-trial show rate key metric; retention automation | Show rate measured | PDF claim |
| B50 | Variation real estate | High ticket long cycle; quality over volume; agent assignment own-lead visibility; site-visit tracking; portals quote-only no API | Visibility gate | PDF claim |
| B51 | Variation dental | Trust/proof first; reminders+recall; flat-fee packages; never claim clinical verification; patient data staff login only | Data gate | PDF claim |
| B52 | Worked spa | Budget Rs5,000/day approx Rs1,50,000/month; structure not promise; MISSING from client before launch | Cap approved | PDF worked example; our cap same, start Rs1,300/day |
| B53 | Worked spa | Research: services/prices/capacity MISSING in PDF; 5+ Jaipur competitors; 10 competitor ads Meta Library | Evidence pack | PDF MISSING vs our verified - dono label |
| B54 | Worked spa | Offer price+validity MISSING, client approval; tracking verified test lead; landing form into CRM | Hard gates | PDF worked example |
| B55 | Worked spa | Meta Leads WhatsApp prospecting+retargeting + Google Search 'spa near me'; split decided AFTER S3 evidence, not before; kill/scale pre-written | Split evidence-based | PDF claim vs our decision CONFLICT label |
| B56 | Worked spa | Speed <5 min, named owner/shift; CRM pipeline+money+owner dashboard; automation official API; weekly content, GBP complete, monthly consented broadcast | Stage gates | PDF worked example |
| B57 | Worked spa | Analytics spend>leads>CPL>bookings>revenue>ROAS weekly plain report; target CPL/ROAS MISSING; weekly kill/graduate/refresh, scale tracked profit only | No invented target | PDF worked example |
| B58 | Honest limit | Framework NOT run end-to-end live client real spend; first live run = pilot, benchmarks update from results | Pilot label | PDF claim |
| B59 | Honest limit | google/skills diagnostics NOT TESTED; 3 bundle PDFs (53 skills, 500 commands, Gojiberry) audit pending, not evidence | Not cited | PDF claim |
| B60 | Honest limit | WhatsApp API, Meta/Google accounts, payment, domain connect-ready only till client/founder completes; nothing fake-live | Fake-live banned | PDF claim |
| B61 | Honest limit | Benchmarks are PROCESS benchmarks; outcome CPL/ROAS by niche only from measured client data later | Outcome claim banned till measured | PDF claim |

## Appendix B — Conflict Register (PDF vs hamara sach)

| Topic | PDF bolta hai | Hamara data/faisla | Final rule |
|---|---|---|---|
| Competitor count | Minimum 5 | Census 204, rating median 4.3, reviews median 98, price public 16.7%, website 20.1% | Census wala mazboot; 5 sirf minimum floor |
| Channel order | Meta + Google barabar | Google Search pehle, Meta baad mein Rs300-500/day test | Google-first (intent business) |
| Budget split | S3 evidence ke baad decide | Spa Rs4,700 + Brand Rs300 + Hotel Rs0 cap, start ~Rs1,300/day | Cap fix, start neeche, split data se badlega |
| Landing page | Nahi to traffic nahi | Call-only search raasta khula | Traffic campaign ko page chahiye, call-only alag gate |
| Capacity | Ads capacity se zyada na beche | User: capacity limit nahi, 8 room/8 therapist | Dono label; slot bharne par gate lagega |
| 24x7 claim | Sach nahi to mat likho | Client claim 24x7 supplied, verification pending | Verify hue bina ad mein pakka claim nahi |
| Prices | PDF mein MISSING | Supplied Rs999-3,500, 60 min each, Normal Rs999 matlab UNKNOWN | Price supplied label, Normal matlab pakka hue bina ad nahi |
| Repo stars/KEEP | 69,418 / 27,940 / 16,880 / 1,506 stars, KEEP scores | Hamne independently verify nahi kiye | UNVERIFIED label, install se pehle audit |

## Appendix C — Formula aur number jo PDF mein NAHI hain (MISSING)

- Page speed ka exact seconds threshold: MISSING.
- CPL/ROAS outcome target kisi niche ka: MISSING, pehle tracked data ke baad.
- Call-to-booking rate benchmark: MISSING, 30 din measure hoga.
- Creative fatigue ka numeric threshold: MISSING (sirf 'fatigue watch' likha hai).
- PMax ke liye conversion volume ka exact number: MISSING (sirf 'conversion volume' likha hai).
- OR-Tools lagane ka volume trigger number: MISSING.
- Isliye ye number koi invent nahi karega; pilot data se banege.

## Quick Start — naye client ke liye

- Config copy karo: [config/client.example.yaml](config/client.example.yaml)
- Research se shuru karo, phir offer, phir gate, phir chhota test.
- Repo ka main page: [README.md](README.md)
