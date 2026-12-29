# Architecture
## Flow
Research → Campaign build (paused) → Launch gates → Lead capture →
CRM pipeline + scoring → Follow-up → Review ask → Reporting →
Analysis → Improvement → wapas Research. Har write par approval queue.

## Layers
1. **Brain layer:** foundation context (niche pack + config) — price, area, rules ek jagah.
2. **Skill layer:** skills/ ke module, har ek procedure+gates+benchmark.
3. **Data layer:** lead register (sheet pehle, CRM jab sheet chhoti pade).
4. **Automation layer:** Phase 1 manual/semi; Phase 2 official WhatsApp API + Chatwoot + CRM; Phase 3 GBP API + offline upload.
5. **Safety layer:** safe-change protocol, negative gates, budget alerts, spam filter.

## Tool verdicts (repo hunt se, pattern only)
- Adopt pattern: audit skills, gated-write, Meta analyzer, call reporting, official WhatsApp API, Espo/Frappe CRM (maintainer ke saath), review QR pattern.
- Reference only: hosted audit tools, Ad Library MCP, Trends, OpenGMB, Metabase/Evidence, n8n glue.
- Reject: unofficial WhatsApp (ban risk), scraping, hosted connector bina security audit, AGPL code copy, bulk calling/blast.
- Koi repo cover nahi karta: mature review automation, Jaipur spa data, call→booking sach, safe competitor watch, automatic budget alert (API token tak manual).
