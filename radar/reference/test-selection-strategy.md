# Test Selection & Prioritization Strategy

Purpose: Cut CI time without throwing away signal. Read this when Radar runs in `SELECT` mode or when suites are too slow to run fully on every change.

## Changed-File Based Selection

| Runner | Command |
|--------|---------|
| Vitest | `npx vitest run --changed origin/main`; `npx vitest related --run <files>` |
| Jest | `npx jest --changedSince=main`; `--findRelatedTests <files>`; `--onlyFailures` |
| pytest | `pytest --testmon` (needs `pytest-testmon`) |
| Go | `go test` on the package list from `git diff --name-only main -- '*.go'` |
| Rust | `cargo nextest run -p <crate>`; `--partition count:1/4`; `-E 'test(<module>::)'` |
| Monorepo | `turbo run test --filter=...[origin/main]`; `pnpm --filter "...[origin/main]" run test`; `nx affected -t test --base=main` |

Shallow CI checkouts break every "changed since" command; fetch the merge base first.

## Fail-Likely-First Prioritization

| Priority | Category | Meaning |
|----------|----------|---------|
| `P0` | Last-Failed | Failed in the last CI run |
| `P1` | Direct | Directly related to changed files |
| `P2` | Dependent | Import / dependency graph fallout |
| `P3` | Proximate | Same module or directory |
| `P4` | Full | Everything else |

Run `P0 -> P1 -> P2` before you consider skipping a risky merge.

## Incremental Execution Pipeline

| Gate | Includes | Time Budget | Typical Outcome |
|------|----------|-------------|-----------------|
| Fast | Lint, type check, unit `P0 + P1` | `<= 2min` | PR block |
| Integration | Related integration and contract tests | `<= 5min` | PR block |
| Full | All tests, optional mutation, performance, security | `<= 15min` | main or nightly |

Related CI planning from the broader test-DX perspective: `Gate 1` lint + type check `< 1min`, `Gate 2` affected unit tests `< 3min`, `Gate 3` affected integration tests `< 5min`. Use the stricter gate when the pipeline already supports it.

Retries surface flakes; they never hide failures. Limits → `flaky-test-guide.md`.

## Skip Conditions

Safe skip candidates:

- docs-only changes
- pure asset changes with no executable code impact
- config changes that provably cannot affect runtime behavior

Unsafe skip candidates:

- schema changes
- dependency upgrades
- shared library changes
- test utilities or global setup changes

## Decision Rule

Use the smallest selection strategy that still covers:

1. last failures
2. directly changed behavior
3. high-value dependents
4. integration contracts touched by the change

If that still exceeds the budget, optimize sharding or caching before weakening the gate.

## Agent-Readable Test Output

Apply when tests run inside an agent loop (CI-driven fix loops, `nexus quell`, long-running swarms). Source: `anthropic.com/engineering/building-c-compiler` (2026-02-05).

| Rule | Why |
|------|-----|
| Console output = a few lines; full detail to a file the agent can `grep` | Verbose stdout is context pollution; the agent pays for every line on every iteration |
| Emit **pre-computed** aggregates (pass/fail counts, per-category rates) | Otherwise the agent burns reasoning re-deriving totals it could have read |
| Log failures with a fixed `ERROR` prefix, cause on the **same line** | Grep-ability requires one record per line — multi-line stack-first output is unsearchable |
| Provide a `--fast` subset flag (1-10% sample), **deterministic per agent, random across agents** | Agents have no time sense and will run the full suite for hours; deterministic per-agent keeps a regression attributable to the agent that caused it |
| A near-perfect verifier is a precondition, not a nice-to-have | An autonomous agent optimizes exactly what the verifier measures — a weak oracle makes it solve the wrong problem confidently |

The last row is the load-bearing one: before starting any autonomous fix loop, verify the suite actually discriminates correct from incorrect behavior. Pair with `_common/LOOP_PRECONDITIONS.md` (completion oracle).
