# Index Strategy Guide

Purpose: Use this file when choosing composite order, pgvector index type, or monitoring strategy.

Contents:
1. Composite index rules
2. Partial and covering indexes
3. Monitoring queries
4. pgvector index selection

## Composite Index Rules

- Order columns as `Equality -> Range -> Sort`.
- Respect the leftmost-prefix rule.
- Prefer the actual predicate order over abstract “important columns”.

Example:

```sql
WHERE status = 'active' AND created_at > '2024-01-01' ORDER BY name
```

Preferred index:

```sql
(status, created_at, name)
```

## Partial And Covering Indexes

Partial index when the query targets a stable subset (`WHERE deleted_at IS NULL`); covering index (`INCLUDE`) when heap fetch cost dominates.

## Monitoring Queries

```sql
-- Unused indexes (PostgreSQL)
SELECT indexrelname, idx_scan, pg_size_pretty(pg_relation_size(indexrelid))
FROM pg_stat_user_indexes
WHERE NOT indisunique AND idx_scan < 50;

-- Missing-index hints
SELECT relname, seq_scan - idx_scan AS too_much_seq
FROM pg_stat_user_tables
WHERE seq_scan - idx_scan > 100;
```

---

## pgvector Index Selection

Use this table when adding a vector similarity index to a table with `vector` columns.

| Dimension | IVFFlat | HNSW |
|-----------|---------|------|
| Build speed | Fast (minutes for 1M rows) | Slow (hours for 1M rows) |
| Search recall | ~95% at `ivfflat.probes=10` | ~99% at `hnsw.ef_search=64` |
| Memory usage | Low (inverted file on disk) | High (full graph in RAM) |
| Dynamic inserts | Degrades; needs periodic `REINDEX` | Fully dynamic, no rebuild needed |
| Recommended params | `lists = rows / 1000` up to 1M rows, `sqrt(rows)` above | `m = 16`, `ef_construction = 64` |
| Best for | Batch-loaded static datasets | Live-updated, recall-critical datasets |

**Operator class selection:**
- `vector_cosine_ops` — normalized embeddings (OpenAI, Cohere, most transformers)
- `vector_l2_ops` — unnormalized embeddings, Euclidean distance
- `vector_ip_ops` — inner product (dot product similarity)
