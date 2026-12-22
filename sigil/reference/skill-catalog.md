# Skill Catalog

Purpose: load this during `DISCOVER` to map detected frameworks to likely high-value skills and to preserve known migration paths during evolution.

## Contents

1. Candidate names by framework
2. Cross-framework skills
3. Discovery priority
4. Evolution-path usage
5. Worked examples

## Candidate Names By Framework

Names follow `new-<thing>` for Micro scaffolds and `<topic>-pattern` or a topic name for Full skills. Treat the table as a starting set: keep only candidates the project performs repeatedly, and add project-specific ones (`new-trpc-procedure`, `new-prisma-model`).

| Framework | Micro candidates | Full candidates |
|-----------|------------------|-----------------|
| Next.js App Router | `new-page`, `new-api-route`, `new-component`, `new-server-action` | `data-fetching`, `auth-pattern`, `form-handling` |
| Next.js Pages Router | `new-page`, `new-api-route` | — |
| React SPA | `new-component`, `new-hook`, `new-context` | `state-management` |
| Vue / Nuxt | `new-component`, `new-composable`, `new-store`, `new-page` | — |
| React Router (framework mode) / Remix | `new-route`, `new-loader`, `new-action`, `error-boundary` | `auth-pattern` |
| SvelteKit | `new-route`, `new-component`, `new-server` | — |
| Express / Fastify | `new-route`, `new-middleware`, `new-controller` | `error-handling`, `auth-middleware` |
| Hono | `new-route`, `new-middleware`, `new-validator` | `api-pattern` |
| tRPC | `new-router`, `new-procedure`, `new-middleware` | `trpc-pattern` |
| NestJS | `new-module`, `new-guard`, `new-pipe`, `new-interceptor` | — |
| Bun | `new-server`, `new-test`, `new-script` | — |
| FastAPI | `new-router`, `new-model`, `new-schema` | `crud-pattern`, `auth-pattern` |
| Django | `new-app`, `new-model`, `new-view`, `new-serializer`, `new-command` | — |
| Flask | `new-blueprint`, `new-model` | — |
| Go (stdlib / Chi / Echo / Gin) | `new-handler`, `new-middleware`, `new-model`, `new-service` | `error-handling`, `testing-pattern` |
| Rails | `new-model`, `new-controller`, `new-migration`, `new-service`, `new-job` | `api-endpoint` |
| Laravel | `new-controller`, `new-model`, `new-migration` | — |
| Spring Boot | `new-controller`, `new-service`, `new-repository` | — |
| Rust (Actix / Axum) | `new-handler`, `new-middleware` | `error-handling` |
| Flutter | `new-screen`, `new-widget`, `new-bloc` | — |

## Cross-Framework Skills

- Micro: `naming-rules`, `pr-template`, `env-setup`, `code-review`
- Full: `deploy-flow` (checks and rollback guidance), `incident-response`, `onboarding`, `testing-guide`

## Discovery Priority

Prioritize candidates in this order:

1. High frequency
2. High complexity
3. High risk
4. Onboarding value
5. Consistency value

## Evolution-Path Usage

1. Compare the project's current framework, version, and patterns with those recorded in the installed skill.
2. If the project is mid-migration (Pages Router to App Router, Options API to Composition API, Vuex to Pinia, Pydantic v1 to v2), update toward the target the project chose. Never start a migration from a skill refresh.
3. With no migration, prefer in-place updates for minor version changes.
4. Framework switches usually require replacement, not in-place editing.

---

# Worked Examples

Canonical home for the invocation examples referenced from `SKILL.md`.

Representative invocations and their expected behavior. Each example shows the user prompt, the recipe and workflow that activate, and the deliverable shape.

### Example 1: Project-local skill generation (default recipe)

> User: "Generate skills for this Next.js + Prisma + tRPC project."

- Subcommand: none → default `generate` recipe.
- Workflow: `SCAN → DISCOVER → CRAFT → INSTALL → VERIFY → ATTUNE`.
- SCAN detects Next.js App Router + Prisma schema + tRPC routers + Vitest + ESLint flat config; reads `CLAUDE.md` if present.
- DISCOVER ranks candidates such as `new-trpc-procedure`, `new-prisma-model`, `new-app-route`, `add-vitest-suite`.
- CRAFT writes Micro Skills mirroring the project's import alias (`@/`), Zod schema location, and error-handling pattern.
- INSTALL writes identical content to `.claude/skills/<name>/SKILL.md` and `.agents/skills/<name>/SKILL.md`.
- VERIFY scores each skill on the 12-point rubric; only `9+/12` skills remain installed.
- ATTUNE journals quality distribution and emits any `EVOLUTION_SIGNAL` for cross-project propagation.
- Output: `## Sigil's Report` with project + stack, skills generated count, per-skill table, sync status.

### Example 2: Stale-skill refresh after framework migration

> User: "We just upgraded from Next.js 14 to 15. Refresh our skills."

- Subcommand: `migrate` (Migrate Existing recipe).
- Workflow: Skill Evolution path — `SCAN → DIFF → PLAN → UPDATE → VERIFY → ATTUNE`.
- SCAN re-detects framework version from `package.json`; DIFF compares against the version recorded in each installed skill's body or frontmatter.
- PLAN classifies each affected skill: in-place update (minor API change), replace (deprecated pattern), archive (feature removed). Asks user before archiving any actively used skill.
- UPDATE rewrites the skill in place, preserving the project's custom additions if any are detected via diff against the canonical template.
- VERIFY re-scores; any skill that drops below 9/12 is re-crafted from scratch instead of patched.
- ATTUNE records the migration as a reusable pattern if 2+ projects on the same framework have migrated similarly.

### Example 3: Skill quality audit

> User: "Audit the skills in this repo — which ones are stale?"

- Subcommand: none, but Output Routing matches `audit skills` signal.
- Workflow: `SCAN → VERIFY` (no generation).
- SCAN inventories both `.claude/skills/` and `.agents/skills/`; detects sync drift if directories diverge.
- VERIFY re-runs the 12-point rubric on each installed skill; runs `3` grading passes per skill and uses majority vote.
- Output: `## Sigil's Report` with per-skill scores, dropping below-threshold skills into a `Recraft candidates` table. No file changes unless the user confirms remediation.

### Example 4: Sync drift repair

> User: "`.claude/skills/` and `.agents/skills/` are out of sync — fix it."

- Subcommand: none, Output Routing matches `sync drift` signal.
- Workflow: `SCAN → sync repair`.
- SCAN compares the two directories file by file (name set, content hash, frontmatter parity).
- Repair strategy per drift type: `only-in-A` → copy to B; `only-in-B` → copy to A; `content-diff` → ask user which side is canonical before overwriting.
- Output: `## Sigil's Report` with the resolved file list and direction of each copy.
