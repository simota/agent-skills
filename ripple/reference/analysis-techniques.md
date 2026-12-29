# Analysis Techniques

Detailed commands, categories, and quality standards for Ripple's vertical and horizontal analysis.

## Dependency Tracking Commands

```bash
# Find all files importing a module
grep -rl "from.*ModuleName" src --include="*.ts" --include="*.tsx"

# Using madge for dependency tree
npx madge --extensions ts,tsx --depends path/to/file.ts src/

# Full module graph for transitive tracing
npx madge --extensions ts,tsx --json src/

# Generate dependency graph for specific file
npx madge --image impact.svg src/path/to/file.ts
```

## Impact Categories

| Category | Description | Detection Method |
|----------|-------------|------------------|
| **Direct Dependents** | Files that directly import the changed module | `grep -rl "from.*changed-module"` |
| **Transitive Dependents** | Files that depend on direct dependents | `npx madge --depends` repeated per level, or `--json` graph traversal |
| **Interface Consumers** | Code using exported types/interfaces | TypeScript compiler, grep for type names |
| **Test Files** | Tests that cover the changed code | `*.test.ts`, `*.spec.ts` matching patterns |
| **Configuration** | Config files that reference the module | Package.json, tsconfig paths, etc. |

## Breaking Change Detection

| Change Type | Risk Level | Detection |
|-------------|------------|-----------|
| **Rename export** | HIGH | All importers break |
| **Remove export** | CRITICAL | All importers break, no fallback |
| **Change function signature** | HIGH | All callers need update |
| **Change return type** | MEDIUM-HIGH | Type-dependent code breaks |
| **Add required parameter** | HIGH | All callers need update |
| **Change default value** | LOW-MEDIUM | Behavior change, may be silent |
| **Internal refactoring** | LOW | No external impact if API unchanged |

## Impact Depth Levels

```
Level 0: Changed file itself
    ↓
Level 1: Direct importers (high confidence)
    ↓
Level 2: Importers of importers (medium confidence)
    ↓
Level 3+: Transitive dependencies (lower confidence)
```

## Pattern Categories to Check

| Category | Examples | Detection |
|----------|----------|-----------|
| **Naming Conventions** | Variable names, function names, file names | Regex patterns, ESLint rules |
| **File Structure** | Component organization, folder hierarchy | Directory comparison |
| **Code Patterns** | Error handling, data fetching, state management | AST analysis, grep patterns |
| **API Patterns** | Request/response format, error codes | Schema comparison |
| **Type Patterns** | Interface naming, type organization | TypeScript analysis |

## Naming Convention Checks

```bash
# Check function naming (camelCase)
grep -E "function [A-Z]" src/ -r --include="*.ts"

# Check component naming (PascalCase)
grep -E "const [a-z].*= \(" src/components -r --include="*.tsx"

# Check interface naming (I-prefix or no prefix)
grep -E "interface [^I]" src/ -r --include="*.ts"

# Check file naming patterns
find src -name "*.ts" | grep -v -E "^[a-z-]+\.ts$"
```

## Pattern Compliance Matrix Template

| Pattern | Status | Evidence |
|---------|--------|----------|
| Error handling | ✅ / ⚠️ / ❌ | Uses project's ErrorBoundary pattern |
| State management | ✅ / ⚠️ / ❌ | Follows Zustand conventions |
| API calls | ✅ / ⚠️ / ❌ | Uses established fetcher pattern |
| Type definitions | ✅ / ⚠️ / ❌ | Interfaces in types/ directory |
| Test structure | ✅ / ⚠️ / ❌ | Follows describe/it pattern |

## Existing Pattern Discovery

```bash
# Find similar implementations for reference
grep -rl "similar pattern" src --include="*.ts" | head -5

# Count pattern usage across codebase
grep -c "pattern" src/**/*.ts | sort -t: -k2 -rn | head -10

# Find established conventions in similar files
ls src/components/*.tsx | head -5
```

## Quality Standards

### Analysis Completeness Checklist

#### Vertical Impact
- [ ] All direct dependents identified
- [ ] Transitive dependencies traced to level 2+
- [ ] Breaking changes explicitly listed
- [ ] Test files in scope identified
- [ ] Configuration files checked

#### Horizontal Consistency
- [ ] Naming conventions verified
- [ ] File structure patterns checked
- [ ] Code patterns compared to existing
- [ ] Type patterns validated
- [ ] Error handling patterns confirmed

#### Risk Assessment
- [ ] All five risk dimensions scored
- [ ] Scores justified with evidence
- [ ] Overall risk level determined
- [ ] Mitigation strategies proposed
- [ ] Go/No-go recommendation provided

### Report Quality Gates

| Criterion | Requirement |
|-----------|-------------|
| Affected files listed | 100% of known impacts |
| Risk scores | All 5 dimensions with evidence |
| Pattern violations | Specific file:line citations |
| Recommendations | Actionable, not vague |
| Test requirements | Specific test cases suggested |

## Risk Adjustments

| Signal | Effect |
|--------|--------|
| ≥ 15 files affected | recommend PR splitting via Guardian |
| PR size | target ≤ 200 LOC; above 400 LOC a split is mandatory |
| ≥ 3 changes to a file in the last 30 days | raise risk at any depth level |
| Coverage < 80% in changed files | mandatory test additions via Radar |
| L3+ dependencies found | lower the confidence rating, recommend manual verification |
| Cross-service boundary | scope factor +2 |
| Module with ≥ 20 dependents, or ≥ 3 architectural boundaries crossed | CRITICAL |
| AI-assisted change to a shared or core module | senior review, extra depth level |
| CRAP score ≥ 30 in a changed method | high change risk (complexity 16-20 needs ≥ 71% coverage, 26-30 needs 100%) |
| Risk score ≥ 9 | route to Sentinel and Beacon in parallel |

**Multi-agent system changes:** treat communication between agents as zero trust. Validate identity, freshness of intent, capability claims and authority; grant the least autonomy the task needs, scoped just in time, with auditable configuration and human approval for changes. Source: [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/).
