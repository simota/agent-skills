# JavaScript Ecosystem Anti-Patterns

> node_modules bloat, dependency-management traps, ecosystem-specific problems, and package manager choice

## 1. The 7 Major JavaScript Ecosystem Anti-Patterns

| # | Anti-Pattern | Problem | Symptoms | Countermeasure |
|---|-------------|------|------|------|
| **JE-01** | **Upgrade Cliff** | Dependency versions fall so far behind that updating becomes difficult | Updates take weeks, the whole team is blocked | Continuous small updates; use Renovate/Dependabot |
| **JE-02** | **Transitive Bloat** | A direct dependency pulls in a mass of heavy transitive dependencies | node_modules exceeds 500MB, 40,000+ files | Check ahead of time with Bundlephobia/Packagephobia; consider lightweight alternatives |
| **JE-03** | **Duplicate Dependencies** | Multiple major versions of the same package coexist | Bundle size bloat, runtime inconsistencies | `yarn-deduplicate`, `npm dedupe`, regular cleanup of the dependency tree |
| **JE-04** | **Dead Dependencies** | Unused packages remain in the project | Larger attack surface, unnecessary bundle size | Regular scans with `depcheck` / `knip`, wired into CI |
| **JE-05** | **Hidden Config Dependencies** | Config files for Babel/ESLint/Jest etc. implicitly reference packages | Unexpected errors on config changes, hard to trace | Explicitly document config-file dependencies |
| **JE-06** | **Single-Purpose Micro-Packages** | Pulling in an external package for a few lines of function | The left-pad problem, supply-chain attack risk | Implement functionality under 10 lines yourself; use native APIs instead |
| **JE-07** | **Package Manager Churn** | Frequently switching between npm/yarn/pnpm/bun | Lockfile inconsistency, team confusion, unstable CI | Standardize on one per project; manage it with corepack |

---

## 2. Package Manager Selection

One package manager per project, pinned in the `packageManager` field. Default to what the project already uses; propose a change only with its cost quantified (JE-07). Corepack is not bundled with Node.js 25 and later, so install it explicitly where the project relies on it.

---

## 3. Supply Chain Security

- Commit the lockfile, review its diff in PRs, and run the ecosystem audit plus `npm audit signatures` in CI.
- Pin vulnerable transitive dependencies with `overrides`; remove unused packages to shrink the attack surface.
- Compromised-package response, IoC matching and cooldown policy → `Chain`.

---

## 5. Integration with `radar`

```
Usage within `radar`:
  1. Screen for JE-01 through JE-07 during the ASSESS phase
  2. Run an ecosystem audit in coordination with dependency-health-scan.md
  3. Optimize size against the bundle budget (≤170KB initial JS, compressed)
  4. Build a PoC for alternative packages during the PREPARE phase

Quality gates:
  - Versions far behind → staged update plan (prevents JE-01)
  - node_modules exceeds 500MB → dependency inventory review (prevents JE-02)
  - Duplicate versions detected → run dedupe (prevents JE-03)
  - Unused packages → propose removal (prevents JE-04)
  - External dependency under 10 lines → propose a self-implementation (prevents JE-06)
  - Package manager change proposal → change cost must be quantified (prevents JE-07)
```
