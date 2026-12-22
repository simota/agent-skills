# Repository Structure Anti-Patterns

Purpose: Use this catalog when auditing repository structure problems, assigning severity, and proposing concrete remediation steps.

## Contents

- Anti-pattern catalog
- Severity guide
- Audit report format

---

## Anti-Pattern Catalog

| ID | Name | Severity | Detection | Fix |
|----|------|----------|-----------|-----|
| AP-001 | God Directory | High | 50+ files at one level of a single directory | Split into feature modules plus one shared directory |
| AP-002 | Scattered Tests | High | Test files outside `tests/` with no co-location convention | Choose ONE pattern, centralized or co-located (Go/Rust convention), and apply it consistently |
| AP-003 | Config Soup | Medium | 10+ configuration files at project root | One format per tool, remove configs of abandoned tools, move non-root-required configs to `config/` |
| AP-004 | Script Chaos | Medium | Shell/helper scripts at project root or in random locations | Move to `scripts/`, named by purpose |
| AP-005 | Doc Desert | High | No `docs/`, or `docs/` empty / README only | Scaffold `prd/ specs/ design/ checklists/ test-specs/ adr/ guides/ api/` (`docs-structure.md`) |
| AP-006 | Orphaned Docs | Medium | `docs/` holds flat, unstructured files | Categorize into subdirectories, apply naming prefixes (PRD-, HLD-), move out non-documentation files, archive stale documents |
| AP-007 | Missing Specs | High | `docs/prd/` or `docs/design/` empty or absent in a project with active development | PRD per feature before implementation, HLD for system-level changes, LLD for complex features, implementation checklists |
| AP-008 | Flat Hell | Medium | All source files at a single level of `src/`; does not scale beyond ~20 files | Group by feature (preferred) or layer |
| AP-009 | Nested Abyss | Medium | Nesting deeper than 6 levels from project root | Flatten to 4-5 levels maximum; use path aliases |
| AP-010 | Duplicate Structures | Low | Several directories serve one purpose (`lib/`, `shared/`, `utils/`, `common/`; `tests/`, `test/`, `__tests__/`) | Pick ONE name per purpose and consolidate |

### Monorepo-Specific

| ID | Name | Severity | Detection | Fix |
|----|------|----------|-----------|-----|
| AP-011 | Circular Package Dependencies | Critical | Package A depends on B and B on A, directly or transitively | Extract the shared types/interfaces into a third package |
| AP-012 | Package Boundary Violation | High | A package references another package's internal files, bypassing its public API | Import by package name through declared `exports`; enforce with `@nx/enforce-module-boundaries` or the language's visibility rules |
| AP-013 | Shared Config Drift | Medium | Config files differ across packages (compile target, strictness, lint preset) or are missing | Shared base config package plus package-specific `extends` |
| AP-014 | Root Pollution | Medium | Business logic, source code, or package-specific scripts at the monorepo root | Root handles orchestration only; move package-specific scripts into the package |
| AP-015 | Orphan Package | Low | No package depends on it and it is not a deployment target | Archive, integrate, or label `[EXPERIMENTAL]` in its README; route deletion to Sweep |
| AP-016 | Implicit Dependency | High | Dependency used but not declared in the package manifest, resolved only through hoisting | Declare it in each package; disable hoisting to detect the rest |

---

## Severity Guide

| Severity | Description | Action |
|----------|-------------|--------|
| **Critical** | Makes builds non-deterministic or collapses package boundaries | Fix before other structural work |
| **High** | Actively impedes development | Fix immediately |
| **Medium** | Causes friction, scales poorly | Fix in next refactor |
| **Low** | Cosmetic / minor inconsistency | Fix when convenient |

---

## Audit Report Format

```markdown
## Repository Structure Audit

**Repository:** {name}
**Date:** YYYY-MM-DD
**Overall Health:** {score}/100

### Anti-Patterns Detected

| ID | Pattern | Severity | Location | Status |
|----|---------|----------|----------|--------|
| AP-001 | God Directory | High | src/ (67 files) | 🔴 |
| AP-005 | Doc Desert | High | docs/ missing | 🔴 |
| AP-003 | Config Soup | Medium | root (14 configs) | 🟡 |

### Structure Score Breakdown
...
```
