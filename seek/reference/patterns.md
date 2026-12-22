# Search Design Patterns

**Purpose:** Defaults, traps and selection rules for full-text, vector, and hybrid search. Mapping JSON and query syntax are model-known; verify them against the installed engine version.
**Read when:** Designing index mappings, query strategies, or ranking pipelines.

---

## Full-Text

| Use Case | Tokenizer | Filters | Notes |
|----------|-----------|---------|-------|
| English text | `standard` | `lowercase`, `stop`, `stemmer` | Default for most cases |
| Japanese text | `kuromoji_tokenizer` (`mode: search`) | `kuromoji_baseform`, `kuromoji_part_of_speech`, `ja_stop`, `kuromoji_stemmer`, `lowercase` | Requires analysis-kuromoji plugin |
| Autocomplete | `edge_ngram` | `lowercase` | Index-time ngram, search-time standard → `reference/suggest-design.md` |
| Exact match | `keyword` | `lowercase` | For filters and facets |

- Use multi-fields when the same content needs keyword search, autocomplete, and exact match.
- Synonyms: `synonym_graph` in the **search** analyzer with `updateable: true`, so a synonym change needs a reload, not a reindex. An updateable filter cannot be used in an index analyzer.
- Any analyzer or mapping change to an existing field means a new index, a reindex, and an alias switch.

---

## Vector

- pgvector baseline: HNSW, `vector_cosine_ops`, `m = 16`, `ef_construction = 200`; the query operator (`<=>`) must match the operator class, or the index is not used. Tuning profiles → `reference/scaling-guide.md`.
- Filtered vector search: measure recall at low, medium and high filter selectivity. A post-filter on a selective predicate returns fewer than K rows.
- Documents with semantically distinct sections (title vs body): separate embeddings, fused with RRF.
- Dimension reduction → `reference/embedding-models.md`.

---

## Hybrid

```
Query → [BM25] → Top-N₁ ┐
     ↘ [Vector] → Top-N₂ ┴→ [Fusion: RRF / weighted] → Top-K → [Reranker] → Final Top-K
```

`RRF_score(d) = Σ 1 / (k + rank_i(d))`, default `k = 60`, over the authorized candidates only (`reference/authorization.md` §3).

| Strategy | When to Use | Cost |
|----------|------------|------|
| RRF | Default for hybrid, no labels | Equal weight assumed |
| Weighted Sum | Labeled data and normalized scores available | Needs tuning per corpus |
| Cross-Encoder Rerank | High-precision RAG | 50-100ms latency |
| ColBERT Late Interaction | High recall + speed | Multi-vector storage per doc |
| SPLADE + ColBERT | Learned sparse + late interaction | Two-model complexity |

PostgreSQL `ts_rank` is not BM25. State it when the spec says "BM25" on Postgres, or use an extension that provides BM25.

Reranker choice → `reference/rerank-design.md`. Shards, replicas and caches → `reference/scaling-guide.md`.
