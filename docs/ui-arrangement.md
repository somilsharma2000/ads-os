# UI Arrangement — Placement, Accessibility, Benchmarks
Skills: ui_ux_pro_max_design (accessibility/touch/typography priority), frontend_design (ek visual language), unslop_gate (koi control bina wajah move nahi).

## Section order (importance ke hisaab se) — audit PASS
1. Budget Guard — paisa sabse pehle dikhe, cap alert turant.
2. Lead Scoring — roz ka main kaam.
3. Report — result ka sach.
4. Approval Queue — owner faisla.
5. Competitor Watch — hafte ka kaam.
6. Tools — kabhi-kabhi.
7. Data — sample/clear, sabse neeche (galti se dabne ka risk kam).
Bottom nav wahi order follow karta hai. Order badalna ho to pehle wajah likho (unslop rule).

## Placement rules
- Primary action har section mein form ke turant neeche, full-width mobile par.
- Thumb zone: main button neeche ke hisse mein, bottom nav 56px, content nav ke neeche nahi chhupta (120px padding + safe-area).
- Spacing scale: 8px base, card gap 16px, section padding 16–20px.
- Alignment: sab left-aligned, number tabular (jump nahi), ek column mobile, max-width desktop.
- Destructive action (data clear) sabse neeche, primary se door.

## Accessibility checklist + benchmark
| Check | Benchmark | Status |
|---|---|---|
| Contrast | text 4.5:1 minimum | muted text #c9bfa8 on black, pass-level |
| Tap target | 44px+ (hum 48px) | Pass |
| Focus visible | 3px outline | Pass |
| Labels | har input label se juda | 21/21 linked |
| Aria | landmarks, aria-live, progressbar | 8 live regions |
| Font size | body 16px, min 13px | Pass, iOS zoom nahi |
| Motion | 150–350ms, reduced-motion respect | Pass |
| Error | field ke paas, role=alert, focus wahi | Pass |
| Empty state | saaf message, fake data nahi | Pass |
| Real device check | 390px phone screenshot | NOT VERIFIED — owner check baki |
