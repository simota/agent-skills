# OpenTelemetry Best Practices & Distributed Tracing

> Beacon's instrumentation rules, semantic-convention policy, collector pipeline order, sampling, cardinality, cost, and GenAI trace contract. SDK setup and general tracing concepts are model-known.

---

## Instrumentation Strategy

| # | Practice | Importance |
|---|---------|------------|
| **OT-01** | **Auto-first, manual-second** — auto-instrumentation for immediate visibility, then manual spans for business-critical paths | Required |
| **OT-02** | **SDK initialization first** — before any application module import | Required |
| **OT-03** | **Always close spans** | Required |
| **OT-04** | **Add business attributes** (customer tier, order value) to auto-generated spans | Recommended |
| **OT-05** | **Record errors and state transitions as events** through the Logs API | Recommended |

OTel is deprecating the Span Events API (`Span.AddEvent`, `Span.RecordException`) in favour of log-based events; existing span-event data stays valid in OTLP. Specify log-based events for new instrumentation. [Source: opentelemetry.io/blog/2026/deprecating-span-events/]

---

## Semantic Conventions

Mandatory for all instrumentation — non-negotiable for cross-service correlation and vendor portability. Pin the semconv release in the spec (latest release: v1.46.0) and use the current attribute names:

| Area | Use | Superseded names still emitted by older instrumentation |
|---|---|---|
| HTTP | `http.request.method`, `http.response.status_code`, `http.route` | `http.method`, `http.status_code` |
| DB | `db.system.name`, `db.namespace`, `db.operation.name`, `db.query.text` | `db.system`, `db.name`, `db.operation`, `db.statement` |
| RPC | `rpc.system.name`, `rpc.method` (carries `Service/method`) | `rpc.system`, `rpc.service` |
| Messaging (development status) | `messaging.system`, `messaging.destination.name`, `messaging.operation.name` | `messaging.destination` |

- During an HTTP migration, set `OTEL_SEMCONV_STABILITY_OPT_IN=http/dup` for dual emission.
- Custom attributes: `app.*` prefix, `snake_case`, no abbreviations (`app.customer_tier`, `app.order_value`, `app.feature_flag`).
- GenAI conventions live in their own repository (`open-telemetry/semantic-conventions-genai`) and are at Development status.

---

## Span Naming

| Layer | Format | Example |
|-------|--------|---------|
| **HTTP server** | `{method} {route}` | `GET /api/users/:id` |
| **HTTP client** | `{method}` | `POST` |
| **Database** | `{db.query.summary}`, else `{db.operation.name} {target}` | `SELECT orders` |
| **Messaging** | `{messaging.operation.name} {destination}` | `publish orders.created` |
| **Business logic** | `{verb}_{noun}` | `validate_payment` |
| **External service** | `{service}.{operation}` | `stripe.create_charge` |

---

## Context Propagation

Use W3C Trace Context by default. The spec must cover HTTP clients and servers, message headers, async workers, and third-party calls; batch jobs create new root spans with links to their triggers. Never put sensitive information in Baggage: it propagates to every downstream service.

---

## Collector

Deployment: sidecar agent (small), gateway (medium, SPOF risk), agent + gateway (large, recommended).

Processor order:

1. **memory_limiter** — must be first
2. **enrichment** (`k8sattributes`, resource)
3. **sampling, filter/transform** (PII redaction, filtering)
4. **batching** — last

The `batch` processor is deprecated since 2026-11-24. Specify exporter-level `sending_queue.batch` and drop `batch` from the pipeline; use the `queue_batch` processor only when batching must happen before another processor or be shared across exporters. [Source: opentelemetry.io/blog/2026/collector-batching-migration/]

Operational requirements:

- Minimum 4GB node memory for graceful shutdown; use `nodeAffinity` to keep Collectors off small nodes
- Version-lock Operator, Collector, and Target Allocator together
- Monitor `otelcol_receiver_refused_metric_points_total` (non-zero = data loss)
- Telemetry must not affect application availability

---

## Sampling

Tail-based in the Collector for production; head sampling only in dev environments.

| Policy | Rate |
|---|---|
| Errors | 100% |
| Slow requests (threshold 2000 ms) | 100% |
| Critical endpoints (payments, auth) | 100% |
| Successful baseline | 10%, adjusted to cost constraints |

Generate RED metrics and dependency maps **before** sampling, with the `span_metrics` and `service_graph` connectors (the old names `spanmetrics` / `servicegraph` are renamed).

---

## Trace Analysis Patterns

| Pattern | What to Look For | Action |
|---------|-----------------|--------|
| **Long spans** | Single span > SLO threshold | Optimize or decompose |
| **Wide traces** | Fan-out > 50 spans | Check N+1 queries |
| **Deep traces** | Depth > 10 levels | Simplify call chain |
| **Orphan spans** | Missing parent spans | Fix context propagation |
| **Gap spans** | Time gaps between child spans | Check queuing/scheduling |

---

## Cardinality and Cost

- Never use user IDs or request IDs as metric labels; use traces for high-cardinality data.
- Every new metric needs a cardinality estimate. Maximum 10 label combinations per metric; investigate any metric above 1000 series.
- Set a per-service cardinality limit: higher for business-critical metrics, strict for infrastructure metrics.
- Set a telemetry budget per team (GB/day or cost/month), alert on overruns, and optimize the top-5 cost contributors quarterly.
- Standardize on OTel as the single collection layer and one backend per signal type.
- A per-node Target Allocator prevents 20-40x metric duplication.

Cost levers, most to least effective: pipeline-level filtering before storage, tail-based sampling, tiered retention, per-node Target Allocator, per-service cardinality limits. CNCF case study: 72% cost reduction with 100% APM trace coverage using the OTel Collector and open-source backends.

| Signal | Hot (query-ready) | Warm (compressed) | Cold (archive) |
|---------|-------------------|-------------------|----------------|
| Metrics | 15 days | 90 days | 1 year |
| Traces | 3 days | 14 days | 90 days |
| Logs | 7 days | 30 days | 1 year |

| Metric type | Scrape interval |
|--------------------------|----------------------|
| SLO error budget, service RED | 15s |
| Infrastructure (CPU/mem) | 30s |
| Capacity planning, business | 60s |
| Build/deploy | 300s |

---

## GenAI / Agent Observability

GenAI semantic conventions, agent span attributes, token cost tracking, and quality metrics → `reference/llm-observability.md`. Prefer external OTel instrumentation libraries over instrumentation baked into the agent framework.

### Domain causality — spans alone cannot reconstruct an agent run

`parent_span_id` reconstructs *who called whom*. It does not answer the questions an agent incident actually
asks: which retrieved evidence produced this claim, which state version this tool call mutated, which
approval authorized this effect, and which earlier attempt this is a retry of. Time ordering is not causality
— two spans adjacent in the timeline may be unrelated, and the causal parent may be minutes earlier.

Carry domain IDs on the span alongside the span IDs:

```
state_before / state_after      # state version the call read and wrote
produced_evidence               # evidence IDs this step created
caused_state_mutation           # mutation identity, not a boolean
capability_decision_id          # which authorization decision allowed this
approval_ref                    # the approval this effect was bound to
retry_of                        # the prior attempt this supersedes
delegated_to                    # the child run this step handed off to
effect_id                       # external side-effect identity (see idempotency)
```

The test: from a landed external effect, can you walk back to the approval, the plan, the state, the
evidence, and the source? If any hop is missing, the trace records that something happened, not why.

**Trace completeness is a measurable property**, and worth a dashboard row each:
`parentage_coverage` (spans with a resolvable parent) · `evidence_link_coverage` (claims with an evidence ID)
· `approval_binding_coverage` (effects bound to an approval).

**What not to record.** Do not persist private chain-of-thought. Record instead: input/output hash and size,
model + config, the structured route decision with its reason code, retrieval query template + parameters
(not the full corpus), evidence IDs, tool name + schema version + status + effect identity, state version and
mutation summary, approval decision ID, error class and retry relation, latency/token/cost. Storing full
prompts and outputs requires a stated purpose, access rule, retention, and redaction — never as a debug
default.

**Sampling is a correctness concern here, not only a cost one.** Dropping high-latency runs or keeping only
successful traces produces a corpus in which the failures being investigated do not exist. Always retain
error and side-effecting runs; sample the uneventful ones.

**GenAI semantic conventions are still moving** — the GenAI agent-span conventions are pre-stable. Keep a
canonical internal event schema and map it to OTel at the exporter, recording the mapping version on the
trace, so a convention change edits the exporter rather than the history.

---

## Beacon Quality Gates

- OTel SDK initialization is first in app startup (OT-02)
- `memory_limiter` processor is first in pipeline
- Error traces retained at 100%
- Logs inject `trace_id` (correlation enabled)
- PII/PHI filtering in Collector
- Semantic Conventions compliance in attribute naming
- New metric addition requires cardinality estimate
- Telemetry budget per team/service defined

---

## Fleet, Zero-Code, and Profiling Rules

- **Zero-code.** For brownfield services, evaluate OTel eBPF Instrumentation (OBI) before committing to SDK integration; add SDK instrumentation selectively for business-critical spans. OBI has been stable since v1.0.0 (2026-10-30); its Collector receiver stays on a separate v0 line and runtime metrics are experimental. [Source: opentelemetry.io/blog/2026/obi-v1-release/]
- **Declarative configuration.** Prefer the YAML SDK config (`OTEL_CONFIG_FILE`, stable specification) over code-based setup wherever the language SDK implements it. It reduces instrumentation drift across services and keeps configuration-as-code alongside SLOs-as-code.
- **OpAMP.** For environments with 10+ Collectors, adopt supervisor-based fleet management for remote configuration reload, health reporting, and version discovery. The OpAMP Gateway Extension addresses WebSocket connection limits for large fleets.
- **Profiles.** Evaluate continuous profiling as the 4th observability signal during DESIGN. The OTel Profiles signal has been in public Alpha since March 2026 and the project advises against critical production use of the signal itself; mark it experimental in implementation specs until it is stable. [Source: opentelemetry.io/blog/2026/profiles-alpha/]
- **Production-scale profiling.** Standardise on Pyroscope 2.0 or Parca. Coordinate with `siege` (concurrency recipe) for memory-leak handoffs (temporal flame graphs) and with `bolt` for CPU hotspot remediation. [Source: grafana.com/blog/pyroscope-2-0-release/; parca.dev]
- **Leak detection.** Wire flame-graph temporal-window analysis into the runbook. `memray` (Python) temporal flame graphs isolate "allocations made inside a window that remain unfreed at the window's end" — the canonical leak signature, not "high allocation rate". `jemalloc` heap profiling, Pyroscope 2.0, and Parca offer the same primitive. Surface profiling burn-rate alerts (allocation rate × retention rate) alongside latency / error burn rates. [Source: bloomberg.github.io/memray/temporal-flame-graphs.html]

**Source:** [OTel Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/) · [CNCF: Cost-Effective OTel](https://www.cncf.io/blog/2025/12/16/how-to-build-a-cost-effective-observability-platform-with-opentelemetry/) · [OTel GenAI SemConv](https://github.com/open-telemetry/semantic-conventions-genai) · [OTel Weaver](https://opentelemetry.io/blog/2025/otel-weaver/)
