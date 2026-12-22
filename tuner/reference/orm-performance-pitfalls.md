# ORM Performance Pitfalls

Purpose: Use this file when the bottleneck sits in ORM-generated SQL, hydration, serialization, or ORM choice.

## ORM Pitfalls

| ID | Pitfall | Typical ORM | Response |
|----|---------|-------------|----------|
| `OP-01` | object hydration cost | TypeORM, Sequelize | use raw SQL or lighter mapping for large result sets |
| `OP-02` | cold-start delay | Prisma 6 and older (native engine) | measure serverless overhead |
| `OP-03` | serialization overhead | Prisma | re-measure on high-throughput endpoints |
| `OP-04` | lazy-loading trap | all ORMs | use explicit eager loading |
| `OP-05` | production `synchronize: true` | TypeORM | forbid in production |
| `OP-06` | over-fetching | all ORMs | use explicit `select` |
| `OP-07` | over-wide transaction scope | all ORMs | shrink transaction boundaries |
| `OP-08` | false type-safety assumptions | TypeORM and similar | validate runtime behavior |

## When to Switch to Raw SQL

- analytical queries with many joins, grouping, or window functions
- bulk operations on `10,000+` rows
- DB-specific features the ORM cannot express well
- high-throughput APIs around `1000+ RPS`

Recommended hybrid:
- CRUD -> ORM
- reporting and analytics -> raw SQL
- bulk operations -> raw SQL or DB-native bulk tools

## ORM Selection

General performance order for CRUD-heavy paths:

```text
Drizzle ≈ raw SQL > Prisma 7 >> TypeORM > Sequelize
```

| Situation | Choice |
|-----------|--------|
| Serverless / edge | Drizzle (bundle size and cold start) |
| Rapid development, strong DX | Prisma 7, with the patch version verified |
| N+1-critical reporting | Drizzle Relational Queries or raw SQL |
| Legacy TypeORM or Sequelize migration | evaluate Prisma 7 or Drizzle |
| JVM modernisation | Hibernate 7.x with explicit `FetchProfile` / `EntityGraph` / `JOIN FETCH`; Hibernate has no runtime N+1 detector, so use OpenTelemetry or session metrics |

### Prisma Version Traps

- npm `latest` for `prisma` resolves to the **Prisma 8 release candidate**. Pin `prisma@7` and `@prisma/client@7` for production until 8.0.0 is final (`https://www.prisma.io/docs/orm/release-status`).
- Prisma 7 replaced the Rust query engine with a TypeScript/WASM query compiler. Vendor benchmarks show faster cold starts and large `findMany` reads, but a regression against Prisma 6 was reported on some workloads (`https://github.com/prisma/prisma/issues/29099`). Benchmark the exact patch you ship.
- Prisma 6 security patches ended on 2026-11-19.

## Review Checklist

- `findMany()` or equivalent uses explicit `select`
- relations use eager loading where appropriate
- no DB query runs inside loops
- transaction scope is minimal
- ORM bulk writes are not used for `10,000+` row operations
- production does not use `synchronize: true`
- generated SQL is reviewed with `EXPLAIN ANALYZE`
