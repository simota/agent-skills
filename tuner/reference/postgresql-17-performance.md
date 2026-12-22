# PostgreSQL 17 Performance Delta

Purpose: Use this file when the cluster runs PostgreSQL 17 or when planning its upgrade. EOL is **2029-11-08** (`https://www.postgresql.org/support/versioning/`). For new deployments read `postgresql-18-performance.md` first.

## What PG17 Lacks Compared With PG18

- `EXPLAIN (ANALYZE)` does not include `BUFFERS`; request it explicitly.
- I/O is synchronous; the `io_method` setting does not exist.
- `pg_upgrade` into PG17 drops planner statistics; run a full `ANALYZE` afterwards.
- A multicolumn B-tree index has no skip scan when the leading column is absent from `WHERE`.
- `uuidv7()` is not built in; use an extension or generate it in the application.

## PG17 Planner Changes To Check

| Improvement | Typical effect | Notes |
|------------|----------------|-------|
| Streaming I/O | `~27%` faster seq scans | multiple-buffer reads |
| B-tree `IN` optimization | `~10%` faster | fewer leaf-page scans |
| correlated subquery -> `JOIN` conversion | large in best cases | verify actual plan |
| `UNION` optimization | `~15%` faster | better merge behavior |
| CTE statistics propagation | around `2x` on affected queries | planner sees more accurate stats |
| `IS NULL` on `NOT NULL` columns | plan simplification | unnecessary check removed |

## Upgrade Validation

1. compare top queries with `EXPLAIN ANALYZE` before and after upgrade
2. compare top workload from `pg_stat_statements`
3. check vacuum memory behavior
4. benchmark `COPY` throughput
5. run `ANALYZE` after upgrade to refresh statistics
