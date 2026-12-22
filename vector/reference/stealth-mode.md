# Stealth Mode (Anti-Detection within ToS-Compliant Boundaries)

Reference for Vector's `stealth` recipe. Covers TLS / JA3 / JA4 fingerprinting, behavioral humanization, residential proxy rotation, and major anti-bot system handling (Cloudflare, Akamai, PerimeterX, DataDome).

> **Authorization Gate**: Stealth mode is for legitimate research, accessibility-tool building, or monitoring of services where automation is permitted. Refuse to apply stealth techniques when (a) target ToS prohibits automation, (b) intent is bypassing rate limits / paywall / CAPTCHA, or (c) the user cannot articulate authorization. ToS verification is mandatory before deployment.

---

## 1. Authorization Checklist (Required before applying any stealth technique)

| Check | Requirement |
|---|---|
| ToS reviewed | Read site ToS / robots.txt / opt-out signals |
| Automation permitted? | Explicit allow / silent on automation / explicit deny |
| Use case justification | Research / accessibility / monitoring / authorized pentesting |
| Rate-limit respect | Stay within published limits (or much below if undocumented) |
| Personal data scope | None / aggregate-only / authorized PII handling |
| User authority | User has the right to operate against this domain |

**Refuse** when ToS deny is explicit OR user cannot articulate authorization. Document refusal in `.vector/refusal-log.md`.

---

## 2. Fingerprinting Surfaces

### TLS Fingerprinting (JA3 / JA4)
- Modern anti-bot systems (Cloudflare Bot Management, Akamai Bot Manager, F5 Distributed Cloud) hash TLS ClientHello: cipher order, extensions, supported groups, signature algorithms.
- **Headless Chromium TLS fingerprint differs from real Chrome** — even with custom UA, JA4 reveals automation.
- Mitigation: `curl-impersonate`, `tls-client` (Go), `playwright-extra` with stealth plugin, or run via real Chrome binary (not headless-shell).

### HTTP/2 Fingerprinting (Akamai HTTP/2 fingerprint)
- Frame ordering, settings frame parameters, window updates, header pseudo-header order
- Less commonly fingerprinted but some sophisticated systems (Akamai Bot Manager Premium) use it.

### Browser fingerprinting (canvas, WebGL, fonts, audio context)
- Site-side JS reads:
  - `navigator.webdriver` (must be `false`)
  - `navigator.plugins`, `navigator.languages`, `navigator.platform`
  - WebGL renderer/vendor strings (`UNMASKED_VENDOR_WEBGL`)
  - Canvas-rendered text hashes
  - AudioContext fingerprint
  - Font enumeration via measureText
- Mitigation: `playwright-extra` + `puppeteer-extra-plugin-stealth` patches most of these.

### Behavioral fingerprinting
- Mouse trajectory (straight line vs Bézier curve)
- Click dwell time (50-150ms human; 0-10ms bot)
- Scroll pattern (smooth inertia vs jump)
- Keystroke cadence (variance)
- Time-of-day patterns (24/7 = bot)

---

## 3. Behavioral Humanization

- Mouse: curved path in about 25 steps, 8-20ms apart.
- Hover-to-click dwell: 80-200ms.
- Request delay: jitter the base interval by 20-50%, never a fixed sleep.
- Scroll: 8-12 chunks with 40-120ms pauses.

---

## 4. Residential Proxy Rotation

### Proxy types (in order of detection difficulty)

| Type | Cost | Detection by sophisticated systems |
|---|---|---|
| Datacenter (AWS/GCP/DO IPs) | $ | Trivial — IP reputation databases flag instantly |
| ISP / static residential | $$ | Moderate — clean but reused across customers |
| Rotating residential | $$$ | Hard — real consumer IPs, geo-distributed |
| Mobile (4G/5G NAT) | $$$$ | Hardest — millions of users behind same IP |

### Rotation strategies
- **Per-request** (highest stealth, breaks session continuity — only for stateless reads)
- **Per-session** (one IP per browser context — preferred for logged-in flows)
- **Sticky** (same IP for N minutes, then rotate — middle ground)

### Geo-matching
- IP geo should match: target language, timezone (`Intl.DateTimeFormat().resolvedOptions().timeZone`), `navigator.language`, currency in cookies
- Mismatch (US IP + JST timezone + English UA) = automation signal

## 5. Anti-Bot System Handling

### Cloudflare (Turnstile, Bot Management)
- JS challenge: requires real JS execution + correct TLS fingerprint
- Turnstile (replacing reCAPTCHA): non-interactive widget, resolves via real browser + clean fingerprint
- 5-second JS check ("Checking your browser..."): handled by waiting `page.waitForLoadState('networkidle')`
- Bot Management score: aggregated from TLS + HTTP/2 + JS challenges + behavior — single signal failure tanks score
- **Bypass services**: FlareSolverr, ZenRows — use only with authorization

### Akamai Bot Manager
- Sensor data: collected via `/akam/11/...` POST with encoded device telemetry
- Sec-CH-UA client hints must be consistent (Chrome version + platform must align)
- Mouse + keyboard event ratio analyzed
- Mitigation: `playwright-extra-stealth` + behavioral humanization + residential IP

### PerimeterX / HUMAN
- Heavy canvas + WebGL fingerprinting
- Px sensor cookie required for subsequent requests
- Mitigation: full Chrome (not headless-shell), `playwright-extra-stealth`

### DataDome
- IP reputation + behavioral + JS challenge
- DataDome cookie required after CAPTCHA solve
- Mitigation: residential proxy + CAPTCHA-solver service for logged-in flows (with authorization)

### CAPTCHA solver (only with authorization)
- 2Captcha, Anti-Captcha, CapMonster Cloud
- $0.5-3 per solve depending on type
- **Never use to bypass anti-fraud** — only for accessibility (vision-impaired user proxy) or authorized testing

---

## 6. Playwright Stealth Setup

- `playwright-extra` with `puppeteer-extra-plugin-stealth`.
- Playwright's default headless run uses `chromium-headless-shell`. Launch with `channel: 'chromium'` for the real browser's headless mode; `headless` takes a boolean only. [Source: [Playwright browsers](https://playwright.dev/docs/browsers)]
- Leave the UA matching the actual binary version. A UA that claims another version contradicts the client hints and feature set.
- Keep locale, timezone, geolocation, and proxy country consistent, with one identity per context.

---

## 7. Detection Self-Test

Before deploying to production, validate stealth:
- Run against `https://bot.sannysoft.com/` — most checks should be green
- Run against `https://abrahamjuliot.github.io/creepjs/` — score should be in human range
- Use `intoli.com/blog/not-possible-to-block-chrome-headless` as historical reference

---

## 8. Decision Walkthrough Template

```
Target: ____________________
ToS check: allowed / silent / denied
robots.txt: allowed / denied
Authorization: ___________ (research / accessibility / monitoring / pentesting / OTHER → REFUSE)

Anti-bot detected: Cloudflare / Akamai / PerimeterX / DataDome / Custom / None
Bot score self-test: ___ / 100 (creepjs)

Mitigation stack:
  □ playwright-extra + StealthPlugin
  □ Full Chromium (not headless-shell)
  □ Residential proxy (provider: ____, geo: ____)
  □ Behavioral humanization (mouse curve, jitter, dwell)
  □ Geo-consistent locale + timezone + UA
  □ Per-session IP / cookie isolation

Rate limit:
  Documented: ____ req/min
  Applied: ____ req/min (≤ 50% of documented)
  Backoff on 429: exponential + jitter

Logging:
  Refusal/exception log: .vector/refusal-log.md
  Request log: .vector/stealth-runs/<date>.jsonl
```
