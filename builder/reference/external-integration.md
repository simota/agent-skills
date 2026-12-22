# External API Integration Reference

Purpose: Build production-grade integration with third-party APIs. Sandbox-first, secure secret handling, vendor-aware retry/backoff, webhook verification, and failure-mode tested.

## Integration Checklist

Before writing any integration code:

- [ ] Sandbox / test account set up (never prototype against prod)
- [ ] Secrets stored outside repo (env vars / Vault / AWS SM / Doppler)
- [ ] API spec (OpenAPI / docs) reviewed for rate limits, auth, idempotency, pagination
- [ ] Webhook endpoint required? signature verification pattern identified
- [ ] Vendor-specific quirks documented (known retry semantics, error codes)
- [ ] Failure modes enumerated: timeout, rate limit, 5xx, partial success, retry storm

## Stage 1: Sandbox Prototype

All integration work starts in sandbox. Never test against production keys. Reject a live-mode key at startup outside production where the vendor marks it (Stripe `sk_live_*`); otherwise use a separate sub-account, OAuth app, or cloud account.

## Stage 2: Retry / Backoff

| Status | Retry? | Strategy |
|--------|--------|----------|
| 2xx | never | success |
| 4xx (except 408, 425, 429) | never | client error, fail immediately |
| 408, 425 | yes | client retry with exponential backoff |
| 429 | yes | respect `Retry-After` header, then exponential |
| 500, 502, 503, 504 | yes | exponential backoff + jitter, max 5 retries |
| Network error | yes | exponential backoff + jitter, max 5 retries |

Defaults: 30 s request timeout, base 1 s doubling to a 30 s cap, 0-25% jitter. Retry a mutation only with an idempotency key.

Derive the idempotency key from the business operation (`charge-<orderId>`). It stays the same across retries: a key that contains the attempt number or a fresh UUID per call charges twice.

## Stage 3: Webhook Verification

Verifying signatures is **mandatory**.

- Verify against the raw request body, before any JSON parser runs.
- Compare with a constant-time function, never `===`. `timingSafeEqual` throws on unequal lengths, so check the length first.
- Reject timestamps outside the vendor's tolerance window.
- Deduplicate by event ID with an atomic insert. A read-then-write check lets two concurrent deliveries both pass.
- Acknowledge fast and process asynchronously when handling is slow.

## Stage 4: Failure-Mode Tests

| Scenario | How to test |
|----------|-------------|
| 500 then success | mock server returns 500 once, then 200 |
| Timeout | mock server delays > timeout |
| 429 with Retry-After | mock returns 429 with header |
| Network error | use `nock.disableNetConnect()` or offline harness |
| Partial success | mock returns 200 but `items[2].status === 'failed'` |
| Webhook replay | send same payload twice, assert idempotent |
| Invalid signature | send tampered payload |
| Clock skew | send old timestamp (past tolerance window) |

## Stage 5: Observability

Every integration must emit:
- Request count by vendor + endpoint
- Latency p50/p95/p99
- Error rate by status category (4xx / 5xx / network / timeout)
- Rate limit consumption (if vendor reports headers)
- Retry count per operation
- Circuit breaker state (if used)

Log fields (PII-safe): `vendor`, `endpoint`, `status`, `latency_ms`, `retries`, `idempotency_key`, `request_id`. Never log full request/response bodies without PII scrubbing.

## Vendor-Specific Gotchas

| Vendor | Quirk |
|--------|-------|
| Stripe | v1 idempotency keys are removed once they are at least 24h old; reuse with different parameters is an error; webhook timestamp tolerance 5 min |
| Twilio | messages have segments (SMS > 160 chars); cost varies |
| GitHub | rate limit tied to auth method (unauth 60/h, app-installation up to 15k/h) |
| Slack | rate limits per-workspace, per-method; wait time is in the `Retry-After` header |
| OpenAI | RPM + TPM (tokens-per-minute) limits; 429 can mean either |
| AWS | exponential backoff w/ jitter built into SDKs; still cap at max attempts |
| Google (OAuth) | refresh token rotation; handle `invalid_grant` re-auth flow |
| Shopify | GraphQL Admin limits by query cost per plan. REST Admin is legacy: leaky bucket of 40 requests per app per store, refilled at 2/s (400 and 20/s on Plus) |

## Handoff

- **Gateway**: if this integration's internal API needs to be exposed downstream
- **Crypt**: if signature/token handling needs review
- **Sentinel**: secret-scanning before commit
- **Beacon**: observability dashboard for the new integration
- **Radar**: failure-mode test suite
- **Guardian**: PR preparation with vendor credentials checklist
