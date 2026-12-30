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

## v2 — Runnable tools (production-level base)
Sab tools Python stdlib only hain — pip install kuch nahi.
```bash
python3 -m unittest discover -s tests -v          # tests
python3 tools/lead_scorer.py sample-data/leads-sample.csv /tmp/scored.csv
python3 tools/report_generator.py sample-data/lead-register-sample.csv --spend 1300 --days 1
python3 tools/budget_guard.py --spend-today 4600 --cap 5000 --hour 18
python3 tools/budget_guard.py --keyword-spend 900 --qualified 0 --target-cpl 300 --clicks 40
python3 tools/competitor_watch.py sample-data/competitors-old.csv sample-data/competitors-new.csv
python3 tools/negative_gate.py sample-data/negatives-sample.txt  # sample me 1 FAIL jaan-boojh kar hai, exit 1 aayega
python3 tools/approval_queue.py --file /tmp/q.json propose "Pause keyword X" --reason "0 lead"
python3 -m http.server --bind 127.0.0.1 8000     # dashboard: localhost:8000
```
- `tools/` — lead scorer (0–100 + reason + spam filter), report generator,
  budget guard (cap/pacing/kill-rule), approval queue (dry-run default),
  competitor watch (snapshot diff, scraping nahi), negative keyword 4-gate.
- `index.html` — dashboard (root page, English, no landing). `admin/` redirects to root; spec in `admin/SPEC.md`.
- `sample-data/` — placeholder example, asli client data kabhi repo mein nahi.

## Honest status v2
- **Production-ready hai:** offline tools, tests, gates, report math, approval log.
- **Abhi nahi:** live Google/Meta API connection (API access approval chahiye, developer token sunset 9 Sep 2026),
  GBP review automation (verified profile + Basic Access), WhatsApp API inbox,
  live campaign. Paisa aur live change sirf owner ki haan se.

## v3 — Integrations + Ads Manager research
- [Integrations hub](docs/integrations.md)
- [Google Ads Manager audit](docs/google-ads-manager-audit.md)
- [Meta Ads Manager audit](docs/meta-ads-manager-audit.md)
- [OS domains/features roadmap](docs/os-domains-features-roadmap.md)
