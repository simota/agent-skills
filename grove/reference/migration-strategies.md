# Migration Strategies

Purpose: Use this reference when you need a safe, staged migration plan for structure changes, config cleanup, or full repository reorganization.

## Contents

- Migration principles
- Migration levels
- Decision tree
- PR template

Strategies for restructuring existing repositories safely.

---

## Migration Principles

1. **Never break the build** — Every intermediate step must compile/run
2. **Small, reviewable PRs** — One structural change per PR
3. **Preserve git history** — Use `git mv` for renames
4. **Update imports incrementally** — Path aliases ease the transition
5. **Test after every move** — Run full test suite per step

---

## Migration Levels

### Level 1: Docs Scaffold (Low Risk)

**When:** Repository has no structured documentation.
**Risk:** None (additive only)

Create `docs/{prd,specs,design,checklists,test-specs,adr,guides,api,diagrams}`, then `git mv` scattered docs into place (`docs/prd/PRD-initial.md`, `docs/design/HLD-system.md`).

**Commit pattern:**
```
docs: scaffold documentation directory structure
docs: migrate existing documents to structured layout
```

---

### Level 2: Test Reorganization (Medium Risk)

**When:** Tests are scattered or inconsistently organized.
**Risk:** Test discovery may break temporarily

Create `tests/{unit,integration,e2e,fixtures}`, `git mv` the tests, then update the runner's match patterns and the CI test paths.

**Pre-flight checklist:**
- [ ] Note current test runner configuration
- [ ] List all test file locations
- [ ] Identify test configuration files
- [ ] Verify CI test commands

**Rollback:** `git revert` the migration commit

---

### Level 3: Source Restructure (High Risk)

**When:** Source code needs modularization (God Directory, Flat Hell).
**Risk:** Import paths break, CI may fail

1. Add path aliases (non-breaking).
2. Create the module directories.
3. Move one module at a time with `git mv`, add its public entry point, update dependent imports, run tests, commit.
4. Update remaining imports with IDE or language refactoring tools, then verify.

**Commit pattern (one per module):**
```
refactor(auth): move auth module to features/auth
refactor(user): move user module to features/user
```

---

### Level 4: Config Cleanup (Medium Risk)

**When:** Config Soup detected.
**Risk:** Build/lint may break if config paths change

Identify duplicate configs, consolidate to one format per tool, move non-root-required configs to `config/`, then update the references in package scripts and CI.

---

### Level 5: Full Restructure (Very High Risk)

**When:** Major repository overhaul needed. Ask first.
**Risk:** Extended period of instability

**Strategy: Parallel Structure** — build the new tree alongside the old one, verify tests against the new paths, swap atomically with `git mv`, and remove the old tree only after the swap is verified.

---

## Migration Decision Tree

```
Start
  │
  ├─ No docs/ structure?
  │   └─→ Level 1: Docs Scaffold
  │
  ├─ Tests scattered?
  │   └─→ Level 2: Test Reorganization
  │
  ├─ src/ has God Directory?
  │   ├─ < 30 files → Level 3: Source Restructure (Phase 1-4)
  │   └─ > 30 files → Level 5: Full Restructure
  │
  ├─ Config Soup?
  │   └─→ Level 4: Config Cleanup
  │
  └─ Multiple issues?
      └─→ Apply in order: L1 → L4 → L2 → L3/L5
          (docs first, least risky to most risky)
```

---

## Migration PR Template

```markdown
## Repository Structure Migration: {Level Name}

### What Changed
- {Description of structural changes}

### Why
- Anti-pattern detected: {AP-XXX}
- Impact: {description}

### Migration Steps Taken
1. {Step 1}
2. {Step 2}
3. {Step 3}

### Verification
- [ ] All tests pass
- [ ] Build succeeds
- [ ] CI pipeline passes
- [ ] Import paths updated
- [ ] No broken references

### Rollback Plan
```bash
git revert {commit-hash}
```

### Files Moved
| From | To |
|------|-----|
| `src/auth.ts` | `src/features/auth/auth.service.ts` |
```
