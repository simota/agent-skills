# Multi-Language Testing

Purpose: Radar's per-language defaults, version traps, and tool choice outside the TS/JS baseline. Test syntax is model-known; the repository's existing framework wins.

## Language Detection

| Indicator | Language | Default Framework | Coverage Tool |
|-----------|----------|-------------------|---------------|
| `pytest.ini` / `pyproject.toml` | Python | pytest | coverage.py / pytest-cov |
| `go.mod` | Go | `testing` / testify | `go test -cover` |
| `Cargo.toml` | Rust | `cargo test` | llvm-cov / tarpaulin |
| `pom.xml` / `build.gradle` | Java | JUnit 5 / 6 | JaCoCo |
| `vitest.config.*` / `jest.config.*` | TypeScript / JS | Vitest / Jest | v8 / istanbul |

## Python

- Use `pytest.mark.parametrize` for boundary coverage and yield fixtures for cleanup.
- `pytest-asyncio` 1.0 removed the `event_loop` fixture. Use `@pytest.mark.asyncio(loop_scope="...")`, `@pytest_asyncio.fixture(loop_scope="...")`, and `asyncio_default_fixture_loop_scope`. See the [changelog](https://pytest-asyncio.readthedocs.io/en/stable/reference/changelog.html).
- Coverage gate: `pytest --cov=src --cov-report=term-missing --cov-fail-under=80`.

## Go

- Prefer table-driven tests with named cases.
- Use `require` for setup checks and `assert` for multiple follow-up expectations.
- Use `httptest` for handler tests; generate mocks with gomock or mockery instead of handwritten deep stubs.
- Coverage: `go test ./... -coverprofile=coverage.out`, then `go tool cover -func=coverage.out` for the 80% gate on the total.

## Rust

- Keep unit tests in-module for private behavior and integration tests in `tests/` for public API.
- Prefer `cargo-nextest` in CI: per-test process isolation and faster runs ([nexte.st](https://nexte.st/)).
- `cargo-mutants` integrates with nextest: `cargo mutants --test-tool nextest`.
- Wrap async tests in `tokio::time::timeout` so a deadlock fails instead of hanging.

### Tooling Selection

| Concern | Tool | When to reach for it |
|---------|------|----------------------|
| Property-based | `proptest` (default) / `quickcheck` | Invariants over a generated input domain. proptest has richer shrinking + a persisted regression corpus (`proptest-regressions/`); quickcheck is lighter for simple `Arbitrary` cases. |
| Snapshot | `insta` | Lock complex output (serialized structs, rendered text, error chains). `cargo insta review` for the accept/reject workflow; prefer inline snapshots for small values. |
| Benchmark / perf-regression | `criterion` | Statistical micro-benchmarks with regression detection across runs. Keep in `benches/`, not in the unit suite (don't gate PRs on noisy bench numbers — track trend). |
| Fuzzing | `cargo-fuzz` (libFuzzer) | Parsers, decoders, untrusted-input boundaries. **Requires nightly, Unix-only** (no Windows). Seed a corpus; distinct from proptest — fuzzing is coverage-guided and unbounded. |
| UB in `unsafe` | `cargo +nightly miri test` | Any crate with `unsafe`, raw pointers, or FFI. Gate critical `unsafe` modules in a nightly CI job. |
| Concurrency permutations | `loom` | Lock-free / atomics / hand-rolled synchronization. Explores interleavings under `#[cfg(loom)]` — `tokio::test` alone cannot find these races. |

Coverage — **prefer `cargo-llvm-cov`** (source-based, the accurate default): `cargo llvm-cov --fail-under-lines 80`. `tarpaulin` is Linux-first and less precise on branch/`async` coverage. `llvm-cov` has known limitations on Windows GNU/MSVC targets.

## Java

- Use JUnit 5.12+ or JUnit 6 (requires Java 17+; adds `@ParameterizedClass` and Kotlin `suspend fun` tests).
- Use `@Nested` for scenario grouping and parameterized tests for boundary matrices.
- Use Mockito only at true collaboration boundaries.
- JaCoCo: a `BUNDLE` rule with `LINE` `COVEREDRATIO` minimum `0.80`.

## Cross-Language Rules

| Concern | Preferred Pattern |
|---------|-------------------|
| Setup sprawl | Extract factories or fixtures, not opaque mega-helpers |
| Async | Use framework-native async support, not sleeps |
| External calls | Mock/stub by boundary |
| Coverage | Enforce a minimum threshold in CI and inspect diff coverage separately |
| Readability | Prefer explicit behavior names over numbered tests |
