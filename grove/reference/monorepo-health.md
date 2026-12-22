# Monorepo Health Check & Proposals

Purpose: Use this reference when the repository is already a monorepo and you need health scoring, diagnostics, or proposal templates.

## Contents

- Monorepo Health Score
- Diagnostic evidence rule
- Proposal framework
- Baseline and alert handling

Health check mechanisms, diagnostic commands, and improvement proposal framework specific to monorepos.

---

## Monorepo Health Score

In addition to the standard Health Score (AP-001 through AP-010), monorepo-specific evaluation axes are applied.

### Scoring Matrix

| Category | Weight | Criteria |
|----------|--------|----------|
| Package Boundaries | 25% | No boundary violations, clear public API, internal protection |
| Dependency Health | 25% | No cycles, no implicit deps, version consistency |
| Config Consistency | 20% | Shared base config, no drift |
| Build Efficiency | 15% | Cache utilization, affected-only builds, parallelization |
| Package Hygiene | 15% | No orphan packages, no root pollution |

### Grade Scale

| Score | Grade | Action |
|-------|-------|--------|
| 90-100 | A | Healthy monorepo. Continue regular monitoring |
| 75-89 | B | Minor issues. Address in next sprint |
| 60-74 | C | Structural issues. Prioritize fixes |
| 40-59 | D | Severe degradation. Create improvement plan immediately |
| <40 | F | Monorepo benefits not realized. Fundamental review needed |

---

## Health Check Commands

Use the workspace tool's own graph, affected, and lint commands for cycles and boundaries, plus an undeclared/unused-dependency checker and a version-mismatch checker for the ecosystem. Record the command and output as evidence for each finding.

---

## Automated Health Check Procedure

Standard procedure when Grove audits a monorepo.

### Step 1: Monorepo Type Detection

Apply the Monorepo Detection Rules in `directory-templates.md`.

### Step 2: Package Inventory

Collect the following for each package:

```yaml
PACKAGE_INVENTORY:
  - name: "{package-name}"
    path: "{relative-path}"
    type: "app | library | tool | config"
    dependencies:
      internal: ["pkg-a", "pkg-b"]       # Dependencies within monorepo
      external: ["react", "express"]      # External dependencies
    dependents: ["app-web", "app-api"]    # Packages that depend on this one
    has_tests: true | false
    has_readme: true | false
    config_files: ["tsconfig.json", ".eslintrc"]
    last_modified: "YYYY-MM-DD"
```

### Step 3: Anti-Pattern Scan

Apply AP-011 through AP-016 in addition to AP-001 through AP-010 (`anti-patterns.md`).

### Step 4: Score Calculation

```
MONOREPO_HEALTH =
    Package_Boundaries(25%)
  + Dependency_Health(25%)
  + Config_Consistency(20%)
  + Build_Efficiency(15%)
  + Package_Hygiene(15%)

Deduction rules per category:

Package_Boundaries (25pt):
  - AP-012 detected: -10pt per violation
  - Public API (index.ts/mod.rs) undefined: -5pt per package

Dependency_Health (25pt):
  - AP-011 detected: -15pt per cycle
```

---

## Improvement Proposals

Grove auto-generates improvement proposals based on health check results.

### Proposal Template

```markdown
## Monorepo Improvement Proposal

**Repository:** {name}
**Current Score:** {score}/100 (Grade: {grade})
**Target Score:** {target}/100
**Estimated Effort:** {effort}

### Detected Issues (Priority Order)

| # | Issue | Anti-Pattern | Severity | Fix Effort |
|---|-------|-------------|----------|------------|
| 1 | {description} | AP-{XXX} | {sev} | {effort} |

### Recommended Actions

1. {action}
```

### Common Proposals by Issue

#### PROPOSAL: Shared Config Package

**Trigger:** AP-013 (Config Drift) detected
**Applies to:** JS/TS monorepo (Turborepo/Nx)

```
Proposal:
1. Create packages/config/ package
2. Consolidate tsconfig.base.json, eslint.base.js
3. Change each package's config to use extends
4. Add config drift detection to CI

```

#### PROPOSAL: Dependency Boundary Enforcement

**Trigger:** AP-012 (Boundary Violation) detected
**Applies to:** All monorepo types

```
Proposal:
1. [JS/TS] Add @nx/enforce-module-boundaries ESLint rule
2. [JS/TS] Restrict public API via package.json exports field
3. [Go] Apply internal/ package structure
4. [Rust] Restrict visibility with pub(crate)
5. Add import path validation to CI

```

#### PROPOSAL: Circular Dependency Resolution

**Trigger:** AP-011 (Circular Dependencies) detected

```
Proposal:
1. Identify circular import points (specific imports between A and B)
2. Extract common interfaces to shared package
3. Fix dependency direction to be unidirectional
4. Update dependency diagram
```

#### PROPOSAL: Orphan Package Cleanup

**Trigger:** AP-015 (Orphan Package) detected

```
Proposal:
1. List orphan packages from dependency graph
2. Check last modified date for each package
3. Classify:
   - ARCHIVE: No updates for 6+ months → propose archival
   - EXPERIMENTAL: README has experimental status → propose labeling
   - INTEGRATE: Can be merged into another package → propose merge
   - DELETE: Completely unnecessary → propose deletion (delegate to Sweep)
```

#### PROPOSAL: Build Optimization

**Trigger:** Build Efficiency score is low

```
Proposal:
1. [Turborepo] Add cache settings to turbo.json
   - Explicit outputs and inputs definitions
   - Remote cache (Vercel) configuration
2. [Nx] Configure affected-only builds
   - nx affected --target=build
3. [Gradle] Enable build cache
   - org.gradle.caching=true
4. Configure CI pipeline parallelization

```

---

## Monorepo Migration Proposals

Proposals for converting to a monorepo. Migration steps: `monorepo-structure.md`.

### Polyrepo → Monorepo Migration

```yaml
MIGRATION_ASSESSMENT:
  prerequisites:
    - Common dependencies duplicated across 3+ repositories
    - Frequent coordinated changes across repositories
    - Team works across multiple repositories

  recommended_tool:
    js_ts: "Turborepo (pnpm workspace)"
    python: "uv workspace"
    go: "Go workspace (go.work)"
    jvm: "Gradle multi-module"
    rust: "Cargo workspace"
    multi_language: "Pants or Bazel"
```

## Baseline Comparison

Track monorepo health over time by comparing against previous baselines.

### Baseline Format

Record in `.agents/grove.md`:

```yaml
MONOREPO_BASELINE:
  date: "YYYY-MM-DD"
  type: "turborepo"
  score: 78
  grade: B
  axes:
    package_boundaries: 22
    dependency_health: 20
    config_consistency: 16
    build_efficiency: 10
    package_hygiene: 10
  packages: 12
  findings:
    - AP-011: 0
    - AP-012: 1
    - AP-013: 2
    - AP-014: 0
    - AP-015: 1
    - AP-016: 0
```

### Delta Report

```
Monorepo Health Delta
=====================
Previous: 78 (B) @ 2025-01-15
Current:  85 (B) @ 2025-02-15
Change:   +7 (improved)

Axis Changes:
  package_boundaries: 22 → 25 (+3) — AP-012 resolved
  config_consistency: 16 → 18 (+2) — shared config package created
  (others unchanged)

Resolved: AP-012 (Boundary Violation), AP-013 x1 (Config Drift)
New:      (none)
Alert:    (none — no score drop >5)
```

### Alert Rules

| Condition | Action |
|-----------|--------|
| Score drop >5 | Immediate investigation |
| New Critical AP | Alert + create improvement plan |
| Score plateau (3+ checks) | Review if deeper audit needed |
| Grade change (e.g. B→C) | Escalate to Nexus[deliver] for milestone review |

---

## Health Check Report Template

````markdown
## Monorepo Health Report

**Repository:** {name}
**Type:** {Turborepo | Nx | Go Workspace | uv | Gradle | ...}
**Packages:** {count} ({apps} apps, {libs} libraries, {tools} tools)
**Date:** YYYY-MM-DD

### Overall Score: {score}/100 (Grade: {grade})

### Score Breakdown

| Category | Score | Max | Issues |
|----------|-------|-----|--------|
| Package Boundaries | {n} | 25 | {summary} |
| Dependency Health | {n} | 25 | {summary} |
| Config Consistency | {n} | 20 | {summary} |
| Build Efficiency | {n} | 15 | {summary} |
| Package Hygiene | {n} | 15 | {summary} |

### Dependency Graph

{mermaid graph of apps, libraries, and their edges}

### Improvement Proposals

1. **[P0]** {proposal} — Effort: {effort}
2. **[P1]** {proposal} — Effort: {effort}
3. **[P2]** {proposal} — Effort: {effort}

### Recommended Next Steps

- [ ] {action 1} (→ {agent handoff})
- [ ] {action 2} (→ {agent handoff})
````
