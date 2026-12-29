# CRM Pipeline + Scoring
Owner: Muse · Phase: see docs/roadmap.md
## Purpose
Lead ko booking aur paise tak track karna.
## Inputs
Lead entries, call outcome, booking, revenue.
## Outputs
Stages: New→Contacted→Booked→Visited→Review Asked→Repeat/Lost; score 0–100 + reason; HOT/WARM/COLD.
## Procedure
1. Ek line, 5 cheez: naam, number, poochha kya, booking haan/na, paisa.
2. Score: aaj chahiye? service clear? price ok? area paas? + reason likho.
3. Response time record: lead time, jawab time.
4. Entry adhoori = report par data-adhoora flag.
## Gates (never skip)
Sheet pehle; CRM tab jab sheet chhoti pade + maintainer ho.
## Benchmarks / thresholds
Call→booking rate pehle 30 din measure; benchmark missing hai.
