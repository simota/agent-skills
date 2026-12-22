# Partition Strategies Reference

Purpose: Select and design table partitioning for large-scale tables. Covers range, list, hash, and time-based partitioning with pruning behavior, maintenance, and migration from non-partitioned tables.

## Contents

- When to partition
- Strategy selection
- Partition pruning
- Maintenance (auto-create, drop)
- Migration from non-partitioned
- Anti-patterns

## When to Partition

Consider partitioning when any of:

- Table > 100M rows or > 100 GB
- Sequential scans unavoidable on hot path (no selective index helps)
- Data retention requires bulk-delete (monthly / yearly cleanup)
- Query pattern naturally partitions (per-tenant, per-date, per-region)
- Index bloat / maintenance cost on single large table

**Don't partition** when:

- Table < 10M rows (overhead exceeds benefit)
- Query pattern crosses many partitions (pruning doesn't help)
- Joins across partitions dominate workload
- OLTP workload with high cardinality, low skew

## Strategy Selection

| Strategy | When | Key benefit |
|----------|------|-------------|
| **Range** (time, id) | time-series / append-only, retention policies | easy drop-old-partitions |
| **List** (category, region) | bounded discrete key, per-category ops | direct pruning, parallel maintenance |
| **Hash** | even distribution across N partitions, no natural key | uniform size, parallel scan |
| **Time-based (subset of range)** | logs, events, metrics | rolling window + cold storage tiering |
| **Composite** (hash-of-tenant within range-of-date) | multi-tenant + time | both dimensions prunable |

### Decision Flow

```
Is there a natural time axis?
  ├─ Yes → Range by date (monthly/weekly)
  └─ No
      Is there a bounded categorical key (< 100 values)?
        ├─ Yes → List by category
        └─ No → Hash (8, 16, 32, or 64 partitions)
```

## Partition Pruning

For partitioning to help, queries **must** filter on the partition key.

Verify with `EXPLAIN (ANALYZE, BUFFERS)`: the plan must list only the expected partitions.

## Time-Based Maintenance

- **pg_partman 5.x** (default): declarative partitioning only; trigger-based partitioning is removed. `create_parent(... p_interval => '1 month', p_premake => 3)` keeps 3 months ahead; `run_maintenance()` applies retention. 5.2.4+ accepts UUIDv7 partition keys.
- Without pg_partman: a daily cron job creates the next partition.
- PostgreSQL 18+ cannot set `UNLOGGED` on a partition-set parent; pg_partman manages it through its template table.
- Drop by `DETACH PARTITION`, export or archive, then `DROP TABLE` — never drop before the archive is verified.

## Migration from Non-Partitioned

**Zero-downtime migration** (preferred for large tables):

```
Phase 1: Create partitioned sibling
  CREATE TABLE orders_new (LIKE orders INCLUDING ALL)
    PARTITION BY RANGE (order_date);
  CREATE TABLE orders_new_2026_01 PARTITION OF orders_new
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
  -- ... create all partitions ...

Phase 2: Dual-write
  App writes to both orders and orders_new

Phase 3: Backfill
  INSERT INTO orders_new SELECT * FROM orders;

Phase 4: Swap
  BEGIN;
    ALTER TABLE orders RENAME TO orders_old;
    ALTER TABLE orders_new RENAME TO orders;
  COMMIT;

Phase 5: Cleanup (after confidence window)
  DROP TABLE orders_old;
```

For smaller tables, Postgres 12+ `ATTACH PARTITION` can convert in place but requires exclusive lock.

## Partition Size Guidelines

| Partitions per parent | Concern |
|----------------------|---------|
| < 10 | probably doesn't need partitioning |
| 10–1000 | healthy range |
| 1000–10,000 | check planner overhead (`pg_stat_plans`) |
| > 10,000 | planning cost noticeable; consider sub-partitioning or archiving |

Per-partition target size: 10 GB – 100 GB for OLAP, 1 GB – 10 GB for OLTP.

## Anti-Patterns

- Partitioning tiny tables (< 10M rows) "just in case"
- Default partition as dumping ground (becomes giant)
- Partition key not in query predicate (no pruning)
- No auto-create cron → inserts fail when new month arrives
- Dropping partitions without archiving (irrecoverable data loss)
- Too many partitions (> 10K without sub-partitioning) → planner slowdown
- Hash partitioning on low-cardinality key (uneven distribution)
- Cross-partition unique constraints (can't be enforced natively)
- Assuming global indexes — each partition has its own index, maintenance cost is per-partition
- Forgetting VACUUM/ANALYZE on new partitions

## Partitioning vs Time-Series Engines

When the partition key is time and the workload is read-heavy analytics on append-only data, a dedicated time-series engine may outperform plain Postgres partitioning.

| Option | When to choose | Schema implications |
|--------|----------------|---------------------|
| Native Postgres partitioning + pg_partman 5.x | OLTP with retention; modest analytic load; want vanilla Postgres | Range by time; hash-by-tenant nested if multi-tenant |
| Tiger Data (formerly TimescaleDB) **Hypercore** | Time-series analytics — hybrid row/columnar storage with `add_columnstore_policy` automating row→column conversion on aged chunks | Hypertables auto-partition on first timestamp column; v2.23+ supports partitioning on UUIDv7 columns directly |
| Citus distributed tables (check its supported Postgres major first) | Need horizontal scale beyond a single Postgres node | `create_distributed_table` with shard key = `tenant_id`; reference tables for shared dimensions |

## Handoffs

- **Schema → Tuner**: verify pruning via EXPLAIN after partitioning
- **Schema → Gear**: add pg_partman cron or maintenance script
- **Schema `partition` → `tenant` Recipe**: composite (hash-in-range) migrates naturally to sharded cluster (Citus distributed tables, Aurora DSQL, Spanner)
- **Schema → Beacon**: alert on partition creation failure, disk growth per-partition
- **Schema → Stream**: time-based partitions align with ETL date-keyed pipelines
