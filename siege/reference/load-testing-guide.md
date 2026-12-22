# Load Testing Guide

Purpose: Use this file for tool selection, workload design, SLO validation, CI integration, and report structure in `LOAD` mode.

Script syntax is model-known; confirm it against the installed tool version.

## Tool Comparison

| Tool | Language | Protocols | Best for | Tradeoff |
| --- | --- | --- | --- | --- |
| `k6` | JavaScript, TypeScript | HTTP, WS, gRPC, browser | CI-friendly performance gates | More scripting than YAML tools |
| `Locust` | Python | HTTP, custom | custom user behavior and Python-heavy stacks | Lighter built-in reporting |
| `Artillery` | YAML/JS | HTTP, WS, Socket.io | quick API and traffic-shape tests | Less flexible than full-code harnesses |

## k6 Defaults

| Purpose | Shape | Thresholds |
|---------|-------|------------|
| Baseline load | Ramp 2m → hold 5m at 50 VUs, then the same at 100 VUs, ramp down 2m | `http_req_duration: p(95)<500, p(99)<1000`; `http_req_failed: rate<0.01`; `checks: rate>0.99` |
| SLO validation | `constant-arrival-rate`, 100 RPS for 10m | Taken from the SLO, e.g. `http_req_failed: rate<0.001`, `p(99)<200` |
| Breaking point | Step ramp 100 → 200 → 400 VUs, 5m ramp + 5m hold each | Observe, no gate |

Use arrival-rate executors for SLO validation: VU-based executors slow down with the system and hide the overload.

k6 v2 (2026-05) breaks v1 scripts and pipelines: the `externally-controlled` executor, `k6 login`, `--no-summary` and `--upload-only` are gone, `options.ext.loadimpact` became `options.cloud`, `browser_web_vital_fid` became `browser_web_vital_inp`, and non-threshold aborts of cloud runs exit 97 instead of 0. Read the [migration guide](https://grafana.com/docs/k6/latest/get-started/migrating-to-v2/) before bumping the major.

## Ramp Profiles

| Profile | Pattern | Use when |
| --- | --- | --- |
| Linear ramp | gradual increase | general capacity validation |
| Step ramp | hold at each level | finding the breaking point |
| Spike | sudden jump | flash sales or thundering-herd simulation |
| Soak | long steady run | memory leaks or degradation over time |
| Stress | beyond expected peak | limit discovery and graceful-failure tests |

## CI Integration

On GitHub Actions use `grafana/setup-k6-action` with `grafana/run-k6-action`; `grafana/k6-action` is archived. Let k6 thresholds decide the exit code instead of parsing the JSON output.

## Required Guardrails

- Warm up for `5-10 min` before measuring.
- Report `p50/p95/p99/max`, error rate, and throughput.
- Run important tests at least `3` times.
- Add realistic think time such as `sleep(1-3s)` unless the scenario intentionally models machine traffic.
- Include unhappy-path traffic when the system must survive mixed conditions.

## Load Test Report Template

```markdown
## Load Test Report

### Test Parameters
- Duration: [X] minutes
- Warmup: [X] minutes
- Peak VUs: [N]
- Target RPS: [N]

### Results
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| p95 latency | < 500ms | Xms | PASS/FAIL |
| p99 latency | < 1000ms | Xms | PASS/FAIL |
| Error rate | < 1% | X% | PASS/FAIL |
| Throughput | > 100 RPS | X RPS | PASS/FAIL |

### Bottlenecks Identified
1. [Description + evidence]

### Recommendations
1. [Action item]
```
