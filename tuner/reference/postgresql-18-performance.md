# PostgreSQL 18 Performance Delta

Purpose: Use this file when the server runs PostgreSQL 18 or an upgrade to it is planned. GA was 2025-09-25; EOL is **2030-11-14**. Pin production to the latest 18.x minor (`https://www.postgresql.org/support/versioning/`). For PG19 see `postgresql-19-performance.md`.

## AIO Subsystem

| `io_method` | When to use | Notes |
|--------|-------------|-------|
| `worker` (default) | Any OS; the safe baseline | Uses background I/O worker processes |
| `io_uring` | Linux on NVMe with a `--with-liburing` build | Lower syscall overhead, no I/O workers |
| `sync` | Troubleshooting, A/B comparison with PG17 | Not a steady-state production setting |

- Vendor-measured gain is up to 3× on cold-cache reads (`https://www.postgresql.org/about/news/postgresql-18-released-3142/`); measure on the target storage.
- Verify the build before recommending `io_uring`: `pg_config --configure | grep liburing`. Managed services often ship without it. Changing `io_method` needs a restart.
- Raise `io_combine_limit` from `128kB` to `256kB` for NVMe sequential workloads only after a benchmark.
- Inspect in-flight async I/O with `SELECT * FROM pg_aios;`.

## Statistics Views

- `pg_stat_io` gains `read_bytes`, `write_bytes`, and `extend_bytes`, and carries WAL activity (`WHERE object = 'wal'`). `pg_stat_wal` lost the matching columns; update queries that join both views.
- `pg_stat_get_backend_io(pid)` gives per-backend I/O for live debugging.
- `pg_stat_statements` adds `wal_buffers_full`, which ties `wal_buffers` pressure to a statement.
- `pg_stat_statements` collapses long `IN (...)` lists into one normalized entry; dashboards that bucket on `query` text show fewer, denser rows.

## Multicolumn B-tree Skip Scan

| Leading column cardinality | Skip Scan benefit |
|---------------------------|-------------------|
| < 10 distinct values | High |
| 10–100 distinct values | Moderate |
| > 100 distinct values | Low — consider redesigning the index |

The plan node stays `Index Scan` or `Index Only Scan`. Verify with the `Index Searches` count in `EXPLAIN ANALYZE`: a low count means that skipping works, and a count near the row count means that it degenerated. The same count diagnoses inner-side work of nested loops on composite indexes.

## Planner Transformations

| Transformation | What changes | GUC for regression triage |
|----------------|--------------|----------------|
| Self-Join Elimination | Removes provably redundant self-joins (common in ORM SQL and stacked views) | `enable_self_join_elimination = off` |
| OR-clause to array | `col = 1 OR col = 2` becomes `col = ANY(...)` and can use an index | none |
| `IN (VALUES ...)` → `= ANY (...)` | Better selectivity estimates | none |
| DISTINCT key reordering | Matches available sort order and skips a sort | `enable_distinct_reordering = off` |
| Right Semi Join | New option for `EXISTS`/`IN` | none |
| Merge Join with incremental sort | No full pre-sort needed | `enable_incremental_sort = off` |

If a query regressed after the upgrade, bisect with these GUCs at session scope before assuming a data or statistics problem.

## `pg_upgrade` Statistics Preservation

`pg_upgrade` keeps optimizer statistics from PG14+ source clusters by default (`--no-statistics` disables it). **Extended statistics from `CREATE STATISTICS` are not preserved.** Run after the upgrade:

```bash
vacuumdb --all --analyze-in-stages --missing-stats-only
vacuumdb --all --analyze-only
```

Do not attribute a PG18 post-upgrade regression to missing planner statistics as a first guess. Check plan shape, GUC defaults, and lost extended statistics first.

## Migration Checklist

- [ ] `pg_upgrade --check`; inventory extended statistics (`\dX`)
- [ ] Capture baseline `EXPLAIN (ANALYZE, BUFFERS)` for top slow queries and a `pg_stat_io` baseline
- [ ] Review multicolumn indexes with low-cardinality leading keys; skip scan can change plan choice
- [ ] After upgrade: run the two `vacuumdb` commands above, then compare the baseline plans
- [ ] Update monitoring for the `pg_stat_io` and `pg_stat_wal` column changes
- [ ] Re-check row counts and aggregates of queries that contained redundant self-joins
