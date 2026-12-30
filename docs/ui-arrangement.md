# UI Arrangement — Placement, Accessibility, Benchmarks
Skills: ui_ux_pro_max_design (accessibility/touch/typography priority), frontend_design (ek visual language), unslop_gate (koi control bina wajah move nahi).

## Section order (importance ke hisaab se)
1. Budget Guard — paisa sabse pehle dikhe, cap alert turant.
2. Lead Scoring — roz ka main kaam.
3. Report — result ka sach.
4. Approval Queue — owner faisla.
5. Competitor Watch — hafte ka kaam.
6. Tools — kabhi-kabhi.
7. Data — sample/clear, sabse neeche (galti se dabne ka risk kam).
Bottom nav 4 tab hai: Home (Budget+Report), Leads, Approval, Aur (Competitor+Tools+Connections+Data). Order badalna ho to pehle wajah likho (unslop rule).

## Placement rules
- Primary action har section mein form ke turant neeche, full-width mobile par.
- Thumb zone: main button neeche ke hisse mein, bottom nav 62px, content nav ke neeche nahi chhupta (132px padding + safe-area).
- Spacing scale: 8px base, card gap 14px, section padding 16–20px.
- Alignment: sab left-aligned, number tabular (jump nahi), ek column mobile, max-width desktop.
- Destructive action (data clear) sabse neeche, primary se door.

## Accessibility checklist + benchmark
| Check | Benchmark | Status |
|---|---|---|
| Contrast | text 4.5:1 minimum | muted text #c9bfa8 on black, pass-level |
| Tap target | 44px+ (main 50px, chhote button 44px) | Pass |
| Focus visible | 3px outline | Pass |
| Labels | har input label se juda | 23/23 linked |
| Aria | landmarks, tab pattern, progressbar valuetext | Pass (code read) |
| Font size | body 16px, sabse chhota 11px score label | Pass, iOS zoom nahi |
| Motion | 150–450ms, reduced-motion CSS+JS respect | Pass |
| Error | field ke paas, role=alert, focus wahi | Pass |
| Empty state | saaf message, fake data nahi | Pass |
| Real device check | 390px phone screenshot | NOT VERIFIED — owner check baki |

## Professional polish pass (30 Dec 2026)
- Header: date + brand, KPI hierarchy (paisa card gold border), score badge par stage shabd (garam/beech/thandi).
- Nav: SVG icon + label, tab semantics (role=tab, arrow key), Approval par pending badge.
- Primary button full-width, destructive action alag rang aur door.
- Safety UX: sample load se pehle confirm (asal data overwrite rok), purani date ka kharch stale warning + reset, lead delete confirm ke saath, kharab saved data par schema guard.
- Copy: Hinglish simple, har form par help/error, empty state mein next step.
- Landing: Hinglish, 4 feature card, bada CTA. Favicon + theme-color dono page par.
- Real-device 390px screenshot ab bhi NOT VERIFIED — owner phone check baki.

- Checker FAIL ke baad fix (30 Dec): token URL exact-host check, score XSS guard, KPI sirf aaj ki lead/booking, approval text poora wrap, stale date KPI par bhi, data export backup, corrupt data backup.
