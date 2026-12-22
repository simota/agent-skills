# Migration Patterns

Purpose: Use this file when planning safe schema changes, rollback, or online DDL tooling.

Contents:
1. Safe change decision tree
2. Expand-contract pattern
3. Zero-downtime index creation
4. Framework rollback limits
5. Pre-migration checklist
6. Zero-downtime DDL toolchain (Atlas / pgroll / Squawk / Strong Migrations / pg-osc / gh-ost)

## Safe Change Decision Tree

```text
Schema change needed
├── Adding new?
│   ├── New table -> CREATE TABLE (safe)
│   ├── New nullable column -> ADD COLUMN (safe)
│   ├── New NOT NULL column -> Expand-contract
│   └── New index -> Online / concurrent creation
├── Modifying existing?
│   ├── Rename column -> Expand-contract
│   ├── Change type -> Verify conversion safety first
│   ├── Add constraint -> Validate existing data first
│   └── Change default -> Usually safe
└── Removing?
    ├── Drop column -> Backup first, then phased removal
    ├── Drop table -> Backup required, irreversible
    ├── Drop index -> Safe, but verify query impact
    └── Drop constraint -> Safe, but verify integrity risk
```

## Expand-Contract Pattern

| Phase | Goal | Required actions |
|------|------|------------------|
| Expand | Introduce the new structure safely | Add new column/table, keep it nullable, dual-write if needed |
| Migrate | Backfill and validate | Batch copy data, validate consistency, add `NOT NULL` only after backfill |
| Contract | Remove the old structure | Switch reads, remove sync path, drop old column only after verification |

## Zero-Downtime Index Creation

PostgreSQL: `CREATE INDEX CONCURRENTLY`, outside a transaction. MySQL 8.0+: `ALGORITHM=INPLACE, LOCK=NONE`.

## Framework Rollback Limits

Use each framework's own create/run commands. Rollback differs:

| Framework | Rollback |
|-----------|----------|
| Prisma | No down migration: `prisma migrate resolve --rolled-back` only edits migration history |
| Drizzle | Manual (write reverse migration) |
| TypeORM / Knex / Alembic | `migration:revert` / `migrate:rollback` / `downgrade -1` |
| Liquibase | `liquibase rollbackCount 1` |
| Atlas | `atlas migrate down` |
| pgroll | `pgroll rollback` before `pgroll complete` (dual-schema views) |

## Pre-Migration Checklist

- Backup is available and verified
- Migration was tested on production-like data
- Rollback path was tested or explicitly marked backup-required
- Lock duration was estimated
- Disk space and index-build impact were checked
- Low-traffic window is selected if blocking work remains
- Post-migration monitoring is prepared

---

## Drizzle ORM Rules

**Key rules:**
- Always set `strict: true` in `drizzle.config.ts` — prevents silent data-loss migrations.
- Use `verbose: true` in CI to surface generated SQL for review.
- Run `drizzle-kit check` in CI before `drizzle-kit migrate` to detect breaking changes.
- Store generated migration files in version control; never hand-edit them.

---

## Prisma Version Trap

Pin the major version (`prisma@7`). The npm `latest` tag has pointed to a Prisma 8 release candidate ([changelog](https://www.prisma.io/changelog)), so an unpinned install or `npx prisma@latest` can change migration bookkeeping tables. Prisma 7 has no Rust engine binary: remove `binaryTargets` and any `prisma-engines` `COPY` step.

---

## Shadow Tables Pattern

Shadow tables allow zero-downtime schema changes on high-traffic tables by building the new schema alongside the old one.

1. **Create** the shadow table (`LIKE orders INCLUDING ALL`) with the new schema.
2. **Backfill** in batches with `ON CONFLICT (id) DO NOTHING`.
3. **Dual-write** — application writes to both tables simultaneously.
4. **Verify** row counts and checksums between tables.
5. **Cut over** — rename both tables in one transaction.
6. **Drop** the old table after a monitoring period (typically 1–7 days).

---

## Zero-Downtime DDL Toolchain

The shadow-table / expand-contract dance is mechanical; reach for tools instead of hand-rolling it. Pick by ecosystem and risk profile.

| Tool | Engine | Strategy | When to pick |
|------|--------|----------|-------------|
| **pgroll** (Xata) | Postgres | Dual-schema views; both old and new schema visible during rollout | Postgres app needs JSON-described migrations with explicit `pgroll start` / `pgroll complete` / `pgroll rollback` phases. Underpins Xata's web UI. |
| **Atlas** (Ariga) | Postgres / MySQL / Spanner / Snowflake / ClickHouse / etc. | Declarative HCL/SQL/ORM source → diff → migration plan; canary/parallel rollouts; deployment traces | Multi-engine fleets, schema-as-code review workflows, ORM (GORM / Sequelize / Prisma) source-of-truth. |
| **pg-osc** (shayonj) | Postgres | Trigger-based shadow table + audit-table swap | Postgres `ALTER TABLE TYPE` on > 50 GB table where `ALTER TABLE ... ALTER COLUMN ... TYPE` would hold `ACCESS EXCLUSIVE` too long. |
| **gh-ost** (GitHub) | MySQL | Triggerless; tails binlog (requires RBR), builds ghost table, replays binlog onto ghost, atomic swap | MySQL with heavy write load where pt-osc's trigger overhead is unacceptable. Not resumable. |
| **pt-online-schema-change** (Percona) | MySQL / MariaDB | Trigger-based; synchronous writes to ghost during copy | MySQL with `--resume` requirement (gh-ost can't resume); known/predictable trigger load. |
| **Squawk** | Postgres (lint only) | Static analysis of migration SQL: flags `ALTER TABLE ... ADD COLUMN NOT NULL`, `CREATE INDEX` without `CONCURRENTLY`, unsafe type changes, etc. | Pre-commit hook + CI gate for every Postgres migration. Combine with the toolchain above for runtime safety. |
| **Strong Migrations** (Ankane) | Rails / ActiveRecord (Postgres / MySQL / MariaDB) | Rails-aware static lint; educates with safer rewrite per detected anti-pattern; long migration `statement_timeout` separate from app | Rails repos — the gem of record; require `safety_assured { ... }` to bypass intentionally. |
| **Bytebase** | Postgres / MySQL / Oracle / Spanner / SQL Server / etc. | Web UI + GitOps approval; DBA review queue; environment-staged rollout | Org-wide change-management with role-based approval (DBA gate before prod). |
| **Liquibase** | Multi-engine | YAML/XML/SQL changesets; AI-generated rollback assistance | Java-heavy stacks and orgs already invested in Liquibase changelog format. |

**Decision rules:**
- Default to the framework migration tool (Alembic / TypeORM / Knex / ActiveRecord). Add Squawk in CI for Postgres or Strong Migrations for Rails — both are nearly free.
- Add pgroll or Atlas when you need true dual-schema coexistence (different application versions reading/writing different shapes simultaneously).
- pg-osc / gh-ost / pt-osc are for the single-table type-change problem, not whole-schema migrations.
- Bytebase or Liquibase is the right answer only when org-wide approval workflow trumps tool-of-the-ecosystem.
