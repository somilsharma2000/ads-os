# Admin Panel — Spec (Phase 1 static, Phase 2 live)

## Phase 1 (abhi, is repo mein)
- `admin/index.html` static dashboard, `admin/data.json` sample/placeholder data.
- Dikhata hai: lead list + score + stage, budget cap vs spend, report summary,
  approval queue pending count, competitor changes.
- Koi secret nahi, koi live account connection nahi. Data haath se/tools se update.

## Phase 2 (API token + approval ke baad)
- Backend: lead register DB, official WhatsApp API inbox, Google Ads API read-only
  spend/calls, GBP API (verified 60+ din + Basic Access ke baad) reviews.
- Login + role: owner (approve), operator (entry), viewer (report).
- Har write action approval queue se guzrega. Audit log har change ka.
- Client ka data alag tenant; ek client ka data dusre ko kabhi nahi.

## Data flow
Lead aayi → scorer score+reason → register → report generator → dashboard.
Spend entry/API → budget guard alert → dashboard. Change propose → approval queue
→ owner haan → execute (Phase 2) → verify → log.

## v2 static app (30 Dec 2026)
- `admin/index.html` ab full working static app hai: budget guard, lead scoring, report, approval queue, competitor watch, negative gate, kill check.
- Data browser localStorage mein, khaali shuru, sample button labeled demo.
- Rules Python tools se match: cap alert 70/90/STOP, score 0-100, kill 3x CPL + 30 click sample.
