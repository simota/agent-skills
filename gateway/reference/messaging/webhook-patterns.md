# Webhook Patterns

> Completion webhooks from unattended agent runs follow the same signing, replay-protection, and idempotency rules as any other production webhook. Pair them with the receivers in `mend/reference/safety-model.md` and the incident-postmortem hooks in `beacon/reference/incident-learning-postmortem.md`.

## Signature Verification

Verify the HMAC over the **raw body bytes** with a timing-safe comparison, before parsing.

### Platform-Specific Verification

| Platform | Header | Algorithm | Format |
|----------|--------|-----------|--------|
| Slack | `X-Slack-Signature` | HMAC-SHA256 | `v0=<hex>` with timestamp |
| Discord | `X-Signature-Ed25519` | Ed25519 | Hex signature + timestamp |
| Stripe | `Stripe-Signature` | HMAC-SHA256 | `t=<ts>,v1=<hex>` |
| GitHub | `X-Hub-Signature-256` | HMAC-SHA256 | `sha256=<hex>` |
| Telegram | `X-Telegram-Bot-Api-Secret-Token` | Shared secret token | Header equals the `setWebhook` secret |
| LINE | `X-Line-Signature` | HMAC-SHA256 | Base64 |
| WhatsApp | `X-Hub-Signature-256` | HMAC-SHA256 | `sha256=<hex>` |

Slack signs `v0:<timestamp>:<body>`. Reject any request older than 5 minutes.

## Idempotency

Key on the provider event ID, store the result with a 24-hour TTL, and return the stored result on a duplicate.

## Retry Strategy

Defaults: 3 retries, 1s base, 30s cap, full jitter.

### Retry Decision Matrix

| Error Type | Retry? | Strategy |
|-----------|--------|----------|
| 2xx | No | Success |
| 400 Bad Request | No | Fix payload |
| 401 Unauthorized | No | Refresh token, retry once |
| 403 Forbidden | No | Check permissions |
| 404 Not Found | No | Fix endpoint |
| 408 Timeout | Yes | Exponential backoff |
| 429 Too Many Requests | Yes | Respect Retry-After header |
| 500 Server Error | Yes | Exponential backoff |
| 502/503/504 | Yes | Exponential backoff |
| Network Error | Yes | Exponential backoff |
| DNS Error | No | Fix configuration |

## Dead Letter Queue (DLQ)

Each entry keeps the original event, error, attempt count, first/last failure time, platform, event type, and webhook ID. The queue supports peek, retry, discard, and per-platform stats.

## Webhook Handler Middleware Chain

Order: signature verification → timestamp validation → per-source rate limit → idempotency check → parse and normalize → route to handler → error handling and DLQ.

## Webhook Health & Monitoring

Track received, processed, failed, deduplicated, average latency, and DLQ size. Report `healthy | degraded | unhealthy` overall, and connection state, last event time, and error rate per platform.
