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

## Quick Start — naye client ke liye

- Config copy karo: [config/client.example.yaml](config/client.example.yaml)
- Research se shuru karo, phir offer, phir gate, phir chhota test.
- Repo ka main page: [README.md](README.md)
