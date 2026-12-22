# Streaming Architecture — Kafka Design

Purpose: topic, consumer, schema, and delivery guidance for event-driven and Kafka-based pipelines.

## Contents

1. Topic design
2. Consumer-group rules
3. Event schema
4. Delivery guarantees
5. Outbox and processing patterns

## Topic Design

```yaml
topic_naming_convention:
  pattern: "{domain}.{entity}.{event}"
  examples:
    - "orders.order.created"
    - "users.profile.updated"
    - "payments.transaction.completed"
```

### Topic Configuration Rules

| Setting | Rule |
|---------|------|
| Partitions | `10x` expected peak throughput in MB/s |
| Minimum partitions | `3` |
| Practical maximum | `100` per topic |
| Production retention | `7d` by default, extend for replay needs |
| Compacted retention | effectively infinite for state topics |
| Replication factor | prod `3`, staging `2`, dev `1` |

Anti-pattern guards:
- do not create a god topic
- do not use `1` partition for scalable workloads
- do not jump to `1000` partitions without a hard need

## Consumer Group Rules

```yaml
consumer_groups:
  naming: "{service}-{purpose}"
  examples:
    - "analytics-aggregator"
    - "notification-sender"
    - "audit-logger"
```

Rules:
- `consumers <= partitions`
- scale off consumer lag, not guesswork
- separate groups by purpose, not convenience

## Event Schema

Required metadata:
- `event_id`
- `event_type`
- `timestamp`
- `version`
- `source`
- `correlation_id`
- `data`

Compatibility rules:
- allow additive fields
- do not remove fields or change types without versioning
- use Schema Registry for shared or critical streams

Recommended event size: `1KB-10KB`. If payloads grow beyond that, prefer reference patterns.

## Delivery Guarantees

| Level | Use When | Notes |
|-------|----------|-------|
| At-most-once | loss is acceptable | avoid for business-critical data |
| At-least-once | default | combine with idempotent consumers |
| Exactly-once | narrow Kafka-to-Kafka cases | external systems still need idempotent sinks |

Prefer "effectively once": `acks=all` + manual commit after processing + idempotent sink or deduplication.

## Outbox And Processing Patterns

Use Outbox when DB writes and event publication must remain atomic:
1. write business data and outbox record in one DB transaction
2. capture outbox changes with CDC
3. publish to Kafka from the CDC pipeline

Common processing shapes:
- stateless transform
- windowed aggregation
- stream-table join

Operational guards:
- use manual commit after successful processing
- send poison pills to a DLT/DLQ
- track consumer lag, throughput, error rate, rebalance frequency, disk usage, and under-replicated partitions

## Platform Baseline

- **Kafka 4.x is KRaft-only.** Clusters on ZooKeeper must migrate to KRaft before upgrading to 4.0+. Source: [Kafka 4.0 announcement](https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/)
- **KIP-848 consumer group protocol** is GA since 4.0 and opt-in through `group.protocol=consumer`; it shortens rebalances in large consumer groups. Source: [Consumer Rebalance Protocol](https://kafka.apache.org/41/operations/consumer-rebalance-protocol/)
- **Queues for Kafka (KIP-932, share groups)** is production-ready since 4.2. Use share groups for per-record queue semantics, not for ordered streams. Clusters with fewer than 3 brokers must set `share.coordinator.state.topic.replication.factor` and `share.coordinator.state.topic.min.isr` to 1 first. Source: [Kafka 4.2 upgrade notes](https://kafka.apache.org/42/getting-started/upgrade/)
- **Tiered Storage** (3.9+): closed segments offload to S3 / GCS / Azure Blob via `RemoteStorageManager`; treat broker disk as a working-set cache.
- **Iceberg Topics**: only **closed segments** are exposed to Iceberg consumers, so this is **not** sub-second real-time. For sub-second joins, keep a Flink / Kafka Streams consumer next to the broker.
- **Flink** is the default processor when the workload is more than stateless transforms; Kafka Streams fits JVM-only, tightly-coupled topologies. Flink 2.0 removed the DataSet API: use the Table API or DataStream API.

### When To Reach For Each Storage Tier

| Need | Default |
|------|---------------|
| Replay last `7 d` for incident recovery | Broker-local retention; standard Kafka |
| Replay last `90 d+` for backfills | Tiered Storage with closed-segment offload |
| Run Spark / Trino / Flink batch on the same data without re-publishing | Iceberg Topics on object storage |
| Sub-second stream-stream join over hours of state | Flink with RocksDB state backend (or Kafka Streams equivalent) — not Iceberg |
