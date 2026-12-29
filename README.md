# Ads OS — Local Service Advertising Operating System

Ek complete system: ad chalana, lead laana, lead manage karna, review lena,
report/analysis, aur improvement — har step par owner approval gate ke saath.
Paisa sabse last. Budget cap matlab cap hai, target nahi.

## Sach seema (honest status)
- Yeh blueprint + operating system hai, chalta hua live system abhi nahi.
- Koi live campaign/spend is repo se authorised nahi hota. Launch sirf owner ki explicit haan se.
- "Best" tab kahenge jab 30 din asal data par cost/booking target ke andar aaye.

## Structure
- `docs/` — architecture, domain map, modules, benchmarks, gates, roadmap, playbooks
- `skills/` — har module ek skill file (procedure + gates + benchmarks)
- `niche-packs/spa-jaipur/` — spa category pack (keyword, negative, copy, benchmarks)
- `templates/` — lead register, call script, report, approval record
- `config/` — example config (placeholder only, asli secret kabhi repo mein nahi)

## Core rules
1. Read-only by default. Har write: dry run → owner approval → backup → execute → verify → rollback ready.
2. Money added last. Cap se neeche start.
3. Primary conversion = asal business outcome (connected qualified call / booking), directions/page-view kabhi nahi.
4. Fake discount, fake review, fake scarcity, coded copy — kabhi nahi. Legal psychology only.
5. Builder ≠ approver. Launch/major change par independent checker.
6. Ek client = ek data register. Clients ka data kabhi mix nahi.
7. Har fact labelled: Supplied / Verified / Pending / Unknown / Excluded, source + date ke saath.
8. Secret, password, OTP, token repo/chat mein kabhi nahi.

## Ownership
| Kaam | Owner |
|---|---|
| Ads run/manage/analyze/report/improve | Muse |
| Leads generate + manage, spam filter, budget alerts | Muse |
| Review automation (neutral ask, reply draft) | Muse, reply human approve |
| Competitor watch | Muse |
| GBP, website, booking page, social content | User |
| Missed-call callback, repeat customer | User |
| SEO/GEO/AEO, multi-client mode | Baad mein |
| Billing/invoice | OS mein nahi (hata diya) |
