# Resilience Patterns Reference

Purpose: Use this file for resilience-pattern verification, especially retry, timeout, circuit-breaker, bulkhead, and fallback behavior.

## Circuit Breaker

### Parameters

| Parameter | Meaning | Typical value |
| --- | --- | --- |
| Failure threshold | failures required to open | `5` failures in `60s` |
| Success threshold | successes required to close | `3` consecutive |
| Recovery timeout | time spent OPEN | `30-60s` |
| Half-open limit | probes allowed in HALF-OPEN | `1-3` requests |

## Retry Patterns

### Decision Matrix

| Error type | Retry? | Strategy |
| --- | --- | --- |
| `4xx` | No, except `429` | none |
| `429` | Yes | respect `Retry-After` |
| `500` | Maybe `1-2` times | exponential backoff |
| `502/503/504` | Yes | exponential backoff + jitter |
| Connection timeout | Yes | exponential backoff |
| Connection refused | No | favor circuit breaker |
| DNS resolution | Yes once | short delay |

Defaults: 3 retries, base delay 1s, max delay 30s, jitter ×0.5–1.5.

## Bulkhead

### Sizing Formula

```text
Pool size = target_rps × p99_latency_seconds × safety_margin

Example:
100 RPS × 0.5s × 2 = 100
```

## Verification Checklist

```markdown
## Circuit Breaker Tests
- [ ] Opens after threshold
- [ ] Rejects while OPEN
- [ ] Moves to HALF-OPEN after timeout
- [ ] Closes after success threshold
- [ ] Re-opens on HALF-OPEN failure
- [ ] Exposes state metrics

## Retry Tests
- [ ] Retries only retryable errors
- [ ] Respects retry limit
- [ ] Applies backoff and jitter
- [ ] Total timeout bounds all retries

## Bulkhead Tests
- [ ] Limits concurrency per dependency
- [ ] Rejects excess work
- [ ] Failure in one bulkhead does not affect others
- [ ] Exposes active, queued, and rejected metrics

## Combined Pattern Tests
- [ ] Retry -> Circuit Breaker -> Fallback works
- [ ] Retries count toward breaker thresholds
- [ ] Fallback activates when circuit is OPEN
```
