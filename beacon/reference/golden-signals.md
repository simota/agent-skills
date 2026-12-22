# Golden Signals / RED / USE Reference

Purpose: Before setting SLO targets, select WHAT to measure. `golden` is the signal-selection method that precedes `slo`. Apply Google SRE Golden Signals as the universal frame, then narrow to RED (request-driven) or USE (resource-driven) per component.

## Scope Boundary

- **Beacon `golden`**: SIGNAL SELECTION — which SLIs to measure, at which boundary, with which method (RED / USE). Output: SLI candidate list.
- **Beacon `slo`**: TARGET SETTING — given SLIs, set SLO percentage, time window, and error budget.
- **Beacon `dashboard`**: VISUALIZATION — render the signals picked here as RED/USE panels.

Typical flow: `golden` → `slo` → `alerts` → `dashboard`. Skipping `golden` leads to SLOs that measure convenient metrics rather than user-facing reliability.

## Signal Rules

- Every user-facing service has all four Golden Signals: latency, traffic, errors, saturation.
- Measure latency for successful and failed requests SEPARATELY. A fast-failing error bucket masks user-visible slowness.
- Errors include implicit failures (200 with wrong body, policy-violating responses) — not only HTTP 5xx.
- Saturation leads the others — a saturated service predicts future latency/error incidents.
- Emit duration as a histogram, never an average.
- RED covers traffic, errors, and latency; track saturation separately via USE on the service's resources.
- Apply USE per resource; do not conflate CPU-bound and I/O-bound saturation signals.
- Extract SLIs at the system boundary (user-facing endpoint), not from component internals (DB query time).

## Picking RED vs USE

| Component type | Method | Example |
|----------------|--------|---------|
| HTTP / gRPC / RPC service | RED | Checkout API, user-profile service |
| Message consumer | RED with "request" = message | Kafka consumer, SQS worker |
| Database (as a dependency) | RED (from caller) + USE (on the DB box) | Postgres, MySQL |
| Cache / queue / broker | USE primarily | Redis, RabbitMQ, Kafka broker |
| Compute host, container, pod | USE | K8s node, EC2, Lambda concurrency |
| Batch / scheduled job | RED per run + duration SLO | Nightly ETL |

For services that do both (API with background workers), define RED on the request path and USE on the shared resource pool.

## SLI Extraction Templates

Per endpoint (RED):

```
SLI: availability = count(status < 500) / count(total)
  window: 30d rolling
  boundary: edge ingress (user-facing)

SLI: latency = count(duration < 300ms) / count(total)
  window: 30d rolling
  percentile model: threshold-based (not p99 directly) — easier error budget math
  boundary: edge ingress
```

Per resource (USE):

```
SLI: CPU_saturation = count(runq_latency_ms > 10) / count(samples)
SLI: queue_saturation = count(queue_depth > threshold) / count(samples)
SLI: disk_errors = rate(disk_error_events)
```

## Output Shape

A `golden` deliverable is a table of SLI candidates, one row per (service × signal), ready to feed into `slo`:

| Service | Boundary | Signal | Method | SLI expression | Notes |
|---------|----------|--------|--------|----------------|-------|
| checkout-api | edge ingress | Availability | RED | `success / total` | excludes 4xx client errors |
| checkout-api | edge ingress | Latency | RED | `count(d<300ms)/total` | 300ms threshold from UX research |
| checkout-api | edge ingress | Traffic | RED | `rate(total)` | capacity-plan input |
| postgres-primary | resource | Saturation | USE | `connection_pool_saturation` | feeds auto-scaling |
| redis-cache | resource | Saturation | USE | `memory_pressure + evictions` | feeds cache-sizing |

## Cross-Links

- `slo` — consumes this SLI candidate list to set targets and error budgets.
- `alerts` — burn-rate alerts are defined on the SLIs picked here.
- `dashboard` — RED and USE panels visualize these signals.
- `capacity` — Traffic and Saturation signals feed the load model.
