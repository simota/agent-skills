# Search Scaling Guide

**Purpose:** Sizing thresholds and cache rules for search infrastructure.
**Read when:** Planning capacity, sharding, replication, or caching for search systems.

---

## Elasticsearch/OpenSearch

| Shard Size | Status | Action |
|-----------|--------|-------|
| < 1 GB | Too small | Merge shards or reduce shard count |
| 10-50 GB | Ideal | — |
| > 50 GB | Too large | Split index, add time-based partitioning |

| Data Size | Shards | Replicas | Notes |
|-----------|--------|----------|-------|
| <10M docs | 1-2 | 1 | Single node sufficient |
| 10-100M docs | 3-5 | 1-2 | Distribute by time or category |
| 100M-1B docs | 5-20 | 2 | Consider ILM policies |
| >1B docs | 20+ | 2-3 | Shard by tenant or region |

When the two tables disagree, shard size decides.

```
Total storage = source data × indexing factor × (1 + replicas)
Indexing factor ≈ 1.1-1.5 for text, 2-3 for vectors
```

ILM defaults to start from: roll over at 50 GB or 7 days, force-merge to one segment in warm, searchable snapshot at 30 days. A delete phase needs an agreed retention period; never default it.

---

## pgvector

| Vector Count | Index Type | RAM Needed (1536d) |
|-------------|-----------|-----------|
| < 100K | IVFFlat | ~1 GB |
| 100K-1M | HNSW | 2-8 GB |
| 1M-10M | HNSW + partitioning by tenant/category | 8-80 GB |
| > 10M | pgvectorscale or a dedicated vector DB (`reference/engine-comparison.md`) | Varies |

| Profile | `m` | `ef_construction` | `hnsw.ef_search` |
|---------|-----|-------------------|------------------|
| High recall (RAG, research) | 24 | 256 | 100 |
| Balanced (general search) | 16 | 200 | 40 |
| Low latency (suggestions) | 12 | 128 | 20 |

`ef_search` must be at least the query's `LIMIT`, or fewer rows come back.

---

## Caching

| Layer | Holds | TTL |
|-------|-------|-----|
| CDN / edge | Trending, public results only | 1-5 minutes |
| Application (Redis) | Exact-match query results | 5-15 minutes |
| Embedding cache | Query text → vector | 24 hours; key includes model and dimension |

- Event-based invalidation for inventory and price; TTL for content; include the mapping version in the key.
- When the corpus is not uniformly public, cache keys and TTLs follow `reference/authorization.md` §6.

---

## Monitoring

Cover P50/P95/P99 search latency, embedding and rerank latency, QPS, indexing rate, zero-result rate, periodic offline recall@k, embedding-cache hit rate, and engine health (heap, circuit breakers, merge queue, disk). SLO ownership → `Beacon`.
