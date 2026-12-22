# PostgreSQL 19 Performance Features

Purpose: Use this file when tuning PostgreSQL 19, or planning a PG18 → PG19 upgrade. GA was **2026-11-19**; EOL is 2031-11-19 (`https://www.postgresql.org/support/versioning/`). Feature source for everything below: `https://www.postgresql.org/docs/19/release-19.html`.

## Adoption Posture (Tuner)

- Wait for the first minor (`19.1`) before any production roll. Until then, recommend PG18 for production and keep PG19 in staging.
- Anchor every actionable `## LLM Fix Prompt` block to the user's actual deployed major. Use PG19-only syntax only when the target server reports 19.
- Confirm that the managed service offers PG19 and that every extension in use (pgvector, PostGIS, pg_partman, pg_repack, TimescaleDB) has a PG19 build before proposing an upgrade window.

## Changes That Alter a Tuning Recommendation

| Area | PG19 behavior | Tuner consequence |
|------|---------------|-------------------|
| Bloat removal | `REPACK` replaces `VACUUM FULL` and `CLUSTER`; `REPACK (CONCURRENTLY)` runs without blocking reads and writes. Progress: `pg_stat_progress_repack` | On PG19, prefer it to `VACUUM FULL` and to the pg_repack extension; check `max_repack_replication_slots` |
| Plan stability | `pg_plan_advice` describes and constrains plans; `pg_stash_advice` applies advice by query identifier | A way to pin a regressed plan without changing application SQL. Treat it as a mitigation and still fix statistics or indexes |
| `NOT IN` | Converted to an anti-join when NULLs are proven absent | Rewrite to `NOT EXISTS` remains the rule for nullable columns and for PG18 and older |
| Eager aggregation | Aggregates can run before joins | Expect plan-shape changes on aggregate-over-join queries |
| JIT | **Off by default** | Large analytical workloads must enable it explicitly; an OLAP slowdown after upgrade starts here |
| AIO workers | `io_workers` removed; replaced by `io_min_workers`, `io_max_workers`, `io_worker_idle_timeout`, `io_worker_launch_interval` | Remove `io_workers` from configuration before upgrade |
| `EXPLAIN ANALYZE` | New `IO` option; `auto_explain.log_io`; full-page-image bytes under `WAL`; Memoize estimates | Request `IO` when read latency is the suspect |
| Autovacuum | Parallel index vacuum (`autovacuum_max_parallel_workers`), priority scoring, `pg_stat_autovacuum_scores` | Check scores before hand-tuning per-table thresholds |
| Parallel vacuum cost | Leader and workers share `vacuum_cost_limit` | A parallel vacuum with cost delay can run slower than on PG18; raise the limit deliberately |
| Autovacuum logging | `log_autovacuum_min_duration` covers vacuum only; `log_autoanalyze_min_duration` covers analyze | Set both or analyze entries disappear from logs |
| Locks | `max_locks_per_transaction` default is 128 and allocation changed; `pg_stat_lock`; `log_lock_waits` on by default | A customized value must be doubled to keep its PG18 capacity |
| Wait events | `BufferPin` → `BufferCleanup`; `BufferContent` split into `BufferShared`, `BufferShareExclusive`, `BufferExclusive` | Update wait-event dashboards and alert filters |
| `pg_stat_statements` | Generic and custom plan counts; `FETCH` sizes normalized | Use the counts to diagnose generic-plan regressions |
| Get-or-create | `INSERT ... ON CONFLICT DO SELECT ... RETURNING` | Replaces two-round-trip get-or-insert patterns |
| Standby reads | `WAIT FOR LSN` | Read-your-writes on a replica without routing the read to the primary |
| Defaults | TOAST compression `lz4`; multixact members are 64-bit | No action; explains storage and wraparound differences |

SQL/PGQ graph queries, `FOR PORTION OF`, and `GROUP BY ALL` appeared in pre-release coverage but are not in the PG19 release notes. Do not recommend them for PG19.

## Upgrade Validation (PG18 → PG19)

1. Capture `EXPLAIN (ANALYZE, BUFFERS)` for the top queries on PG18 and compare on PG19 staging.
2. Verify extended statistics after `pg_upgrade`; PG19 `pg_dump` can include restorable extended statistics.
3. Resolve `pg_upgrade --check` blockers: `btree_gist` indexes on `inet`/`cidr`, and database, role, or tablespace names that contain line breaks.
4. Reindex full-text and `pg_trgm` indexes, and recompute stored `tsvector` values, when the database uses a non-libc locale provider. Reindex indexes on `fuzzystrmatch` functions.
5. Use `REFRESH SEQUENCES` when logical replication carries sequence values.
