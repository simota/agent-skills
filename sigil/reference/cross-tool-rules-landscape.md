# Cross-Tool Rules Landscape

Purpose: load this during `SCAN` when the project uses multiple AI rule systems and Sigil must avoid generating skills that conflict with them.

## Contents

1. Shared rule shapes
2. Interoperability strategies
3. Path-based scoping
4. Canonical rule file patterns (SCAN detection set)
5. Sigil implications

## Canonical Rule File Patterns

When running `SCAN`, detect convention sources by matching these glob patterns. Presence of any pattern in this set should trigger ingestion during the SCAN phase (the file's content informs naming/import/testing/error-handling conventions).

### AI-tool rule files

| Pattern | Origin tool |
|---------|-------------|
| `CLAUDE.md`, `CLAUDE.local.md`, `**/CLAUDE.md` | Claude Code |
| `AGENTS.md`, `**/AGENTS.md` | Codex CLI, GitHub Copilot, Windsurf, Cline / Roo, and others |
| `.cursor/rules/**/*.mdc`, `.cursorrules` (legacy) | Cursor |
| `.windsurf/rules/**`, `.devin/rules/*.md`, `.windsurfrules` (legacy) | Windsurf / Devin Desktop |
| `.github/copilot-instructions.md`, `.github/instructions/**/*.instructions.md` | GitHub Copilot |
| `.claude/rules/**/*.md` | Claude Code; Copilot CLI reads it too |
| `GEMINI.md` | Antigravity CLI (`agy`) |

### Project configuration

Inspect the project's own manifests, lint, format, type-check, test, build, container, hook, and CI configuration for each detected language, plus `Makefile` / `Taskfile.yml` targets (recurring commands worth skilling). Three limits:

- `.env*`: read variable names only, never values.
- `LICENSE*`: note any constraint on generated artifacts.
- `README.md`, `docs/**/*.md`: implicit conventions; rule files win on conflict.

**SCAN policy**: read these files with **path + selective excerpt** strategy. Do not full-read everything — sample first 100 lines and grep for keys that match Sigil's detection patterns (e.g., `paths` in tsconfig, `[tool.ruff]` in pyproject, `lint:` in eslint config). Heavy reads are reserved for files with confirmed convention payload.

## Shared Rule Shapes

These rule shapes translate well across tools:

| Pattern | Example |
|---------|---------|
| prohibition list | do not leave `console.log` in production code |
| preferred pattern | use `Result` types for domain errors |
| file placement rule | components live in `components/` |
| testing policy | add an integration test for each API endpoint |
| documentation rule | public functions require JSDoc |

Keep tool-specific instructions separate when they depend on:
- tool APIs
- MCP or hook configuration
- editor behavior

## Interoperability Strategies

### Strategy A: Shared Core + Tool-Specific Wrappers

Best when the project intentionally supports multiple AI tools.

### Strategy B: `rulesync`-Style Build Step

Use when one source of truth should feed multiple rule formats.

### Strategy C: `CLAUDE.md` as Master

Use when Claude Code is primary and the team can derive flatter rule files for other tools.

## Path-Based Scoping

| Rule file | Scope model |
|-----------|-------------|
| `CLAUDE.md` | directory-local files |
| `.claude/rules/` | whole project, or files matching `paths:` |
| `.cursor/rules/` | file-pattern matching |
| `AGENTS.md` | [nearest file wins in Copilot](https://docs.github.com/copilot/customizing-copilot/adding-custom-instructions-for-github-copilot); [root-to-directory files combine in Windsurf](https://docs.devin.ai/desktop/cascade/agents-md) |
| `.devin/rules/` | per-rule `trigger`: `always_on`, `glob`, `model_decision`, `manual` |
| `.github/instructions/` | `applyTo` globs |
| `.github/copilot-instructions.md` | repository-wide |

For monorepos, prefer directory-scoped rule systems for per-package conventions.

## Sigil Implications

During `SCAN`:

1. Detect every active rule file.
2. Extract shared rules first.
3. Preserve Claude Code-specific strengths only where they will not conflict with broader project rules.
4. Check that generated skills do not contradict other tool-specific guidance.

Sigil may suggest `CLAUDE.md` generation or repair when:
- the project has strong rules elsewhere but no Claude-facing version
- the current `CLAUDE.md` is clearly behind other rule files
- the repository needs a scoped monorepo rule layout
