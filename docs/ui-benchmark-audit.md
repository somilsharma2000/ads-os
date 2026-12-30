# Ads OS UI Benchmark Audit — laptop-first admin panel

Date: 2026-12-31. Reference: user Pinterest admin-panel structure (dark sidebar,
top toolbar, hero card, 4 pastel KPI cards, insight cards, content cards,
bottom banner). Benchmarks: Linear (sidebar + keyboard-grade nav, restraint),
Stripe Dashboard (money-first hierarchy, honest states), Notion (workspace
identity, calm spacing). Rule: structure inspired, nothing copied; no fake
buttons, charts, trends, or numbers.

## Per use-case audit

| Use case | Benchmark pattern | Ads OS decision | Check |
|---|---|---|---|
| Owner opens on laptop | Sidebar app shell (Linear/Stripe) | 264px dark slate sidebar, workspace + 6 nav + status card; content max 1440px | CSS grid; 1280px = sidebar + 4 KPI in one row |
| Owner checks phone | Separate mobile nav, not shrunk desktop | ≤900px: bottom bar, 2×2 KPI, stacked cards, profile hidden | Media query test |
| Money first | Stripe: balance/spend before detail | Hero spend + 4 KPI (Spend/Good leads/Bookings/Cost per booking) before actions | KPI ids on first screen |
| Find a lead fast | Global search pill in toolbar | Top search filters leads and jumps to Leads tab | Harness + handler defined |
| Decide today's work | Action inbox, not chart wall | Today actions + budget guard side by side | renderActions real data |
| Judge lead quality | Insight from real data only | Hot/Warm/Cold bars from today's actual leads; empty state when none | No canvas/chart lib/trend |
| Approve a change | Approval queue with badge | Sidebar badge + Approvals view, record-only honest copy | decide() harness |
| Report to client | Summary table + export | Reports view: spend/leads/bookings/money/CPB/CPL + CSV download | report-detail render |
| Connect Google/Meta | Integrations centre, honest status | Integrations view: status list, backend check, wizard; never fake "connected" | checkConnections guard |
| Tools (competitor/negative/kill) | Utility section, not home clutter | Tools view keeps home clean | Views separated |
| Trust / no fake | Honest empty + manual-mode label | Sidebar status card + footer: manual entry, live Ads not connected | Copy audit |

## Colour / type system

- Slate/navy sidebar `#1b2436→#232f47`, teal/aqua accent `#0d9488/#14b8a6`.
- Pastel KPI cards: aqua, blue, amber, rose — label small caps, number 32px.
- Light content background `#eef1f6`, white cards, soft shadow, 18px radius.
- English only, short labels, tabular numbers.

## Verification limits (honest)

- 1280px laptop and phone layouts verified by CSS structure + tests, not by
  a real-device screenshot in this build (no browser in builder). Owner
  phone/laptop visual check still needed.
- Live Google/Meta data not connected; spend is manual entry.

## Frontend engineer polish (31 Dec)
Skills applied: frontend_design (boldness in hero only, plain copy), ui_ux_pro_max_design (44px targets, 16px base, contrast, focus), unslop_gate (removed duplicate nav/chrome, caps/middot tells, identical-card emphasis). No skill scripts run — rules applied manually, honestly.
Fixes: hero+KPIs only on Overview (~500px reclaimed on other tabs), duplicate segmented nav/profile/date/sidebar snapshot removed, compact spacing/KPI, focus ring visible on black, real forms (Enter submits), phone validation, bell count announced, input borders >=3:1, no card hover lift, fade-only motion, 1150px breakpoint, phone title 28px.
NOT VERIFIED: real-device screenshot 1280/390 in this environment.
