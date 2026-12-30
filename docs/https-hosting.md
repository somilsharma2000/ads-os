# HTTPS Hosting — Ads OS Backend Public Karne Ka Sahi Tareeka

Sach pehle: backend abhi local server hai. Public internet par seedha
`ADSOS_HOST=0.0.0.0` karke mat kholo — token HTTP par saaf dikhega.
Sahi tareeka: backend sirf localhost par, saamne HTTPS reverse proxy
(Caddy sabse aasan — certificate apne aap banata/renew karta hai).

## Zaroori cheezein (owner ke paas)
- Ek chhota server/VPS ya hamesha chalu computer.
- Ek domain/subdomain, example `os.example.com`, DNS server ki taraf.
- Secrets env mein, repo mein kabhi nahi: `ADSOS_TOKEN`,
  webhook secrets, provider tokens.

## Option A — Caddy (recommended)
Config ready hai: `deploy/Caddyfile.example`
1. Caddy install karo, example ko `/etc/caddy/Caddyfile` mein rakho,
   domain apna likho.
2. Backend chalao (systemd unit `deploy/ads-os.service.example`):
   `ADSOS_TOKEN=<secret> ADSOS_HOST=127.0.0.1 ADSOS_PORT=8787 python3 -m backend.app`
3. Worker alag service: `deploy/ads-os-worker.service.example`
   (`python3 -m backend.worker --interval 30`).
4. Dashboard mein Backend URL `https://os.example.com` likho.
   CORS band karne ke liye env: `ADSOS_CORS_ORIGIN=https://somilsharma2000.github.io`

## Option B — Nginx + Certbot
Config: `deploy/nginx.example.conf`. Certificate Certbot se, renew cron se.
Caddy se zyada haath ka kaam hai, isliye pehla option behtar hai.

## Security checklist (public karne se pehle)
- [ ] HTTPS chal raha hai, HTTP apne aap HTTPS par ja raha hai.
- [ ] `ADSOS_TOKEN` lamba random secret hai, chat/repo mein nahi gaya.
- [ ] Backend port (8787) bahar se band hai, sirf proxy andar ja sakta hai.
- [ ] `ADSOS_CORS_ORIGIN` sirf apne dashboard domain par set hai.
- [ ] Webhook secrets set hain; galat signature par 401 test ho gaya.
- [ ] Backup job chal raha hai aur restore test pass hai.
- [ ] Staff/client token alag hain; staff sirf apni assigned lead dekhta hai.

## NOT VERIFIED / baki
- Asal server/domain abhi nahi hai — ye guide + config ready hai, deploy
  owner ke server milne par hoga. Uptime alert Phase 2 hai.
- GitHub Pages dashboard HTTPS hai, lekin backend HTTPS bina sync nahi hoga
  (browser mixed-content rokega) — ye sahi suraksha hai, bug nahi.
