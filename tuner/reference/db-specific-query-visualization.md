# Database-Specific Baselines & Query Plan Visualization

Purpose: Use this file when you need DB-specific tuning baselines or want to visualize a query plan for `Canvas`. Baselines are starting points; confirm them against the workload.

## PostgreSQL Baseline

- `shared_buffers`: `25%` of RAM
- `work_mem`: `RAM / max_connections / 4`, typically `64MB-256MB`
- `maintenance_work_mem`: `256MB-1GB`
- `effective_cache_size`: `75%` of RAM
- `random_page_cost`: `1.1` for SSD, `4.0` for HDD
- `max_parallel_workers_per_gather`: `2-4`
- `jit`: on for complex analytical workloads (off by default from PG19)

## MySQL Baseline

- `innodb_buffer_pool_size`: `70%` of RAM
- `innodb_redo_log_capacity`: `512M-4G` (replaces `innodb_log_file_size`, deprecated since 8.0.30)
- `tmp_table_size` / `max_heap_table_size`: `64M-256M`

### MySQL Version Posture

- **MySQL 9.7 is the newest LTS line** (since 2026-04-21), and 8.4 remains a supported LTS. Upgrade 8.4 LTS → 9.7 LTS directly; skipping an LTS series is not supported (`https://blogs.oracle.com/mysql/mysql-9-7-lts-is-here-upgrade-and-modernize-on-a-stronger-community-edition`).
- **MySQL 8.0 left standard support on 2026-04-21** and is in Oracle Sustaining Support, without new fixes. Move it to 8.4 LTS, then 9.7 LTS (`https://www.mysql.com/support/eol-notice.html`).
- **Innovation releases** are supported only until the next Innovation release. Do not use them in production unless you can re-baseline every quarter.
- **HeatWave Vector Store** and JavaScript stored procedures are not in Community Edition. For OSS MySQL vector workloads, use a sidecar vector DB or PlanetScale's native vector type.

## SQLite Baseline

- `PRAGMA journal_mode = WAL`
- `PRAGMA synchronous = NORMAL`
- `PRAGMA cache_size = -64000`
- `PRAGMA temp_store = MEMORY`

## Canvas Query-Plan Visualization

Tuner can hand a query plan to `Canvas` as Mermaid input. Use this when a diagram explains the bottleneck or compares before/after plans.

```markdown
/Canvas visualize query plan

Query: SELECT ...
Plan nodes:
1. Limit
2. Sort - 500ms
3. Hash Join - 200ms
4. Seq Scan users - 800ms <- bottleneck
5. Index Scan orders - 50ms
```
