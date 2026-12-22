# Embedding Model Selection Guide

**Purpose:** Embedding model shortlist, selection order, and dimension-reduction rules for vector search.
**Read when:** Selecting an embedding model for vector or hybrid search.

Vendor lineups and prices change often: confirm the model ID, dimensions and price on the provider's page before writing them into a spec. Public leaderboard scores do not decide the choice; the project's own golden set does (`reference/evaluation-methods.md`).

---

## Shortlist

| Model | Dimensions | Max tokens | Multilingual | Notes |
|-------|------------|------------|-------------|-------|
| `text-embedding-3-large` (OpenAI) | 256-3072 | 8191 | Yes | Matryoshka |
| `text-embedding-3-small` (OpenAI) | 256-1536 | 8191 | Yes | Low-cost general use; Matryoshka |
| `voyage-4-large` / `voyage-4` / `voyage-4-lite` | 1024 default; 256, 512, 2048 | 32,000 | Yes | The 4 series shares one embedding space; `voyage-3-large` and `voyage-3.5` are legacy |
| `voyage-code-4`, `voyage-finance-2`, `voyage-law-2` | 1024 default | 32,000 (law: 16,000) | — | Domain-specific |
| `embed-v5.0-pro` / `embed-v5.0-fast` (Cohere) | 2048 default; 256-1536 | 128k | 100+ | Text and images; `float`/`int8`/`binary`; shared space — index with Pro, query with Fast |
| `embed-v4.0` (Cohere) | 1536 default; 256, 512, 1024 | 128k | Yes | Text and images; do not mix with v5 vectors in one index |
| `bge-m3` (open, MIT) | 1024 | 8192 | 100+ | Dense + sparse + late interaction in one model |
| `multilingual-e5-large-instruct` (open, MIT) | 1024 | 512 | 100+ | Free multilingual option |
| `nomic-embed-text-v1.5` (open, Apache 2.0) | 768 | 8192 | No | English only |
| `all-MiniLM-L6-v2` (open, Apache 2.0) | 384 | 256 | No | Minimal resources |
| `jina-colbert-v2` | multi-vector | — | 89 langs | Late interaction, for reranking |

Sources: [Voyage](https://www.mongodb.com/docs/voyageai/models/text-embeddings/), [Cohere](https://docs.cohere.com/docs/cohere-embed) (read 2026-12-22).

---

## Selection Order

1. **Self-hosted or free required** → multilingual: `bge-m3` or `multilingual-e5-large-instruct`; English only: `nomic-embed-text-v1.5`; minimal resources: `all-MiniLM-L6-v2`.
2. **Specialized corpus** (code, finance, legal, medical) → test a domain model against the best general one; general-purpose models fail on specialized corpora.
3. **API budget available** → low cost: `text-embedding-3-small` or `voyage-4-lite`; best quality: `voyage-4-large` or `embed-v5.0-pro`, decided on the golden set.
4. **Chunks above 8K tokens** → Voyage (32K) or Cohere (128K).
5. **Japanese text** → multilingual models only, evaluated on Japanese queries.

Changing the embedding model means re-embedding the whole corpus into a new index generation; vectors from different spaces cannot be compared.

---

## Distance Metric and Dimensions

- Cosine by default for text embeddings; inner product only for pre-normalized vectors. The index operator class and the query operator must match.
- Prefer native Matryoshka reduction over PCA; PCA typically loses 5-10% more quality at the same dimension and needs re-normalization.

| Dimensions (from 3072) | Quality (relative) | Storage |
|-----------|-------------------|---------|
| 1536 | ~98% | 50% |
| 512 | ~94% | 17% |
| 256 | ~91% | 8% |

Treat these as planning values and measure the loss on the golden set before fixing the dimension.
