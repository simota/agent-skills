# Database Monitoring & Observability

Purpose: Use this file when the task is ongoing DB monitoring, alert design, or observability-driven tuning.

## `pg_stat_statements` vs `pg_stat_monitor`

| Tool | Best use |
|------|----------|
| `pg_stat_statements` | long-term trend analysis |
| `pg_stat_monitor` | deeper real-time debugging and richer dimensions |

On PG18+, `IN (...)` lists are normalised more aggressively and `wal_buffers_full` is available. On PG19+, `FETCH` sizes are normalised and generic/custom plan counts are available. Refresh dashboards that bucket on `query` text after either upgrade.

## Advisor Tools

pganalyze, Datadog DBM, `pg_stat_monitor`, `pt-query-digest`, and the `pg_qualstats` + `hypopg` pipeline feed Tuner with candidates. None replaces plan-evidence review.

Tuner contract: AI advisors generate **candidates**, not commitments. Always re-EXPLAIN against the actual workload, quantify the write overhead, and check adjacent queries for regression before accepting an AI-recommended index DDL.

## Alert Thresholds

| Metric | Warning | Critical | Action |
|--------|---------|----------|--------|
| query latency p95 | `> 500ms` | `> 2000ms` | investigate slow queries |
| connection usage | `> 80%` | `> 95%` | expand pool or find leaks |
| CPU usage | `> 75%` | `> 90%` | optimize workload or scale |
| memory usage | `> 80%` | `> 95%` | revisit memory settings |
| disk I/O latency | `> 10ms` | `> 50ms` | check indexes or storage |
| deadlocks | `> 0/hr` | `> 5/hr` | review transaction design |
| replication lag | `> 1s` | `> 10s` | inspect replica and network |
| table bloat | `> 20%` | `> 50%` | tune vacuum or reclaim space |
| autovacuum delay | `> 1hr` | `> 24hr` | tune autovacuum |
| unused index count | `> 5` | `> 20` | review removal candidates |

Operational quality gates:
- cache hit ratio `< 95%` -> revisit `shared_buffers` or indexing
- dead tuple ratio `> 20%` -> tune autovacuum
