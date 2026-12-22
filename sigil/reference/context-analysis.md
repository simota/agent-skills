# Context Analysis

Purpose: load this during `SCAN` to detect the project's real stack, conventions, rule files, existing skills, and evolution signals before generating anything.

## Contents

1. Tech stack detection
2. Structure and naming
3. Monorepo and polyglot handling
4. Rules and config precedence
5. Existing skill audit
6. Style-profile extraction

## Tech Stack Detection

Read every manifest and lock file at the root and in each workspace. Take the framework from the dependency plus its config file, and the version from the lock file, never from the directory shape alone. Map the detected framework to candidates with `skill-catalog.md`.

## Structure and Naming

### Naming Detection

Check at least `3+` existing files of the same kind before templating:

1. File names: `kebab-case`, `camelCase`, `PascalCase`, `snake_case`
2. Component names: `Button.tsx` vs `button/index.tsx`
3. Test layout: colocated vs separate `__tests__/`
4. Import style: relative imports, aliases, barrel exports

## Monorepo and Polyglot Handling

### Monorepo Detection

| File | Tool | Scope signal |
|------|------|--------------|
| `turbo.json` | Turborepo | pipeline and package graph |
| `nx.json` | Nx | projects and target defaults |
| `pnpm-workspace.yaml` | pnpm workspaces | workspace globs |
| `lerna.json` | Lerna | managed packages |
| root `package.json` with `workspaces` | npm/yarn workspaces | workspace entries |

### Monorepo Strategy

1. Scan the root to detect the monorepo tool and package graph.
2. Run full `SCAN` per package.
3. Generate shared root skills for cross-cutting concerns only.
4. Generate package-specific skills for framework-specific workflows.
5. Never duplicate a root skill inside a package.

### Package Priority Order

1. Primary application packages
2. API / backend packages
3. Shared libraries
4. Tooling packages

### Polyglot Detection

| Pattern | Strategy |
|---------|----------|
| `package.json` + `go.mod` | Separate JS/TS and Go skill sets; share conventions |
| `package.json` + `pyproject.toml` | Separate JS/TS and Python skill sets; share conventions |
| `Cargo.toml` + `package.json` | Add bridge skills only for interop boundaries |
| Multiple manifests in subdirectories | Scope skills per directory or package |

For ambiguous names, prefix the skill directory with the language: `ts-new-component`, `go-new-handler`, `py-new-router`.

## Rules and Config Precedence

### Convention Priority

1. Explicit config and rule files
2. Existing code patterns
3. Framework defaults
4. Community standards

Rule and config file patterns to inspect: `cross-tool-rules-landscape.md` § Canonical Rule File Patterns.

## Existing Skills Audit

Before generating or updating skills, inspect:

1. Project `.claude/skills/`
2. Project `.agents/skills/`
3. Project `CLAUDE.md`
4. Ecosystem agents, to avoid overlapping core functions

### Deduplication Rules

A skill already exists if any of these are true:

- Same name exists in either project skill directory
- Functional overlap is greater than `70%`
- It duplicates an ecosystem agent's core function

### Directory Sync Check

Both directories must stay identical.

1. List skills in `.claude/skills/` and `.agents/skills/`
2. Find orphans that exist in only one directory
3. Copy the orphan to the missing directory before new generation
4. Report every sync repair

## Style-Profile Extraction

When the project already contains skills, learn their style before authoring new ones.

### What to Sample

- Section ordering and naming
- Description tone
- Heading language
- Template depth
- Example style
- Checklist usage

### Extraction Rules

1. Read all existing skills in both directories.
2. Use majority patterns when at least `10+` comparable files exist.
3. Match language, structure, and depth unless the existing pattern is clearly low quality.
4. If existing skills are low quality, note the drift and do not propagate the defect.
5. If no existing skills exist, use Sigil defaults from `skill-templates.md`.
