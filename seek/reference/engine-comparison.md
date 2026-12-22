# Search Engine Comparison Guide

**Purpose:** Decision framework for search engine and vector DB selection.
**Read when:** Choosing between search engines or vector databases for a project.

General engine traits are model-known. Confirm version, license and price on the vendor's page before writing them into a recommendation.

---

## Full-Text Search Engines

```
Is your data > 100M documents?
  ├─ Yes → Elasticsearch or OpenSearch
  │   ├─ AWS-native? → OpenSearch
  │   └─ Multi-cloud / on-prem? → Elasticsearch
  └─ No
      ├─ Need Japanese support? → Elasticsearch/OpenSearch (kuromoji)
      ├─ Developer experience priority? → Meilisearch (≲10M docs)
      ├─ Typo tolerance critical? → Typesense (≲100M docs)
      └─ Already have ES expertise? → Elasticsearch
```

Licensing: Elasticsearch source is available under AGPLv3, SSPL 1.0 or Elastic License 2.0, and the default distribution ships under ELv2 ([Elastic](https://www.elastic.co/pricing/faq/licensing)). OpenSearch is Apache 2.0, Typesense GPL-3.0. Offering search as a managed service to third parties needs a license review before choosing Elasticsearch.

---

## Vector Databases

```
Already using PostgreSQL?
  ├─ Yes, < 5M vectors → pgvector HNSW (no new infra)
  ├─ Yes, 5-50M vectors → pgvector + pgvectorscale (StreamingDiskANN)
  └─ No or > 50M vectors
      ├─ Want zero ops? → Pinecone serverless
      ├─ Heavy filtering + vector? → Qdrant (ACORN algorithm)
      ├─ Multi-modal / enterprise RBAC? → Weaviate
      ├─ Billion-scale open source? → Milvus
      ├─ Rapid prototyping? → ChromaDB (~1M vectors)
      └─ Large scale + cost-sensitive? → Milvus self-hosted or Qdrant self-hosted
```

- pgvector IVFFlat only for < 500K vectors or batch workloads; pgvector 0.8+ iterative scans mitigate filtered-recall loss, earlier versions do not have them.
- Milvus RaBitQ 1-bit quantization (2.6+) trades recall for memory; measure recall@k on the golden set before enabling it.

---

## Hybrid Search Capability

| Capability | ES / OpenSearch | pgvector + pg | Weaviate | Qdrant | Milvus 2.5+ |
|-----------|-----------|---------------|---------|--------|--------|
| Fusion | Native RRF | Manual (SQL) | Native | Native (Query API) | Native |
| Lexical side | BM25 | tsvector (not BM25) | BM25 | Sparse vectors | BM25 on sparse vectors |
| Learned sparse | ELSER / Neural Sparse | — | — | Bring your own | Sparse field |
| Cross-encoder rerank | Inference API / app layer | App layer | Module | App layer | App layer |
| Filtered vector search | Pre/post filter | SQL WHERE | Filter | Payload filter (ACORN) | Metadata filter |

---

## Cost

Compare engines on the project's own numbers: storage × replicas, RAM for HNSW, query and ingest units, egress, and operator time. Take unit prices from the vendor's current calculator and record the date in the spec.

---

## Migration Paths

- **Elasticsearch → OpenSearch**: APIs diverged after the 7.10 fork. Inventory the features in use (ELSER, retrievers, ES|QL, kNN mappings) first. A 7.10.2 snapshot restores into OpenSearch 1.x and then moves up one major at a time; otherwise reindex, or use OpenSearch's Migration Assistant after checking its supported source versions.
- **Single DB → dedicated search**: add the engine alongside (dual-write or CDC) → migrate reads → remove search indexes from the primary DB → tune.
- **pgvector → dedicated vector DB**: export embeddings → dual-read and compare → switch primary retrieval → keep pgvector as fallback / for joined queries.
