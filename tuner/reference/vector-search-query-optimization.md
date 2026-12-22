# Vector Search Query Optimization

Purpose: Use this file when optimizing pgvector queries, choosing HNSW or IVFFlat, or diagnosing filtered vector search. Check the installed version first (`SELECT extversion FROM pg_extension WHERE extname = 'vector';`), because the defaults changed in 1.0.

## Version Deltas

| Version | Change that affects tuning |
|---------|-----------------|
| `0.7` | `halfvec` (2-byte floats, up to 4000 indexed dims), `sparsevec`, binary quantization |
| `0.8` | iterative index scans (`hnsw.iterative_scan`, `ivfflat.iterative_scan`), **off** by default |
| `1.0` (2026-12-08) | HNSW iterative scan **on** by default; `ivfflat.probes` defaults to `sqrt(lists)`; async I/O for indexes; PG13 and PG14 dropped |

Sources: `https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md`, `https://github.com/pgvector/pgvector#upgrade-notes`. Managed services lag upstream; verify the offered version. Upgrade 0.8.2 and older: later 0.8.x releases fix buffer overflows and possible HNSW index corruption during vacuum.

### 1.0 Upgrade Trap

With iterative scan on by default, a query that filters by distance (`WHERE embedding <-> $1 < 5 ORDER BY ... LIMIT n`) can regress. Before the upgrade, move the distance filter outside a materialized CTE:

```sql
WITH nearest AS MATERIALIZED (
  SELECT id, embedding <-> $1 AS distance FROM items ORDER BY distance LIMIT 5
)
SELECT id FROM nearest WHERE distance < 5 ORDER BY distance;
```

The fallback is `ALTER DATABASE dbname SET hnsw.iterative_scan = off`.

## Index Choice

- HNSW is the production default above `500K` vectors. Use IVFFlat only when build time or memory dominates (HNSW costs about 3× memory and 30× build time).
- IVFFlat loses recall on tables whose data distribution drifts; plan a rebuild. Create it after the table has representative data.
- Prefer `halfvec` when float32 storage cost matters: index storage falls by about 60% with negligible recall loss at 1536 dims.

| Setting | Starting point | Direction |
|---------|----------------|-----------|
| HNSW `m` | 16; 32–64 for high recall | more recall, more memory |
| HNSW `ef_construction` | 64–128 | more recall, slower build |
| `hnsw.ef_search` | 40–200 | runtime recall/latency trade |
| IVFFlat `lists` | `rows / 1000` up to 1M rows, `sqrt(rows)` above | — |
| `ivfflat.probes` | `sqrt(lists)` | more recall, slower query |

Build with `CREATE INDEX CONCURRENTLY` and watch `pg_stat_progress_create_index`. HNSW builds slow down sharply once the graph exceeds `maintenance_work_mem`.

## Filtered Search

On pgvector 0.8, enable iterative scan for any query with a `WHERE` filter. Without it, only `ef_search` candidates reach the filter and selective filters return too few rows.

| Strategy | When to use |
|----------|-------------|
| Iterative scan `relaxed_order` | Medium selectivity; approximate ordering is acceptable |
| Iterative scan `strict_order` | Exact distance order required |
| Exact scan over a B-tree-filtered subset | Filtered set `< 10K` rows |
| Partial HNSW index or partition per filter value | Few distinct, high-traffic filter values |

`hnsw.max_scan_tuples` (default 20000) and `hnsw.scan_mem_multiplier` bound the extra work. Raise them only when results are still short.

## Validation

- Measure recall, not only latency: run the same query with `SET LOCAL enable_indexscan = off` for the exact result and compare overlap at k. Tune when recall@10 is below 0.8.
- `Seq Scan` on a vector query means a missing `ORDER BY ... LIMIT`, an operator that does not match the index opclass, or no index.
- Keep the index in cache; check `idx_blks_hit / (idx_blks_hit + idx_blks_read)` in `pg_statio_user_indexes`.

## Leaving pgvector

Stay on pgvector when hybrid relational and vector queries share one transaction. Move to a dedicated vector DB only when raw QPS is the binding constraint, the recall budget is tighter than HNSW with iterative scan delivers, or sparse + dense + lexical fusion is required. Evaluate `pgvectorscale` (StreamingDiskANN) when the working set exceeds RAM.
