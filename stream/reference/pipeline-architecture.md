# Pipeline Architecture

Purpose: choose the right pipeline mode and core architecture before designing detailed components.

## Contents

1. Batch vs streaming matrix
2. Decision rules
3. Architecture patterns
4. ETL vs ELT

## Batch vs Streaming Decision Matrix

| Factor | Batch | Streaming | Hybrid |
|--------|-------|-----------|--------|
| Latency requirement | hours to days | seconds to minutes | mixed |
| Data volume | large and bounded | continuous | both |
| Processing complexity | complex joins and aggregations | simpler incremental transforms | both |
| Cost sensitivity | high | moderate | balanced |
| Replay requirement | easy | harder | depends |

## Decision Rules

- `latency < 1 minute` -> streaming candidate
- `volume > 10K events/sec` + low latency -> Kafka + Flink/Spark
- complex analytics without sub-minute latency -> batch
- mixed operational + analytical outputs -> hybrid

## Architecture Patterns

### Lambda Architecture

Use only when legacy constraints require separate batch and speed layers. Avoid for new systems when Kappa or hybrid designs are sufficient.

### Kappa Architecture

Use when stream processing can be unified around an immutable log and replay is a first-class requirement.

### Medallion Architecture

Use for lakehouse-style pipelines with progressive refinement:
- `Bronze`: raw
- `Silver`: cleaned and standardized
- `Gold`: business-ready outputs

### Open Lakehouse on Apache Iceberg

Default to Iceberg for new lakehouses unless a downstream engine forces Delta or Hudi. Before relying on V3 features such as Deletion Vectors, confirm that every reading and writing engine supports them.

- **Kafka Iceberg Topics** (see `streaming-kafka.md`) expose closed Kafka segments as an Iceberg table, removing a copy job between Bronze and Silver for log-style data.
- **dbt Semantic Layer** (see `dbt-modeling.md`) sits above Gold as the metric-level contract surface, replacing one-off BI SQL.
- **External Iceberg catalogs in dbt** (`catalogs.yml`) write from dbt to Iceberg tables without a separate catalog-management layer.

### Streaming Lakehouse (Iceberg + Flink) vs Kappa

When the workload mixes long-history batch with short-history streaming, use a **streaming lakehouse**: Iceberg is the system of record, Flink is the real-time processor, the same Iceberg tables are queried by Spark / Trino for batch. This is a *generalisation* of Kappa, not a replacement — use it when the team is willing to operate Iceberg + Flink and the question "what was the state at time T?" must be answerable from one place.

## ETL vs ELT

| Aspect | ETL | ELT |
|--------|-----|-----|
| Transform location | before load | after load |
| Best for | constrained destinations or legacy systems | powerful warehouses |
| Data volume | small to medium | medium to large |
| Flexibility | lower | higher |
| Common stack | Airflow + Python | dbt + Snowflake/BigQuery |

Rules:
- cloud warehouses usually favor ELT
- constrained operational databases usually favor ETL
