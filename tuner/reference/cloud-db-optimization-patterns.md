# Cloud DB Optimization Patterns

Purpose: Use this file when optimizing queries for cloud-managed databases (Aurora, Neon, PlanetScale, Tiger Data) or selecting a cloud DB for a project. Prices, regions, and engine versions change often; read the provider's page before quoting one.

## Selection

| Situation | Choice |
|-----------|--------|
| One region, single-writer bottleneck, full PostgreSQL features needed | Aurora PostgreSQL Limitless |
| Multi-region writes with strong consistency | Aurora DSQL |
| Enterprise OLTP within one writer | Aurora PostgreSQL standard |
| Dev/test, preview branches, scale-to-zero | Neon |
| Latency-sensitive OLTP on local NVMe | PlanetScale Metal (MySQL/Vitess or PostgreSQL) |
| Time-series plus analytics or vector hybrid | Tiger Cloud (TimescaleDB, Hypercore, pgvectorscale) |

Before locking in, verify the extension list (pgvector, PostGIS, pg_partman) and the PostgreSQL major version on the target. Aurora PostgreSQL has offered major version 18 since 2026-06 (`https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-aurora-postgresql-major-version-18`).

Route vector-only workloads on stock PostgreSQL to pgvector, not to Tiger Cloud.

## Aurora: Query Plan Management

- Enable `rds.enable_plan_management` in the cluster parameter group and create the `apg_plan_mgmt` extension.
- Capture with `apg_plan_mgmt.capture_plan_baselines = automatic`; enforce with `apg_plan_mgmt.use_plan_baselines = true` only after the good plans are approved.
- Inspect `apg_plan_mgmt.dba_plans`. Set `plan_retention_period` (start at 32 days) by workload stability.
- `aurora_stat_plans(true)` returns per-plan statistics (Aurora PostgreSQL 14.10+ / 15.5+). It needs `aurora_compute_plan_id` enabled and `pg_stat_statements` preloaded. Filter by `queryid` and order by `plan_captured_time` to detect a plan change.
- Offload read-heavy statements to the `cluster-ro` endpoint only where replica lag is acceptable.

## Aurora PostgreSQL Limitless

Router and shard nodes in one region, with sharded tables and reference tables. A shard key is required on writes. Cross-shard transactions and queries pay coordinator latency, so check that the hot queries filter on the shard key.

## Aurora DSQL

- No instance class and no pool-size ceiling to tune, but a connection times out after 1 hour.
- Commit pays distributed consensus. Batch writes and avoid chatty per-row transactions.
- Concurrency is optimistic: conflicts return a serialization error at commit. The application needs retries and idempotent transactions.
- Isolation is fixed at Repeatable Read; collation is `C` only.
- A transaction modifies at most 3,000 rows, contains at most one DDL statement, and cannot mix DDL with DML.
- Create indexes with `CREATE INDEX ASYNC`. There is no `TRUNCATE` and there are no temporary tables.
- Prefer random primary keys (UUID) to spread writes; sequential keys create a hot range.

Source: `https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-postgresql-compatibility-migration-guide.html`

## Neon

- A suspended compute resumes in a few hundred milliseconds. The default suspend timeout is 5 minutes; the Free plan cannot change it, and paid plans can disable it (`https://neon.com/docs/introduction/scale-to-zero`).
- Disable scale-to-zero for latency-sensitive production workloads instead of running keep-alive queries.
- Use the `-pooler` host for serverless clients. The pooled endpoint runs in transaction mode, so session state such as `LISTEN` and session-level `SET` needs the direct endpoint.
- Use copy-on-write branches for load tests and migration rehearsals against production-shaped data. A branch carries production PII; apply the same access rules.

## PlanetScale

- On Vitess, put the vindex (shard) key in the `WHERE` clause. A query without it scatters to every shard.
- Ship schema changes through deploy requests; no direct DDL in production.
- PlanetScale MySQL has a native vector type, so moderate-scale embedding workloads need no sidecar vector DB.

## Tiger Data (formerly Timescale)

- Use Continuous Aggregates in place of plain materialized views on time-series tables.
- Size the Hypercore row-store window to the hot-access period, typically days to weeks; older chunks go to the column store.
- Use pgvectorscale StreamingDiskANN when the vector working set exceeds RAM.
