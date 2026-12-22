# Directory Templates

Purpose: Use this reference when you need a default repository layout for a detected language, framework, or monorepo strategy.

## Contents

- Universal base structure
- Single-repo conventions by language
- Monorepo conventions by language
- Detection rules

Framework-native trees are model-known; follow the detected framework's official layout and apply the conventions below.

---

## Universal Base Structure

Default base when it matches the language and framework (Go uses `cmd/` and `internal/` instead of `src/`):

```
{project}/
├── src/                    # Source code
├── tests/                  # Test files
├── docs/                   # Documentation (see docs-structure.md)
├── scripts/                # Helper scripts (setup, seed, deploy)
├── tools/                  # Internal CLI/TUI tools
├── config/                 # Configuration files
├── infra/                  # Infrastructure as Code
├── .github/                # CI/CD workflows
├── .agents/                # Agent journals
│   └── PROJECT.md
├── README.md
├── CHANGELOG.md
└── LICENSE
```

---

## TypeScript / JavaScript

### Key Conventions

- Barrel exports (`index.ts`) per feature module
- Path aliases in `tsconfig.json`: `@/features/*`, `@/shared/*`
- Co-located types within feature modules
- Test directory mirrors `src/` structure

---

## Python

### Key Conventions

- Package name matches `pyproject.toml` `[project.name]`
- `__init__.py` with explicit `__all__` for public API
- `conftest.py` at test root for shared fixtures
- Type hints throughout, validated by mypy/pyright

---

## Go

### Key Conventions

- `cmd/` for binaries, `internal/` for private, `pkg/` for public
- Unit tests co-located with source (`*_test.go`)
- Integration tests in separate `tests/` directory
- No `src/` directory (Go convention)
- Flat package structure preferred over deep nesting

---

## Rust

### Key Conventions

- Unit tests inline with `#[cfg(test)] mod tests`
- Integration tests in `tests/` directory
- Workspace for multi-crate projects
- `benches/` for criterion benchmarks

---

## Monorepo

### Key Conventions (JS/TS Monorepo)

- `apps/` for deployables, `packages/` (or `libs/`) for shared
- Each package has its own `package.json` and `tsconfig.json`
- Shared configs in `packages/config/`
- Root `docs/` for project-wide documentation
- Per-app docs in `apps/{app}/docs/` if needed

---

## Python Monorepo

### Key Conventions (Python Monorepo)

- uv workspace: define members in `pyproject.toml` under `[tool.uv.workspace]`
- Pants/Bazel: declare dependencies explicitly in `BUILD` files
- Give each package its own `pyproject.toml`
- Use one shared lock file (`uv.lock`) to keep versions aligned
- Reference sibling packages through `[tool.uv.sources]` with `workspace = true`

---

## Go Monorepo

### Key Conventions (Go Monorepo)

- Define workspace members with `go.work` (Go 1.18+)
- Give each service its own `go.mod`
- Use `pkg/` for shared libraries that may be imported publicly
- Use `internal/` for code that must stay private to the module
- Treat `services/*/cmd/` as the entrypoint for each service
- In CI, keep every module buildable without relying on `go.work`

---

## Java / Kotlin Monorepo

### Key Conventions (Java/Kotlin Monorepo)

- Gradle: define modules with `include()` in `settings.gradle.kts`
- Maven: define modules in the parent `<modules>` section
- Use `buildSrc/` in Gradle to share build logic
- Use convention plugins to keep build settings aligned
- Declare inter-module dependencies explicitly, for example `implementation(project(":core"))`
- Use a BOM (Bill of Materials) to centralize dependency versions

---

## Monorepo Detection Rules

| Indicator | Type | Tool |
|-----------|------|------|
| `turbo.json` + `pnpm-workspace.yaml` | JS/TS | Turborepo |
| `nx.json` | JS/TS | Nx |
| `lerna.json` | JS/TS | Lerna (Legacy) |
| `go.work` | Go | Go Workspace |
| `pyproject.toml` with `[tool.uv.workspace]` | Python | uv |
| `pants.toml` | Python/Multi | Pants |
| `MODULE.bazel` | Multi | Bazel |
| `WORKSPACE` or `WORKSPACE.bazel` | Multi | Bazel 8 or earlier (support removed in Bazel 9; migrate to Bzlmod) |
| `settings.gradle.kts` with `include` | JVM | Gradle |
| Parent `pom.xml` with `<modules>` | JVM | Maven |
| `Cargo.toml` with `[workspace]` | Rust | Cargo |

---

## Directory Responsibility Matrix

| Directory | Owner Agent | Purpose | Required |
|-----------|------------|---------|----------|
| `src/` | Builder, Artisan | Source code | Yes |
| `tests/` | Radar, Voyager | Test files | Yes |
| `docs/` | Scribe, Quill, Atlas, Gateway, Canvas | Documentation | Yes |
| `scripts/` | Builder | Helper scripts | Recommended |
| `tools/` | Builder | Internal CLI/TUI | Optional |
| `config/` | Gear | Environment config | Recommended |
| `infra/` | Scaffold | IaC | Optional |
| `.github/` | Gear, Guardian | CI/CD | Recommended |
| `.agents/` | All agents | Journals | Yes |
