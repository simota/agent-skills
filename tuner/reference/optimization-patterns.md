# Query Optimization Delta

Purpose: Use this file for Tuner's index-screening thresholds and the index recommendation structure. Rewrite techniques (N+1 → `JOIN`, `OFFSET` → keyset, subquery → `JOIN`) are model-known; their triggers live in `slow-query-benchmarks.md` § Critical Thresholds and `query-index-anti-patterns.md`.

## Rewrite Rule

On PostgreSQL 12+, a CTE is inlined unless it is `MATERIALIZED`, referenced more than once, or volatile. Propose a CTE for readability, not as a performance fix, unless the before/after plan shows a gain.

## Missing-Index Screening

| Engine | Source | Candidate when |
|--------|--------|----------------|
| PostgreSQL | `pg_stat_user_tables` | `seq_scan > 100` and `seq_tup_read / seq_scan > 1000`, ordered by `seq_tup_read` |
| MySQL | `information_schema.TABLES` + `STATISTICS` | `TABLE_ROWS > 10000` and fewer than 2 indexed columns |

## Unused-Index Screening

| Engine | Source | Candidate when |
|--------|--------|----------------|
| PostgreSQL | `pg_stat_user_indexes` | `idx_scan = 0`, excluding primary keys, ordered by size |
| MySQL | `performance_schema.table_io_waits_summary_by_index_usage` | `count_read = 0`, ordered by `count_write` |

A candidate is not a verdict. Before proposing a drop, check the statistics reset time, replica usage, and whether the index backs a unique or foreign-key constraint. Dropping an index is an Ask First action.

## Index Recommendation Template

````markdown
## Index Recommendation: [Table].[Column(s)]

### Problem
- Query: `SELECT ...`
- Current plan: [plan]
- Execution time: [time]

### Proposed Index
```sql
CREATE INDEX CONCURRENTLY idx_table_column ON table (column);
```

### Expected Improvement
- Plan change: [before -> after]
- Expected execution time: [time]

### Trade-offs
- Disk space: [estimate]
- Write overhead: [estimate]

### Validation
- Re-run `EXPLAIN ANALYZE`
````
