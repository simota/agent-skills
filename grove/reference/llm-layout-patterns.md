# Layout Patterns Reference

**Purpose:** Standard LLM-optimized directory templates for common project types.
**Read when:** Designing new structure or recommending restructuring.

---

## Universal LLM Layer

Regardless of project type, apply this LLM optimization layer:

```
project/
├── CLAUDE.md                    # L1: Project rules (≤200 lines)
├── .claude/
│   ├── settings.json            # Tool & permission config
│   ├── rules/                   # L1.5: @imported rule modules
│   │   ├── coding-standards.md  #   Split by concern
│   │   ├── testing-policy.md
│   │   └── security-rules.md
│   └── skills/                  # L2: Project-specific skills
├── .agents/                     # Agent journals & memory
│   ├── PROJECT.md               #   Cross-agent activity log
│   └── memory/                  #   File-based persistence (Opus)
└── docs/
    ├── architecture.md          # L2: Read when relevant
    └── decisions/               # L3: ADRs, deep reference
```

**Key principles:**
- `.claude/` is the LLM's "home" — predictable, stable, cached
- `docs/` is the LLM's "library" — navigated on demand
- `.agents/` is the LLM's "notebook" — written to during work

---

## Pattern 1: Web Application (Next.js / React / Vue)

Framework-native layout plus the universal layer, with these LLM adjustments:

- `src/app/CLAUDE.md` holds page-specific conventions
- `lib/` uses domain-descriptive names (`auth.ts`, `api-client.ts`), not `utils.ts`
- Components split by `ui/` (design-system primitives) and `features/` for focused navigation
- `config/` separated for cache stability

---

## Pattern 2: API Service (Express / Fastify / Hono)

- Routes and services mirror the domain (`routes/users.ts`, `services/user-service.ts`) — grep-friendly
- Test structure mirrors `src/` — predictable navigation
- Scripts named by action (`seed-db.ts`, `migrate.ts`) — self-documenting
- `docs/api-spec.yaml` and `docs/architecture.md` at predictable paths

---

## Pattern 3: Monorepo (Turborepo / Nx / pnpm workspaces)

```
monorepo/
├── CLAUDE.md                    # Workspace-wide rules
├── .claude/
│   ├── rules/
│   │   ├── workspace-policy.md  # Cross-package conventions
│   │   └── dependency-rules.md  # Import boundary rules
│   └── skills/
├── packages/
│   ├── api/
│   │   ├── CLAUDE.md            # Package-specific overrides
│   │   ├── src/
│   │   └── tests/
│   ├── web/
│   │   ├── CLAUDE.md
│   │   ├── src/
│   │   └── tests/
│   └── shared/
│       ├── CLAUDE.md
│       └── src/
├── docs/
│   ├── architecture.md          # System-level architecture
│   └── package-boundaries.md    # Import rules visualization
├── scripts/
│   ├── setup.sh
│   └── check-boundaries.ts
└── config/                      # Shared configs (tsconfig, eslint)
```

**LLM optimization notes:**
- Each package has its own CLAUDE.md for scoped rules
- Root CLAUDE.md defines workspace-wide conventions
- `shared/` is explicitly named (not `common/` or `utils/`)
- `config/` at root for stable cache prefix

---

## Pattern 4: Python Package (FastAPI / Django / CLI)

- `src/{package_name}/` split into `api/` (HTTP layer), `domain/` (business logic), `infrastructure/` (DB, external services), and `config.py`
- Tests mirror that split (`test_api/`, `test_domain/`)

---

## Migration Checklist

When restructuring an existing project:

1. **Map current structure** — `tree -L 3 --dirsfirst`
2. **Identify LLM pain points** — Which files are hard to find? Which are bloated?
3. **Draft target structure** — Use the closest pattern above as a starting point
4. **Plan file moves** — Generate a migration script (mv commands)
5. **Update references** — Fix import paths, CI configs, build scripts
6. **Add LLM layer** — CLAUDE.md hierarchy, `.claude/rules/`, `.agents/`
7. **Verify** — Run discovery test, check build, run tests
