# Frontend Modernization Anti-Patterns

> Failure patterns in legacy frontend renewal, framework-migration traps, and staged modernization strategy

## 1. The 7 Major Frontend Modernization Anti-Patterns

| # | Anti-Pattern | Problem | Symptoms | Countermeasure |
|---|-------------|------|------|------|
| **FM-01** | **Big Bang Rewrite** | Migrating the entire frontend to a new framework all at once | Months of stalled development, feature loss, business disruption | Strangler Fig pattern, Outside-In migration |
| **FM-02** | **Dual Runtime Overhead** | Running React + AngularJS etc. simultaneously | Performance degradation, doubled bundle size, worse DX | Staged cutover via feature flags, sync state through a custom event bus |
| **FM-03** | **Global State Pollution** | Global variables/shared CSS interfere between old and new components | Layout collapse, style conflicts, unexpected side effects | CSS Modules/scoped styles, unified design tokens, use a monorepo |
| **FM-04** | **Knowledge Loss** | Business rules buried in legacy code get lost during migration | Missed edge cases, an increase in customer-reported bugs | Archaeological investigation of legacy code, test-first migration |
| **FM-05** | **Test-Free Migration** | Performing a framework migration without automated tests | Frequent regression bugs, missed UI breakage | Set up Playwright/Cypress E2E tests, visual regression tests |
| **FM-06** | **Backend-Only Focus** | Modernizing only the backend while leaving the frontend untouched | The old UI can't handle multiple data sources, integration failures | Plan frontend and backend migration in parallel |
| **FM-07** | **Rollback Absence** | No rollback mechanism for the new UI's deployment | No way to recover instantly during a production incident, wider user impact | Separate code deployment from feature release via feature flags |

---

## 2. Outside-In Migration

1. **Shell** — routing/navigation in the new framework, old and new switched by a reverse proxy.
2. **Pages** — low-risk pages first (settings, dashboard); old and new run in parallel; compare performance.
3. **Components** — modern components embedded in legacy pages through Web Components / iframe with CSS/JS isolated.

Micro frontends fit only when several teams need independent deployment per domain.

Track INP ≤200ms, LCP ≤2.5s, CLS ≤0.1 throughout the migration; degradation blocks the next page. Prove value with a 3-4 week sandbox PoC before committing to the full plan.

---

## 5. Integration with `modernize`

```
Usage within `modernize`:
  1. Screen for FM-01 through FM-07 during the ASSESS phase
  2. Select a migration strategy in coordination with migration-patterns.md
  3. Build an Outside-In PoC during the PREPARE phase
  4. Present the migration plan and KPIs during the COMPLETE phase

Quality gates:
  - Full-rewrite proposal → Strangler Fig review required (prevents FM-01)
  - Dual framework → staged cutover via feature flags (prevents FM-02)
  - Global CSS dependency → migrate to scoped styles (prevents FM-03)
  - Test-free migration → E2E test setup is a prerequisite (prevents FM-05)
  - Backend only → require a parallel frontend plan (prevents FM-06)
  - No rollback mechanism → feature flags required (prevents FM-07)
```
