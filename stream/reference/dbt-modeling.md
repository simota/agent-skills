# dbt Model Design

Purpose: canonical dbt layer structure, naming, materialization defaults, and test expectations for Stream output.

## Contents

1. Layer structure
2. Naming rules
3. Materialization defaults
4. Core tests
5. Engine baseline

## Engine Baseline

- **dbt v2** (the Rust-based Fusion engine, generally available since 2026-09 under the name `dbt`) is the engine for new projects; its Apache 2.0 subset is called dbt OSS. Confirm that every adapter and package the project uses supports v2 before migrating; otherwise stay on dbt Core 1.x. Install with `pip install dbt`, which replaces `pip install dbt-<adapter>`. Source: [dbt v2.0 is GA](https://docs.getdbt.com/blog/dbt-v2-is-ga)
- Static analysis defaults to `baseline`; use `strict` for the strongest guarantees.
- **Microbatch incremental strategy** (Core 1.9+) for large event tables; `hard_deletes` (`invalidate` / `new_record`) for snapshots.
- `--sample` for dev iteration and `catalogs.yml` for external Iceberg catalogs (Core 1.10+).
- **Data contracts** on models enforce column names, data types, and constraints at build time.
- **Model versions** pair with contracts to evolve schemas without breaking downstream — define `v1`, `v2` and let consumers migrate on their own cadence.
- **Semantic Layer** definitions live inside the corresponding model YAML.

Legacy migration order: contracts on critical marts → model versions on changing tables → Semantic Layer YAML → engine.

## Layer Structure

```text
models/
├── staging/
├── intermediate/
├── marts/
└── exposures/
```

### Roles

| Layer | Purpose | Rules |
|-------|---------|-------|
| `staging` | source-aligned cleanup | `1:1` with source tables; no joins |
| `intermediate` | business logic and enrichment | small, reusable, single-responsibility transforms |
| `marts` | business-facing outputs | `dim_*`, `fct_*`, `rpt_*` |
| `exposures` | BI or API dependencies | document downstream usage |

## Naming Rules

- `stg_{source}__{entity}`
- `int_{entity}_{verb}`
- `dim_{entity}`
- `fct_{event}`
- `rpt_{report}`

## Materialization Defaults

| Layer | Default |
|-------|---------|
| `stg_*` | `view` |
| `int_*` | `ephemeral` or `table` |
| `dim_*` | `table` |
| `fct_*` | `table` or `incremental` |
| `rpt_*` | `table` |

## Core Tests

Always define:
- `unique` and `not_null` on primary keys
- `relationships` on foreign keys
- range or business-rule tests for critical measures
