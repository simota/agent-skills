# Observability Plumbing

Telemetry plumbing rules. Pair with `Beacon` for SLO/alert *strategy* — Gear configures the plumbing, Beacon defines what is worth alerting on.

## Signal Maturity (OpenTelemetry)

Traces, metrics, and logs are safe for production. **Profiles are Alpha** (public alpha 2026-03-26): do not put them in a critical production path. [Source: [OTel Profiles alpha](https://opentelemetry.io/blog/2026/profiles-alpha/)]

---

## Instrumentation Rules

- Emit JSON logs with `trace_id` / `span_id` injected by the logger's OTel instrumentation, and redact `authorization`, `password`, `token`, and `apiKey` fields at the logger.
- Wire traces, metrics, and logs through one OTLP pipeline to the Collector; the application never talks to a vendor backend directly.
- `/health` returns 200 only when every required dependency answers, 503 otherwise. Keep container liveness probes shallow and off dependency checks.
- Error-tracking trace sampling: 0.1 in production, 1.0 elsewhere.
- Label HTTP metrics with the route pattern, never the raw path.

---

## Alert Rules (Prometheus / Alertmanager)

Prometheus 3.x traps:
- OTLP ingestion is **stable** at `/api/v1/otlp/v1/metrics`; use `otlp/http` exporter from OTel Collector directly. [Source: [Prometheus OTLP guide](https://prometheus.io/docs/guides/opentelemetry/)]
- **Native histograms** stable from v3.8.0 (requires `scrape_native_histograms: true` in scrape config). [Source: [Prometheus 3.0 announcement](https://prometheus.io/blog/2024/11/14/prometheus-3-0/)]
- **Remote Write 2.0**: natively transports native histograms, exemplars, metadata, and created timestamps — still experimental; enable with `send_native_histograms: true` in remote_write config. [Source: [Remote-Write 2.0 spec](https://prometheus.io/docs/specs/prw/remote_write_spec_2_0/)]
- **Regex change**: `.` now matches newline in PromQL label matchers — audit existing rules that relied on the old behaviour.
- UTF-8 metric/label names supported natively — no more dot-to-underscore mangling for OTel metrics.

Route SLO and burn-rate alert design to `Beacon`; Alertmanager routing lives in `reference/alert-configuration.md`.

### SLO burn-rate alerting (Google SRE multi-window, multi-burn-rate)

Replace single-window threshold alerts with **multi-window multi-burn-rate (MWMBR)** — both a fast (5 min) and a slow (1 hour) window must breach simultaneously, dramatically reducing flapping while keeping detection latency low. [Source: [Google SRE Workbook — Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/)]

| Tier | Burn rate | Short window | Long window | Severity |
|------|-----------|--------------|-------------|----------|
| 1 (Page) | 14.4× | 5 min | 1 h | P1 |
| 2 (Page) | 6× | 30 min | 6 h | P2 |
| 3 (Ticket) | 3× | 2 h | 24 h | P3 |
| 4 (Ticket) | 1× | 3 d | 30 d | P4 |

---

## OpenTelemetry Collector

The Collector is the single ingestion hop you want in front of any backend. Two important rules:

1. **`memory_limiter` MUST be the first processor**, before any enrichment.
2. **`batch` MUST come after `tail_sampling`** — putting `batch` first can split a single trace across multiple batches and make tail sampling decide on partial data. Recommended ordering: `memory_limiter → enrichment → filter/transform → tail_sampling → batch`. [Source: [tail_sampling processor docs](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md)]

```yaml
# otel-collector-config.yaml
receivers:
  otlp:
    protocols:
      grpc: { endpoint: 0.0.0.0:4317 }
      http: { endpoint: 0.0.0.0:4318 }

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 25
  resourcedetection:
    detectors: [env, system, gcp, ec2, eks, aks]
  tail_sampling:
    decision_wait: 10s
    num_traces: 100000
    policies:
      - { name: errors, type: status_code, status_code: { status_codes: [ERROR] } }
      - { name: slow,   type: latency,     latency:     { threshold_ms: 1000 } }
      - { name: rate,   type: probabilistic, probabilistic: { sampling_percentage: 5 } }
  batch:
    timeout: 5s
    send_batch_size: 8192

exporters:
  otlphttp/backend:
    endpoint: ${env:BACKEND_OTLP_ENDPOINT}
    auth: { authenticator: bearertokenauth }

service:
  pipelines:
    traces:  { receivers: [otlp], processors: [memory_limiter, resourcedetection, tail_sampling, batch], exporters: [otlphttp/backend] }
    metrics: { receivers: [otlp], processors: [memory_limiter, resourcedetection, batch],                exporters: [otlphttp/backend] }
    logs:    { receivers: [otlp], processors: [memory_limiter, resourcedetection, batch],                exporters: [otlphttp/backend] }
```

---

## eBPF-based Observability (Zero-Instrumentation)

For Kubernetes workloads, eBPF gives you HTTP/gRPC/DB traces, service maps, and L3-L7 network flow data **without modifying application code or sidecars**.

| Tool | Layer | Use when |
|------|-------|----------|
| **Cilium + Hubble** | CNI + L3-L7 network visibility | You already use Cilium as CNI; pairs with Tetragon |
| **Cilium Tetragon** | Runtime security observability + enforcement | You want syscall-level audit + policy enforcement |
| **Pixie** | Auto-instrumented APM, full-request capture (8 GB rolling buffer per node) | You want zero-config APM without sampling for debugging |
| **Coroot** | Service maps + SLO health insights from eBPF traffic | You want SRE-style health views without instrumenting code |
| **Grafana Beyla 2.5 / OTel eBPF Instrumentation** | App-level RED metrics from eBPF | Beyla donated to OTel as *OpenTelemetry eBPF Instrumentation* (May 2025); Beyla 2.5 is the first release vendoring upstream OTel eBPF code directly. Works with any OTel/Prometheus backend. [Source: [Beyla OTel donation](https://grafana.com/blog/2025/05/07/opentelemetry-ebpf-instrumentation-beyla-donation/)] |
| **Parca** | Continuous profiling (CPU/memory) | Profiling while the OTel Profiles signal is Alpha |

eBPF is complementary to OTel, not a replacement: use eBPF for *zero-instrumentation* coverage of unowned binaries (databases, third-party sidecars), and OTel SDKs for in-process business spans.

---

## EU CRA Reporting (2026-09-11)

For any product placed on the EU market, the CRA reporting obligation applies since **2026-09-11**: a 24-hour Early Warning + 72-hour Full Notification through the **ENISA Single Reporting Platform** for actively exploited vulnerabilities and severe incidents. The observability stack must therefore (a) detect anomalies fast enough to trigger the 24h timer, and (b) preserve enough forensic context (traces + logs + SBOM diff) to produce the 72h report. CE marking with SBOM as a *legal requirement* applies from **2027-12-11** — but SBOM tooling must already be operational to support the reporting workflow.

---

## Environment Drift Advisory

Canonical detail behind the Core Contract bullet in `SKILL.md`.

- **Environment drift advisory (v6 fold-in)**: When the engagement scope includes environment configuration changes (env vars, Secret refs, K8s manifests, IaC plans across dev/staging/prod), produce an advisory drift report comparing declared spec vs current live state at config-file granularity. Required output fields: `env`, `declared_state_hash`, `live_state_hash`, `diff` (per-key add/remove/modify), `drift_class` (allowed / unauthorized / emergency_response), `proposed_remediation` (rollback-to-git OR follow-up-PR-to-absorb). Hand off to `mend` for runbook generation; route to `beacon` if drift correlates with SLO breach. **Never block merge based on drift detection** — drift reporting is advisory only because production incident response legitimately requires manual mutation; mandating zero manual mutation pushes ops into unofficial bypass (omen v6 FM-9 RPN 432). Suppress when scope has no environment touch.
