# Negative Keyword Gates
Owner: Muse · Phase: see docs/roadmap.md
## Purpose
Waste search band karo, asli buyer kabhi band na ho.
## Inputs
Search terms, allow-list, history.
## Outputs
Themed negative lists, gate evidence log.
## Procedure
Gate1 buyer-intent: asli customer type kar sakta hai? to block nahi.
Gate2 allow-list collision: price/near me/area/service hai? to broad block nahi.
Gate3 history: kabhi call/booking aaya? to block nahi.
Gate4 scope: sahi level + match type hai?
## Gates (never skip)
Ek gate fail = term ship nahi. 7 din baad re-check, rollback ready.
## Benchmarks / thresholds
Negatives day-1, update weekly.
