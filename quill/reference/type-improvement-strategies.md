# Type Improvement Strategies

Purpose: Read this when Quill must replace `any`, add safer types, introduce type guards, or report type-coverage improvements.

## any → Proper Type Migration Path

### Step 1: Audit

Measure with `type-coverage` and list locations (`coverage-audit-tools.md`).

### Step 2: Categorize

| Category | Example | Strategy |
|----------|---------|----------|
| API Response | `fetch().then(r => r.json() as any)` | Define response interface |
| Function param | `function process(data: any)` | Use generics or specific type |
| Library type | `thirdPartyLib.method() as any` | Check @types package or use `unknown` |
| Legacy code | `const x: any = legacyFunction()` | Wrap with typed adapter |
| Quick hack | `(window as any).customProp` | Extend global types |

### Step 3: Replacement Rules

- Data that crosses a trust boundary (HTTP, storage, env, `JSON.parse`) becomes `unknown` and is narrowed with a schema or type guard. Annotating `const data: UserResponse = await response.json()` only hides the `any`.
- Prefer a generic when the output type depends on the input; prefer a discriminated union for result and state types.
- For an untyped library: installed or `@types` types first, then a narrow typed adapter, then a minimal `declare module` for the members in use.
- Use `satisfies` for config objects, route maps, and tokens; use `as` only with a stated invariant.
- Use branded types where two IDs of the same primitive type can be swapped by mistake, and create them only in a validating constructor.

## Type Coverage Score

```
Type Coverage = (Typed Symbols / Total Symbols) × 100

Target: 95%+ for production code
```

## Any Type Audit Report

```markdown
### Type Audit: [Module Name]

**Current Coverage**: X.X%
**Target**: 95%

| File | `any` Count | Severity | Notes |
|------|-------------|----------|-------|
| api/client.ts | 5 | High | API response types |
| utils/helpers.ts | 2 | Medium | Legacy code |
| types/legacy.ts | 8 | Low | Deprecated, to be removed |

**Total `any` types**: 15
**Estimated effort**: 2-3 hours

**Priority Replacements**:
1. `api/client.ts:42` - `response: any` → `ApiResponse<User>`
2. `api/client.ts:56` - `data: any` → `RequestPayload`
3. `utils/helpers.ts:12` - `config: any` → `AppConfig`

**Blocked Items**:
- `types/legacy.ts` - Depends on deprecated API, defer until migration
```
