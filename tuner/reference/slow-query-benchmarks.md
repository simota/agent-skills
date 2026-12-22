# Slow Query Analysis & Benchmarks

Purpose: Use this file when enabling slow-query logging, collecting top offenders, or benchmarking improvements.

## Capture Setup

- PostgreSQL: `log_min_duration_statement = 1000`, `log_statement = none`; rank `pg_stat_statements` by `total_exec_time`. On PG18+, rank by `wal_buffers_full` when WAL pressure is the suspect.
- PostgreSQL plans: `auto_explain` captures the plan that actually ran.
- MySQL: `slow_query_log = ON`, `long_query_time = 1`; rank `performance_schema.events_statements_summary_by_digest` by `SUM_TIMER_WAIT`.
- MySQL slow log: aggregate with `pt-query-digest`. Use `--review` to skip already-reviewed fingerprints and `--history` to track latency trends.

`ALTER SYSTEM` and `SET GLOBAL` affect every query on the server. Ask first in production.

## Benchmark Commands

```bash
pgbench -c 10 -j 2 -T 60 -f custom_query.sql mydb
sysbench oltp_read_write --mysql-db=mydb --tables=10 --table-size=100000 --threads=4 --time=60 run
```

Run them against a non-production copy. Report before/after with [performance-report-template.md](performance-report-template.md).

## Critical Thresholds

Canonical home for the threshold table and safety rules summarized in `SKILL.md`.

| Signal                                        | Threshold                                  | Meaning                               |
| --------------------------------------------- | ------------------------------------------ | ------------------------------------- |
| Seq Scan is acceptable                        | table `< 1K rows`                          | usually fine                          |
| Row estimate mismatch warning                 | `> 10x`                                    | planner statistics or predicate issue |
| Row estimate mismatch critical                | `100x+`                                    | plan reliability is poor              |
| Seq Scan critical                             | table `> 100K rows`                        | likely bottleneck unless justified    |
| Partitioning usually not needed               | table `< 10M rows`                         | index tuning first                    |
| Partitioning becomes likely                   | `10M-100M` rows with time/category filters | evaluate range or list                |
| Composite partitioning likely                 | `> 100M` rows with mixed filters           | evaluate carefully                    |
| Bulk operations should leave ORM comfort zone | `10,000+` rows                             | prefer raw SQL or bulk tools          |
| ORM overhead becomes critical                 | `1000+ RPS` API paths                      | measure hydration/serialization cost  |
| OFFSET pagination degradation                 | table `> 5K rows` with deep pages          | switch to keyset/cursor pagination    |
| P99 latency concern (user-facing)             | `> 200ms`                                  | investigate and optimize              |
| P99 latency concern (background)              | `> 500ms`                                  | investigate and optimize              |
| Connection pool exhaustion risk               | `> 80%` pool utilization sustained         | scale pool or optimize query duration — pooler choice: `connection-pool-tuning.md` |
| Statistics staleness                          | `n_dead_tup > 10%` of `n_live_tup`        | run ANALYZE or check autovacuum       |
| Index bloat concern                           | index size `> 2×` expected for row count   | consider REINDEX CONCURRENTLY         |
| pgvector index selection                      | dataset `> 500K vectors`                   | HNSW as production default (~15× higher QPS than IVFFlat at 1M/50d benchmarks); fall back to IVFFlat only when build time or memory (HNSW ≈3× memory, ~30× build time) dominate |
| pgvector filtered search overfiltering risk   | any WHERE filter on vector query           | set `hnsw.iterative_scan = 'relaxed_order'` on pgvector 0.8 (on by default from 1.0); without it only ef_search candidates reach the filter, causing result starvation (`https://www.postgresql.org/about/news/pgvector-080-released-2952/`) |
| pgvector halfvec storage reduction            | dataset with float4 embeddings             | halfvec (2-byte floats, pgvector 0.7+) cuts index storage ~60% with negligible recall loss on 1536-dim embeddings; up to 10M vectors fit on a mid-tier managed instance (`https://www.postgresql.org/about/news/pgvector-070-released-2852/`) |
| MySQL Hypergraph optimizer                    | MySQL 9.7+ with complex multi-table joins  | enable per session via `SET optimizer_switch='hypergraph_optimizer=on'` (in Community Edition since 9.7); verify hash-join selection with `EXPLAIN FORMAT=TREE` (`https://blogs.oracle.com/mysql/the-hypergraph-optimizer-is-now-available-in-mysql-9-7-community-edition`) |

## Production-Safety Rules

- PostgreSQL production index creation should use `CREATE INDEX CONCURRENTLY`.
- Materialized views are good for repeated aggregates and dashboards, not for truly real-time data.
- PostgreSQL 18+: use skip scan for multicolumn B-tree indexes with a low-cardinality leading column, parallel GIN index builds for full-text and JSONB, and `uuidv7()` for primary keys. Planner changes, AIO posture, and the `pg_upgrade` statistics sequence: `postgresql-18-performance.md`.
- Always verify `@Transactional(readOnly = true)` on read-only queries in ORM frameworks — omitting it causes unnecessary write locks and reduces concurrent read throughput.
- Enable `auto_explain` module (`auto_explain.log_min_duration`) in staging and production to automatically capture execution plans for slow queries — post-hoc EXPLAIN on a previously slow query may produce a different plan due to caching or statistics changes.
- On PostgreSQL 18+, prefer virtual generated columns over stored generated columns for derived values used only in reads — virtual columns compute at query time, eliminating write overhead and storage bloat while remaining indexable.
- MySQL 8.4+ InnoDB: `innodb_adaptive_hash_index` is **off by default** (on in 8.0); benchmark both states before enabling. `join_buffer_size` caps in-memory hash joins, and spill-to-disk degrades significantly. Check `innodb_ddl_threads` before large `ALTER TABLE` operations (`https://dev.mysql.com/doc/refman/8.4/en/hash-joins.html`).
- For index advising on PostgreSQL, pair `pg_qualstats` with `hypopg`: `pg_qualstats_index_advisor()` proposes candidates, hypopg validates each via `EXPLAIN` without building the index, then promote with `CREATE INDEX CONCURRENTLY` (`https://www.percona.com/blog/automatic-index-recommendations-in-postgresql-using-pg_qualstats-and-hypopg/`).
- PostgreSQL 19 (GA 2026-11-19): keep PG19 features out of production Fix Prompts until the first minor release (`19.1`). See `postgresql-19-performance.md`.
