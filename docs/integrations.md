# Integrations — Connections Hub Design

## Sach pehle (honest status)
- Registry + webhook receiver + retry queue **ban gaya, tests pass** (`backend/integrations.py`).
- Koi live API abhi **juda nahi hai**. Google/Meta/GBP/WhatsApp sab approval/token ke baad judega.
- Status khud `connected` kabhi nahi banta. Env bharne se sirf `pending` hota hai.
  `connected` tabhi, jab live verify test asal mein pass ho.
- Repo mein koi real credential nahi hai, kabhi hoga bhi nahi. Sirf env var ke **naam** hain.

## Connections hub design
- Ek jagah saare connectors: `GET /integrations` (owner token chahiye).
  Har connector ke saath: naam, auth type, chahiye approvals, env naam + present/missing
  (value kabhi bahar nahi), capabilities read/write, rate limit, status, last error.
- Status ke 4 hi matlab hain:
  - `not_connected` — kuch set nahi.
  - `pending` — kuch/sab env set hai, live verify baki hai, ya approval ka wait hai.
  - `connected` — live verify pass (manual/code set karega, auto nahi).
  - `error` — juda tha, ab fail ho raha hai (last_error mein wajah).
- Tables (SQLite, `backend/integrations.py` khud banata hai):
  - `integrations` — connector status + last error + last check time.
  - `webhook_events` — har aaya event ka log (provider, type, signature sahi/galat, status).
  - `webhook_queue` — kaam ki line: pending → done, fail ho to retry, 5 baar fail = dead.
- Dashboard par hub aise dikhega (Phase 2 UI): har connector ek card, status ka rang,
  "kya baki hai" list approvals se, connect button tabhi jab owner ready ho.

## Har connector — connect kaise karein (step-by-step)

### 1. Google Ads (Phase 2)
1. Google Ads account mein API Center se **developer token** maango (Basic Access approval lagega).
2. Google Cloud project banao, Google Ads API enable karo, OAuth client banao.
3. Owner apne Google account se consent dega → refresh token milega.
4. Env set karo: `GOOGLE_ADS_DEVELOPER_TOKEN`, `GOOGLE_ADS_CLIENT_ID`,
   `GOOGLE_ADS_CLIENT_SECRET`, `GOOGLE_ADS_REFRESH_TOKEN`, `GOOGLE_ADS_CUSTOMER_ID`.
5. Verify test: sirf read — campaign list + aaj ka spend. Pass ho tab `connected`.
6. Write (budget/pause) hamesha approval gate ke baad, seedha kabhi nahi.

### 2. Meta Ads (Phase 2)
1. Meta app banao, Business Manager se ad account jodo.
2. **App Review** mein `ads_management` / `ads_read` permission lo.
3. Long-lived access token banao. Env: `META_APP_ID`, `META_APP_SECRET`,
   `META_ACCESS_TOKEN`, `META_AD_ACCOUNT_ID`.
4. Verify: read-only campaign/spend check. Campaign banana hamesha PAUSED + approval gate.
5. Pehle chhota test budget (₹300–500/day plan), Google ke baad hi.

### 3. Google Business Profile — GBP (Phase 3)
1. Pehle profile **verified** ho (video verification owner client par karega).
2. GBP API **Basic Access** maango — verified profile 60+ din purana + website listed chahiye.
3. OAuth consent owner account se. Env: `GBP_CLIENT_ID`, `GBP_CLIENT_SECRET`,
   `GBP_REFRESH_TOKEN`, `GBP_LOCATION_ID`.
4. Review reply auto-post nahi hoga: pehle draft, human approval, phir post.
5. GBP ka webhook nahi hota — naye review ke liye polling (time-time par check) hoga.
   Q&A API band ho chuki hai, uspar koi plan nahi.

### 4. GA4 (Phase 2, sirf read)
1. Google Cloud project mein Analytics Data API enable karo.
2. GA4 property par usi account/service account ko Viewer access do.
3. Env: `GA4_PROPERTY_ID`, `GA4_CREDENTIALS_PATH` (file ka path, file repo ke bahar).
4. Write capability jaan-boojh kar khaali hai — Analytics mein hum kuch badlenge nahi.

### 5. WhatsApp Cloud API (Phase 2, official hi)
1. Meta app + WhatsApp Business Account (WABA) banao.
2. Business number register karo, display name approval lo.
3. Webhook URL Meta mein set karo: `POST /webhooks/whatsapp_cloud`,
   verify token env `ADSOS_WEBHOOK_VERIFY_TOKEN` se match hona chahiye (GET challenge).
4. Env: `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_WABA_ID`.
5. 24 ghante window ke bahar sirf **approved template** + customer **opt-in** par message.
   Bina opt-in broadcast kabhi nahi. Unofficial WhatsApp API kabhi nahi (number ban risk).

### 6. CRM (Phase 3)
1. CRM admin se API user/key lo (Espo/Frappe jo bhi final ho).
2. Kaunsi fields sync hongi, owner se likhit mein tay karo.
3. Env: `CRM_BASE_URL`, `CRM_API_KEY`.
4. Lead push + status sync queue se hoga, taaki CRM down ho to lead khoye nahi.

### 7. Google Sheets (Phase 2)
1. Sheets API enable karo, sheet service account ke saath share karo.
2. Env: `GOOGLE_SHEETS_SPREADSHEET_ID`, `GOOGLE_SHEETS_CREDENTIALS_PATH`.
3. Sheet sirf report/backup ke liye hai. Main database SQLite hi rahega.

### 8. Webhooks In (Phase 1 — ready hai)
1. Secret banao (lamba random), env mein rakho: `ADSOS_WEBHOOK_SECRET_WEBHOOKS_IN`
   (ya sab providers ke liye ek `ADSOS_WEBHOOK_SECRET`).
2. Bhejne wale system ko URL do: `POST /webhooks/webhooks_in` (ya provider naam wala).
3. Bhejne wala har payload ko HMAC-SHA256 se sign kare, header `X-AdsOS-Signature: sha256=<hex>`
   (Meta style `X-Hub-Signature-256` bhi chalta hai).
4. Secret set na ho to server **503** dega aur kuch accept nahi karega — jaan-boojh kar.

### 9. Webhooks Out (Phase 2)
1. Receiving system ka URL + secret owner dega. Env: `ADSOS_WEBHOOK_OUT_URL`,
   `ADSOS_WEBHOOK_OUT_SECRET`.
2. Event queue mein jayega, signed (`sha256=<hex>`) bheja jayega, fail ho to retry.
3. Bhejna wala worker abhi nahi bana — queue + signing ready hai, HTTP sender Phase 2.

## Auth flow (sab connectors ka common pattern)
1. Owner approval/token deta hai — chat mein password/token **kabhi nahi**, sirf env/secret jagah.
2. Env set → status `pending`.
3. Read-only verify test chalao (jaise campaign list). Pass → `connected`, fail → `error` + wajah.
4. Write action hamesha: propose → owner approval → phir execute → audit log.
5. Token expire/revoke ho to status `error`, chup-chaap fail nahi — dashboard par dikhega.

## Webhook events list
| Provider | Events | Matlab |
|---|---|---|
| whatsapp_cloud | `messages`, `message_status` | customer message / delivered-read status |
| meta_ads | `leadgen`, `ad_account_update` | Meta lead form lead / account badlav |
| google_ads | `lead_form_submission` | Google lead form lead |
| crm | `lead_created`, `lead_updated`, `booking_confirmed` | CRM mein badlav |
| webhooks_in | `lead_created`, `booking_confirmed`, `payment_received`, `custom` | generic system se |
| webhooks_out (hum bhejenge) | `lead_created`, `lead_qualified`, `booking_confirmed`, `budget_watch`, `budget_alert`, `budget_stop`, `approval_pending` | bahar wale system ko khabar |

GBP, GA4, Sheets ka webhook nahi hai — unke liye polling/read hoga. Unke naam par
webhook POST aaye to server 404 dega (test mein pakda gaya hai).

## Webhook receiver — kaam kaise karta hai
1. `POST /webhooks/<provider>` — owner token nahi lagta (provider bhej hi nahi sakta),
   auth = HMAC signature. Galat signature = **401**, payload save nahi hota, sirf hash log.
2. Sahi signature = event log (`webhook_events`) + queue job (`webhook_queue`), jawab **202**.
   Kaam turant nahi hota — queue se hoga, taaki provider ko jaldi jawab mile aur retry duplicate na banaye.
3. Duplicate event (wahi provider + wahi event id) dobara queue nahi hota, jawab 200 `duplicate`.
4. Payload limit 256 KB. Unknown provider 404.
5. Queue retry: fail → 30s, 60s, 120s, 240s backoff, kul 5 try, phir `dead` + event `failed`.
   Dead job chhupa nahi rahega — log mein dikhega, owner decide karega.
6. Meta/WhatsApp verification: `GET /webhooks/<provider>?hub.mode=subscribe&hub.verify_token=...&hub.challenge=...`
   — token match ho tabhi challenge wapas, warna 403.
7. Event log dekhna: `GET /webhooks/events` (owner token chahiye, payload nahi dikhta, sirf summary).

## Security rules
- Secret sirf env mein. Repo, chat, dashboard, log — kahin nahi. `/integrations` sirf
  env ke naam aur present/missing batata hai, value kabhi nahi (test se pakda gaya).
- Signature check constant-time (`hmac.compare_digest`) — timing attack se bachaav.
- Bina secret set kiye webhook band (503). "Baad mein security laga lenge" wala mode nahi hai.
- Galat signature wala payload save nahi hota (hamlaawar ka data DB mein nahi ghusega).
- Har write action approval gate + audit log ke peeche. Budget/pause/message seedha nahi.
- Rate limit: server 120/min/IP pehle se hai; har connector ka internal per-minute cap registry mein hai.
- Provider ki asal rate limit yahan **NOT VERIFIED** likhi hai — connect karte time official
  docs se check karke registry update karna hoga. Andaze se number nahi likha gaya.
- Public internet par server daalne se pehle HTTPS + reverse proxy zaroori hai
  (webhook URL public hoga, bina HTTPS signature ke saath payload bhi khula jayega).

## Honest limits (kya abhi nahi hai)
- Live API call ek bhi nahi hai — ye registry + webhook plumbing hai, connection nahi.
- Queue chalane wala worker/scheduler abhi nahi bana: `process_queue()` function ready hai,
  use time-time par chalana (cron/worker) Phase 2 ka kaam hai.
- Outgoing webhook ka HTTP sender abhi nahi bana (queue + signing ready).
- OAuth consent screen/flow ka code nahi hai — token owner haath se env mein daalega (Phase 2 mein flow).
- Ek owner token hai; staff/client alag login abhi nahi.
- Provider approvals (Google developer token, Meta app review, GBP Basic Access) mein
  din/hafte lag sakte hain — ye hamare haath mein nahi hai, pehle din se apply karna hoga.
